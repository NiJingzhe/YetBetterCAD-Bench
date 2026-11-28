"""Replay a SimpleCADAPI marimo model.py cell by cell and export the solid after
every feature block (the Feature Tree Convention: one cell = one operation,
returning the cumulative solid).

Cells run in a stub App (no marimo runtime) so states computed before a failing
cell are kept. Like marimo, execution follows the dataflow graph (names read vs
names returned), not file order, and names are resolved from the shared
namespace even when a cell's signature omits them. Writes into out_dir:
  state_KK_<slug>.step   cumulative solid after feature KK
  features.json          per feature: slug, role, cell source, volume, status

Usage (one case, run in its own process):
  python tools/extract_steps.py data/cases-sample-300/0738/model.py build/code_states/0738
Batch:
  python tools/extract_steps.py --batch data/cases-sample-300 build/code_states [--ids a,b] [--jobs 6]
"""
import argparse
import ast
import json
import re
import subprocess
import sys
import time
import types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

FEATURE_RE = re.compile(r"#\s*----\s*feature:\s*(?P<slug>[^\s(]+)\s*(?:\((?P<role>[^,)]+)(?P<rest>[^)]*)\))?")


class _Setup:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class StubApp:
    """Stand-in for marimo.App: records cells in definition order."""

    def __init__(self, *a, **k):
        self.cells = []
        self.setup = _Setup()

    def cell(self, fn=None, **k):
        if fn is None:
            return lambda f: self.cell(f)
        self.cells.append(fn)
        return fn

    def function(self, fn=None, **k):
        if fn is None:
            return lambda f: f
        return fn

    def run(self):
        pass


def cell_infos(src):
    """For each @app.cell function: source text, returned names, feature tag."""
    tree = ast.parse(src)
    infos = []
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef):
            continue
        decos = [ast.unparse(d) for d in node.decorator_list]
        if not any(d.startswith("app.cell") for d in decos):
            continue
        seg = ast.get_source_segment(src, node)
        ret = []
        for n in node.body:  # top-level return only (not nested helpers)
            if isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple):
                ret = [ast.unparse(e) for e in n.value.elts]
        reads = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        m = FEATURE_RE.search(seg)
        infos.append({"source": seg, "returns": ret, "args": [a.arg for a in node.args.args],
                      "reads": reads | {a.arg for a in node.args.args},
                      "slug": m["slug"] if m else None,
                      "role": (m["role"] or "").strip() if m else None})
    return infos


def write_step(shape, path):
    from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
    w = STEPControl_Writer()
    w.Transfer(shape, STEPControl_AsIs)
    if w.Write(str(path)) != 1:
        raise RuntimeError("STEP write failed")


def as_occ(value):
    """OCP shape of a SimpleCADAPI Solid / Part (bit-exact via its BinTools BREP), else None."""
    if hasattr(value, "body"):  # Part
        value = value.body
    if not hasattr(value, "to_brep"):
        return None
    import io
    from OCP.BinTools import BinTools
    from OCP.TopoDS import TopoDS_Shape
    shape = TopoDS_Shape()
    BinTools.Read_s(shape, io.BytesIO(value.to_brep()))
    return shape


def load_case(model_py):
    """Exec model.py with a stub App. Returns (ordered [(fn, info)], namespace, infos);
    the order follows the dataflow graph. Cells are not run yet."""
    src = Path(model_py).read_text()
    infos = cell_infos(src)
    import marimo
    marimo.App = StubApp  # the module does `app = marimo.App()`
    mod = types.ModuleType("case_model")
    mod.__file__ = str(model_py)
    exec(compile(src, str(model_py), "exec"), mod.__dict__)
    app = mod.app
    ns = mod.__dict__  # shared globals: cells see every name defined so far
    defined_by_cells = {n for i in infos for n in i["returns"]}
    for i in infos:
        i["needs"] = (i["reads"] & defined_by_cells) - set(i["returns"])
    # dataflow order: repeatedly take the first cell (file order) whose inputs exist
    pending, order = list(zip(app.cells, infos)), []
    while pending:
        ready = next((c for c in pending if c[1]["needs"] <= set(ns)), None)
        if ready is None:
            break
        pending.remove(ready)
        order.append(ready)
        ns.update({n: None for n in ready[1]["returns"]})  # placeholder for scheduling only
    for n in defined_by_cells:
        ns.pop(n, None)
    return order, ns, infos


def call_cell(fn, info, ns):
    """Run one cell against the shared namespace (missing signature names resolve as globals)."""
    fn = types.FunctionType(fn.__code__, ns, fn.__name__, fn.__defaults__, fn.__closure__)
    return fn(*[ns[a] for a in info["args"]])


def run_case(model_py, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    order, ns, infos = load_case(model_py)
    feats, k = [], 0
    for fn, info in order:
        rec = {k_: info[k_] for k_ in ("slug", "role", "returns", "args", "source")}
        t = time.time()
        try:
            res = call_cell(fn, info, ns)
        except Exception as e:
            rec.update(status="error", error=f"{type(e).__name__}: {str(e).splitlines()[0][:300]}")
            feats.append(rec)
            break
        if isinstance(res, tuple):
            ns.update(zip(info["returns"], res))
        rec["seconds"] = round(time.time() - t, 2)
        if info["slug"] and info["returns"]:
            occ = as_occ(ns[info["returns"][0]])
            if occ is not None:
                k += 1
                path = out_dir / f"state_{k:02d}_{info['slug']}.step"
                write_step(occ, path)
                from OCP.GProp import GProp_GProps
                from OCP.BRepGProp import BRepGProp
                g = GProp_GProps()
                BRepGProp.VolumeProperties_s(occ, g)
                rec.update(index=k, step=path.name, volume=g.Mass())
        rec.setdefault("status", "ok")
        feats.append(rec)
    if len(order) < len(infos):
        feats.append({"status": "error", "error": "unresolvable cell dependencies"})
    complete = all(f["status"] == "ok" for f in feats)
    (out_dir / "features.json").write_text(json.dumps(
        {"model_py": str(model_py), "complete": complete, "cells": feats}, indent=1))
    return complete


def batch(cases, out_root, ids, jobs, timeout):
    import csv
    rows = list(csv.DictReader(open(Path(cases) / "mapping.csv", encoding="utf-8-sig")))
    if ids:
        rows = [r for r in rows if r["id"] in ids]

    def one(r):
        out = Path(out_root) / r["id"]
        t = time.time()
        try:
            out.mkdir(parents=True, exist_ok=True)  # cwd: SDK diagnostics land next to the states
            p = subprocess.run([sys.executable, str(Path(__file__).resolve()),
                                str((Path(cases) / r["model_py"]).resolve()), str(out.resolve())],
                               capture_output=True, text=True, timeout=timeout, cwd=out)
            status = "ok" if p.returncode == 0 else "crash: " + (p.stderr.strip().splitlines() or ["?"])[-1][:200]
        except subprocess.TimeoutExpired:
            status = "timeout"
        if status == "ok":
            fj = json.loads((out / "features.json").read_text())
            status = "complete" if fj["complete"] else "partial: " + fj["cells"][-1].get("error", "")[:200]
        return r["id"], status, round(time.time() - t, 1)

    with ThreadPoolExecutor(jobs) as ex:
        for cid, status, sec in ex.map(one, rows):
            print(cid, f"{sec}s", status, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs=2)
    ap.add_argument("--batch", action="store_true")
    ap.add_argument("--ids")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=600)
    a = ap.parse_args()
    if a.batch:
        batch(a.inputs[0], a.inputs[1], set(a.ids.split(",")) if a.ids else None, a.jobs, a.timeout)
    else:
        run_case(*a.inputs)
