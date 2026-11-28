"""Task 3: geometric intuition for modeling operations.

For a feature step k (state_{k-1} --cell k--> state_k) of a replayed model.py:
  op_forward_mcq  (A1) before views + operation code  -> pick the resulting part (4 renders)
  op_inverse_mcq  (B1) before + after views            -> pick the operation code (4 snippets)
Both share the same wrong answers: small structural edits of cell k (cut<->union,
flipped direction, scaled dimension, swapped parameter) that are actually executed,
so every distractor code has a real, visibly different geometry.

Pipeline:
  1. worker (one subprocess per case): replay, run code variants at candidate steps,
     export before / after / variant STEP files + canonical code
  2. main: render, keep steps whose change and distractors are visible (pixel diff),
     pick 2-3 steps per case (largest change, mixed operation roles), write images + jsonl

Usage:
  python tools/build_op_tasks.py data/cases-sample-300 build/code_states build/code_cases_stats.csv build/op_tasks [--n 33]
"""
import argparse
import ast
import copy
import csv
import json
import random
import subprocess
import sys
import traceback
import types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parent
BOOL_SWAP = {"cut_rsolid": "union_rsolid", "union_rsolid": "cut_rsolid"}
MIN_STEPS = 5          # case must have a long enough operation chain
DEDUP_DIST = 0.08      # shape-signature distance below which two cases are near duplicates
# A difference must be visible to a person, not just to a pixel counter. Checked on the
# shaded panels (VIEW 1, VIEW 2, DETAIL) at CHECK_PX: changed pixels, minus line shifts of
# ~1-2 px (morphological opening), must leave a connected region of PERCEPT_MIN of a panel.
CHECK_PX = 192
PERCEPT_MIN = 0.006
VOX_RES = 128          # voxel grid for the geometric check and the zoom box
GEOM_IOU_MAX = 0.995   # a distractor must differ from the answer by > 0.5% of volume
MAX_VARIANTS = 8       # code variants tried per step
VARIANT_TIMEOUT = 60   # s; an edited constraint/parameter can send the solver into a very long run
MAX_CAND_STEPS = 8     # steps per case that get variants (chosen by volume change, mixed roles)


# ----------------------------------------------------------------------------- code edits

def canonical(src, before_name, after_name, params=(), fname="step", in_name="before", out_name="after"):
    """Comment-free cell source with neutral names: def step(...), before -> after."""
    fdef = ast.parse(src).body[0]
    fdef.name = fname
    fdef.decorator_list = []
    ren = {before_name: in_name, after_name: out_name}
    for n in ast.walk(fdef):
        if isinstance(n, ast.Name) and n.id in ren:
            n.id = ren[n.id]
        elif isinstance(n, ast.arg) and n.arg in ren:
            n.arg = ren[n.arg]
    # signature lists exactly the names read (some sources omit some)
    reads = {n.id for n in ast.walk(fdef) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    args = sorted(reads & set(params)) + ([in_name] if in_name in reads else [])
    fdef.args.args = [ast.arg(a) for a in args]
    return ast.unparse(fdef)


def canonical_chain(srcs, names, params):
    """Steps of a chain as step_1, step_2, ...: before -> s1 -> s2 -> ... -> after.
    names: (input variable, output variable) of each original cell."""
    m, out = len(srcs), []
    for i, (src, (inp, outp)) in enumerate(zip(srcs, names)):
        out.append(canonical(src, inp, outp, params, f"step_{i + 1}",
                             "before" if i == 0 else f"s{i}", "after" if i == m - 1 else f"s{i + 1}"))
    return "\n\n".join(out)


def _num(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        v = _num(node.operand)
        return -v if v is not None else None
    return None


def _const(v):
    return ast.Constant(v) if v >= 0 else ast.UnaryOp(ast.USub(), ast.Constant(-v))


def mutations(src, param_values, rng):
    """Yield (kind, description, mutated_source) single-edit variants of a cell."""
    tree = ast.parse(src)
    out = []

    def edit(pred, apply, kind, desc):
        idx = [i for i, n in enumerate(ast.walk(tree)) if pred(n)]
        for i in idx:
            t = copy.deepcopy(tree)
            node = list(ast.walk(t))[i]
            d = apply(node)
            if d:
                out.append((kind, desc(d) if callable(desc) else desc, ast.unparse(t)))

    # 1. boolean swap
    def swap(n):
        n.func.attr = BOOL_SWAP[n.func.attr]
        return n.func.attr
    edit(lambda n: isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in BOOL_SWAP,
         swap, "boolean_swap", lambda a: f"boolean -> {a}")

    # 2. flip a 3-vector with a single non-zero component (direction / offset)
    def is_axis_vec(n):
        if not isinstance(n, ast.Tuple) or len(n.elts) != 3:
            return False
        v = [_num(e) for e in n.elts]
        return None not in v and sum(abs(x) > 1e-12 for x in v) == 1

    def flip(n):
        n.elts = [_const(-_num(e)) if abs(_num(e)) > 1e-12 else e for e in n.elts]
        return True
    edit(is_axis_vec, flip, "direction_flip", "flipped a direction/offset vector")

    # 3. scale a numeric keyword argument (counts change by +/- instead)
    def scalable(n):
        if not isinstance(n, ast.keyword):
            return False
        v = _num(n.value)
        return v is not None and abs(v) not in (0, 1)

    def scale(n):
        v = _num(n.value)
        if isinstance(v, int):
            nv = v + 2 if n.arg == "count" or v < 3 else max(1, v // 2)
        else:
            nv = round(v * rng.choice([0.5, 1.7]), 4)
        n.value = _const(nv)
        return f"{n.arg}: {v} -> {nv}"
    edit(scalable, scale, "value_scale", lambda d: d)

    # 4. swap a parameter reference for another parameter of clearly different value
    pnames = [p for p, v in param_values.items() if v is not None]

    def swappable(n):
        return isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and param_values.get(n.id) not in (None, 0)

    def pswap(n):
        v = param_values[n.id]
        cands = [p for p in pnames if p != n.id and param_values[p] and
                 0.25 < abs(param_values[p] / v) < 4 and not 0.8 < abs(param_values[p] / v) < 1.25]
        if not cands:
            return None
        new = min(cands, key=lambda p: abs(np.log(abs(param_values[p] / v))))
        old, n.id = n.id, new
        return f"{old} -> {new}"
    edit(swappable, pswap, "param_swap", lambda d: d)

    rng.shuffle(out)
    # keep variety: interleave kinds, cap total
    by_kind = {}
    for m in out:
        by_kind.setdefault(m[0], []).append(m)
    mixed = []
    while any(by_kind.values()) and len(mixed) < MAX_VARIANTS:
        for k in list(by_kind):
            if by_kind[k]:
                mixed.append(by_kind[k].pop())
    return mixed


def modify_mutations(src, existing):
    """Extra variants for fillet / chamfer steps (generic edits rarely survive there):
    fillet <-> chamfer of the same size, and the size scaled down (scaling up usually fails)."""
    tree = ast.parse(src)
    out = []
    calls = [i for i, n in enumerate(ast.walk(tree)) if isinstance(n, ast.Call) and
             isinstance(n.func, ast.Attribute) and n.func.attr in ("fillet_rsolid", "chamfer_rsolid")]
    for i in calls:
        t = copy.deepcopy(tree)
        n = list(ast.walk(t))[i]
        to_chamfer = n.func.attr == "fillet_rsolid"
        n.func.attr = "chamfer_rsolid" if to_chamfer else "fillet_rsolid"
        kws = []
        for kw in n.keywords:
            if kw.arg == ("radius" if to_chamfer else "distance"):
                kw.arg = "distance" if to_chamfer else "radius"
            elif not to_chamfer and kw.arg in ("angle", "reference_direction"):
                continue  # fillet has no such options
            kws.append(kw)
        n.keywords = kws
        out.append(("fillet_chamfer_swap", f"-> {n.func.attr}", ast.unparse(t)))
        for f in (0.5, 0.3):
            t = copy.deepcopy(tree)
            n = list(ast.walk(t))[i]
            for kw in n.keywords:
                v = _num(kw.value)
                # literals only: "R * 0.5" in an option would give the edit away
                if kw.arg in ("radius", "distance") and v is not None:
                    kw.value = _const(round(v * f, 4))
                    out.append(("value_scale", f"{n.func.attr} {kw.arg}: {v} -> {round(v * f, 4)}", ast.unparse(t)))
    seen = {m[2] for m in existing}
    return [m for m in out if m[2] not in seen]


# ----------------------------------------------------------------------------- worker

def run_variant(src, info, ns, out_step):
    """Execute one variant cell in-process; True if it produced a solid (written to out_step).
    Hangs are handled by the parent (see run_worker), not here: forking deadlocks the
    kernel's thread pool, and a watchdog thread cannot run while native code holds the GIL."""
    from extract_steps import as_occ, write_step
    try:
        loc = {}
        exec(compile(ast.parse(src), "<variant>", "exec"), ns, loc)
        res = next(iter(loc.values()))(*[ns[a] for a in info["args"]])
        occ = as_occ(res[0] if isinstance(res, tuple) else res)
        if occ is None:
            return False
        write_step(occ, out_step)
        return True
    except Exception:
        return False


def _write_json(path, obj):
    import os
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, path)


def worker(model_py, features_json, out_dir, seed=0):
    """Replay one case; at candidate steps run code variants and export STEP files."""
    sys.path.insert(0, str(TOOLS))
    from extract_steps import load_case, call_cell
    out_dir = Path(out_dir)
    feats = [c for c in json.loads(Path(features_json).read_text())["cells"] if c.get("index")]
    by_ret = {c["returns"][0]: c for c in feats}
    # @app.function helpers, so prompts can include the ones a step calls
    mod_src = Path(model_py).read_text()
    helpers = {n.name: ast.get_source_segment(mod_src, n) for n in ast.parse(mod_src).body
               if isinstance(n, ast.FunctionDef) and any(ast.unparse(d).startswith("app.function") for d in n.decorator_list)}
    rng = random.Random(seed)
    order, ns, infos = load_case(model_py)
    feature_vars = {c["returns"][0]: c["index"] for c in feats}
    # candidate steps: per role the 2 largest relative volume changes, then fill by change
    vol = {c["index"]: c["volume"] for c in feats}
    dv = {c["index"]: abs(c["volume"] - vol[c["index"] - 1]) / max(abs(vol[c["index"] - 1]), 1e-9)
          for c in feats if c["index"] >= 2}
    ranked = sorted(dv, key=lambda k: -dv[k])
    role = {c["index"]: c["role"] for c in feats}
    cand = []
    for r in sorted(set(role.values())):
        cand += [k for k in ranked if role[k] == r][:2]
    cand += [k for k in ranked if k not in cand]
    cand = set(cand[:MAX_CAND_STEPS])
    param_cells = [i for i in infos if not i["slug"]]
    # progress survives restarts: the parent kills us on a hung variant and records it
    progress_path, current_path = out_dir / "progress.json", out_dir / "current.json"
    progress = json.loads(progress_path.read_text()) if progress_path.exists() else {}
    steps = []
    for fn, info in order:
        f = by_ret.get(info["returns"][0]) if info["slug"] and info["returns"] else None
        k = f["index"] if f else None
        if k and k in cand:
            prev = [a for a in info["reads"] if feature_vars.get(a) == k - 1]
            if prev:
                d = out_dir / f"k{k:02d}"
                d.mkdir(parents=True, exist_ok=True)
                params = {}
                for name, v in ns.items():
                    if name.isupper():
                        try:
                            params[name] = float(v)
                        except Exception:
                            params[name] = None
                variants = []
                muts = mutations(info["source"], params, rng)
                if info["role"] == "modify":
                    # appended, so earlier variant indices (and the shared rng stream) are unchanged
                    muts += modify_mutations(info["source"], muts)
                for j, (kind, desc, src) in enumerate(muts):
                    key = f"k{k:02d}/var_{j:02d}"
                    if key not in progress:
                        import time
                        _write_json(current_path, {"key": key, "t": time.time()})
                        ok = run_variant(src, info, ns, d / f"var_{j:02d}.step")
                        progress[key] = "ok" if ok else "fail"
                        _write_json(progress_path, progress)
                        _write_json(current_path, {})
                    if progress[key] == "ok":
                        variants.append({"file": f"var_{j:02d}.step", "kind": kind, "edit": desc,
                                         "code": canonical(src, prev[0], info["returns"][0], params)})
                steps.append({"k": k, "slug": info["slug"], "role": info["role"], "dir": d.name,
                              "helpers": [helpers[h] for h in sorted(info["reads"] & set(helpers))],
                              "before_var": prev[0],
                              "code": canonical(info["source"], prev[0], info["returns"][0], params),
                              "variants": variants})
        res = call_cell(fn, info, ns)
        if isinstance(res, tuple):
            ns.update(zip(info["returns"], res))
    (out_dir / "steps.json").write_text(json.dumps({
        "steps": steps,
        "param_source": "\n\n".join(i["source"] for i in param_cells if i["returns"])}, indent=1))


MAX_CHAINS = 4      # chains per case and length that get variants
MUTS_PER_OP = 8     # code variants per step of a chain


def run_chain_variant(chain, j, src, ns, out_step):
    """Run chain[j:] in a scratch namespace with cell j replaced by `src`; export the result."""
    from extract_steps import as_occ, write_step
    try:
        scratch = dict(ns)
        res = None
        for i in range(j, len(chain)):
            fn, info = chain[i]
            if i == j:
                loc = {}
                exec(compile(ast.parse(src), "<variant>", "exec"), scratch, loc)
                f = next(iter(loc.values()))
            else:
                f = types.FunctionType(fn.__code__, scratch, fn.__name__, fn.__defaults__, fn.__closure__)
            res = f(*[scratch[a] for a in info["args"]])
            if isinstance(res, tuple):
                scratch.update(zip(info["returns"], res))
        occ = as_occ(res[0] if isinstance(res, tuple) else res)
        if occ is None:
            return False
        write_step(occ, out_step)
        return True
    except Exception:
        return False


def chain_worker(model_py, features_json, out_dir, chain_len, seed=0):
    """Like worker(), for chains of `chain_len` consecutive operations: each variant edits
    one step of the chain and re-runs the rest of the chain on top of it."""
    sys.path.insert(0, str(TOOLS))
    from extract_steps import load_case, call_cell
    import time
    out_dir = Path(out_dir)
    feats = [c for c in json.loads(Path(features_json).read_text())["cells"] if c.get("index")]
    by_ret = {c["returns"][0]: c for c in feats}
    feature_vars = {c["returns"][0]: c["index"] for c in feats}
    mod_src = Path(model_py).read_text()
    helpers = {n.name: ast.get_source_segment(mod_src, n) for n in ast.parse(mod_src).body
               if isinstance(n, ast.FunctionDef) and any(ast.unparse(d).startswith("app.function") for d in n.decorator_list)}
    order, ns, infos = load_case(model_py)
    cell = {}
    for fn, info in order:
        f = by_ret.get(info["returns"][0]) if info["slug"] and info["returns"] else None
        if f:
            prev = [a for a in info["reads"] if feature_vars.get(a) == f["index"] - 1]
            cell[f["index"]] = (fn, info, prev[0] if prev else None)
    vol = {c["index"]: c["volume"] for c in feats}
    last = max(vol)
    starts = []
    for k in range(2, last - chain_len + 2):
        ks = range(k, k + chain_len)
        if all(i in cell and cell[i][2] for i in ks) and \
                any(cell[i][1]["role"] in ("add", "subtract", "pattern", "intersect") for i in ks):
            change = abs(vol[k + chain_len - 1] - vol[k - 1]) / max(abs(vol[k - 1]), 1e-9)
            starts.append((change, k))
    starts.sort(reverse=True)
    picked = []
    for _, k in starts:  # largest overall change first, chains not overlapping
        if all(abs(k - p) >= chain_len for p in picked):
            picked.append(k)
        if len(picked) >= MAX_CHAINS:
            break
    ends = {k + chain_len - 1: k for k in picked}
    param_cells = [i for i in infos if not i["slug"]]
    progress_path, current_path = out_dir / "progress.json", out_dir / "current.json"
    progress = json.loads(progress_path.read_text()) if progress_path.exists() else {}
    steps = []
    for fn, info in order:
        f = by_ret.get(info["returns"][0]) if info["slug"] and info["returns"] else None
        if f and f["index"] in ends:  # every input of the chain exists now
            k = ends[f["index"]]
            ks = list(range(k, k + chain_len))
            chain = [(cell[i][0], cell[i][1]) for i in ks]
            names = [(cell[i][2], cell[i][1]["returns"][0]) for i in ks]
            srcs = [cell[i][1]["source"] for i in ks]
            params = {}
            for name, v in ns.items():
                if name.isupper():
                    try:
                        params[name] = float(v)
                    except Exception:
                        params[name] = None
            d = out_dir / f"c{k:02d}"
            d.mkdir(parents=True, exist_ok=True)
            variants = []
            for j in range(chain_len):
                muts = mutations(srcs[j], params, random.Random(f"{seed}-{k}-{j}"))[:MUTS_PER_OP]
                for t, (kind, desc, src) in enumerate(muts):
                    key = f"c{k:02d}/s{j}_v{t:02d}"
                    fname = f"s{j}_v{t:02d}.step"
                    if key not in progress:
                        _write_json(current_path, {"key": key, "t": time.time()})
                        ok = run_chain_variant(chain, j, src, ns, d / fname)
                        progress[key] = "ok" if ok else "fail"
                        _write_json(progress_path, progress)
                        _write_json(current_path, {})
                    if progress[key] == "ok":
                        alt = srcs[:j] + [src] + srcs[j + 1:]
                        variants.append({"file": fname, "kind": kind, "edit": f"step {j + 1}: {desc}",
                                         "code": canonical_chain(alt, names, params)})
            reads = set().union(*(cell[i][1]["reads"] for i in ks))
            steps.append({"k": k, "len": chain_len, "dir": d.name,
                          "slug": " + ".join(cell[i][1]["slug"] for i in ks),
                          "role": "+".join(cell[i][1]["role"] for i in ks),
                          "helpers": [helpers[h] for h in sorted(reads & set(helpers))],
                          "code": canonical_chain(srcs, names, params), "variants": variants})
        res = call_cell(fn, info, ns)
        if isinstance(res, tuple):
            ns.update(zip(info["returns"], res))
    (out_dir / "steps.json").write_text(json.dumps({
        "steps": steps,
        "param_source": "\n\n".join(i["source"] for i in param_cells if i["returns"])}, indent=1))


# ----------------------------------------------------------------------------- main

def feature(r):
    """Shape signature (bbox proportions, face count, face-type mix) used for de-duplication."""
    size = np.sort([float(r["size_x"]), float(r["size_y"]), float(r["size_z"])])[::-1]
    f = max(int(r["faces"]), 1)
    return np.array([size[1] / size[0], size[2] / size[0], np.log(f) / 4,
                     int(r["n_plane"]) / f, int(r["n_cylinder"]) / f, int(r["n_bspline"]) / f])


def select_cases(stats_csv, states, n):
    rows = {r["id"]: r for r in csv.DictReader(open(stats_csv))}
    good = []
    for cid, r in rows.items():
        fj = states / cid / "features.json"
        if not fj.exists():
            continue
        f = json.loads(fj.read_text())
        if not f["complete"]:
            continue
        idx = [c for c in f["cells"] if c.get("index")]
        if len(idx) < MIN_STEPS:
            continue
        if abs(idx[-1]["volume"] - float(r["volume"])) > 1e-3 * abs(float(r["volume"])):
            continue  # replay does not reproduce rebuild.step
        good.append(r)
    good.sort(key=lambda r: (-int(r["faces"]), -int(r["code_bytes"])))
    kept = []
    for r in good:
        if all(np.linalg.norm(feature(r) - feature(k)) >= DEDUP_DIST for k in kept):
            kept.append(r)
    return kept  # ranked; caller takes as many as needed


def run_worker(args, max_restarts=30):
    """Run the case worker; kill and restart it whenever one variant exceeds VARIANT_TIMEOUT
    (that variant is recorded as a timeout and skipped on restart)."""
    import time
    cid, model_py, fj, out, chain = args
    out = Path(out)
    if (out / "steps.json").exists():
        return cid, "cached"
    out.mkdir(parents=True, exist_ok=True)
    timeouts = 0
    for _ in range(max_restarts):
        p = subprocess.Popen([sys.executable, __file__, "--worker", model_py, fj, str(out), str(chain)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, cwd=out)
        hung = None
        while p.poll() is None:
            time.sleep(1)
            try:
                cur = json.loads((out / "current.json").read_text())
            except Exception:
                cur = {}
            if cur.get("key") and time.time() - cur["t"] > VARIANT_TIMEOUT:
                hung = cur["key"]
                p.kill()
                p.wait()
                break
        if hung is None:
            err = p.stderr.read()
            if p.returncode == 0:
                return cid, f"ok ({timeouts} variant timeouts)"
            return cid, "fail: " + (err.strip().splitlines() or ["?"])[-1][:200]
        prog_path = out / "progress.json"
        prog = json.loads(prog_path.read_text()) if prog_path.exists() else {}
        prog[hung] = "timeout"
        _write_json(prog_path, prog)
        _write_json(out / "current.json", {})
        timeouts += 1
    return cid, "fail: too many restarts"


def perceptible(a, b):
    """Largest connected region of visible change between two check renders, as a fraction
    of one panel, max over panels. Line shifts of 1-2 px are removed by an opening."""
    from scipy import ndimage as ndi
    A, B = np.asarray(a, float) / 255, np.asarray(b, float) / 255
    n = A.shape[1] // A.shape[0]
    m = ndi.binary_opening(np.abs(A - B).max(axis=2) > 0.08, structure=np.ones((3, 3)))
    best = 0.0
    for k in range(n):
        p = m[:, k * A.shape[0]:(k + 1) * A.shape[0]]
        if p.any():
            lab, _ = ndi.label(p)
            best = max(best, np.bincount(lab.ravel())[1:].max() / p.size)
    return float(best)


def voxel_grids(paths, bounds):
    """Occupancy grids of several STEP files on one VOX_RES grid (single process)."""
    from harbor_grade import load, solids, triangles, voxelize
    lo, hi = bounds
    h = float((hi - lo).max()) / VOX_RES
    origin = lo - h
    dims = tuple(int(x) for x in np.ceil((hi - lo) / h).astype(int) + 2)
    grids = {}
    for key, p in paths.items():
        shape = load(p)
        grids[key] = voxelize([triangles(sd, 0.25 * h) for sd in solids(shape)], origin, h, dims, None)
    return grids, origin, h


def zoom_box(change, origin, h, bounds):
    """3D box around changed voxels, padded, at least 12% of the part's diagonal."""
    idx = np.argwhere(change)
    lo = origin + idx.min(axis=0) * h
    hi = origin + (idx.max(axis=0) + 1) * h
    diag = float(np.linalg.norm(bounds[1] - bounds[0]))
    size = np.maximum(hi - lo, 1e-9)
    pad = np.maximum(0.2 * size, 0.04 * diag)
    lo, hi = lo - pad, hi + pad
    c, half = (lo + hi) / 2, np.maximum((hi - lo) / 2, 0.06 * diag)
    lo, hi = np.maximum(c - half, bounds[0]), np.minimum(c + half, bounds[1])  # stay on the part
    return np.array([lo, hi])


ZOOM_MAX = 0.75  # no DETAIL panel when the zoom box spans most of the part (nothing to magnify)


def build_case(cid, work, states, out, max_steps=3):
    """Render, validate and pick 2-3 steps for one case. Saves before / after / distractor
    renders (with a DETAIL zoom panel) and returns one record per step; answer positions
    are assigned globally in main."""
    sys.path.insert(0, str(TOOLS))
    from render_views import render_dual, load_render_mesh
    meta = json.loads((work / "steps.json").read_text())
    state = {int(p.name[6:8]): p for p in (states / cid).glob("state_*.step")}
    meshes = {}

    def mesh(path):
        if path not in meshes:
            meshes[path] = load_render_mesh(path)
        return meshes[path]

    def frame(paths):
        ms = [mesh(p)[0] for p in paths]
        return np.array([np.min([m.bounds[0] for m in ms], axis=0), np.max([m.bounds[1] for m in ms], axis=0)])

    evaluated = []
    for st in meta["steps"]:
        k, d, m = st["k"], work / st["dir"], st.get("len", 1)
        files = {"before": state[k - 1], "after": state[k + m - 1]}
        files.update({v["file"]: d / v["file"] for v in st["variants"]})
        bounds = frame(files.values())
        grids, origin, h = voxel_grids(files, bounds)
        change = grids["before"] ^ grids["after"]
        if not change.any():
            continue  # the operation changes less than one voxel
        roi = zoom_box(change, origin, h, bounds)
        if np.ptp(roi, axis=0).max() >= ZOOM_MAX * np.ptp(bounds, axis=0).max():
            detail = None
            imgs = {key: render_dual(mesh(files[key]), bounds, CHECK_PX, label=False, xray=False)
                    for key in ("before", "after")}
            change_vis = perceptible(imgs["before"], imgs["after"])
        else:  # zoom from whichever view shows the operation better
            views = []
            for vi in (0, 1):
                imgs = {key: render_dual(mesh(files[key]), bounds, CHECK_PX, label=False, xray=False, detail=(vi, roi))
                        for key in ("before", "after")}
                views.append((perceptible(imgs["before"], imgs["after"]), vi))
            change_vis, vi = max(views)
            detail = (vi, roi)
        if change_vis < PERCEPT_MIN:
            continue
        small = {key: render_dual(mesh(p), bounds, CHECK_PX, label=False, xray=False, detail=detail)
                 for key, p in files.items()}
        a = grids["after"]
        chosen = []
        for v in sorted(st["variants"], key=lambda v: -perceptible(small[v["file"]], small["after"])):
            g = grids[v["file"]]
            union = np.count_nonzero(a | g)
            if union == 0 or np.count_nonzero(a & g) / union > GEOM_IOU_MAX:
                continue  # not a real change of shape
            if perceptible(small[v["file"]], small["after"]) < PERCEPT_MIN:
                continue
            if any(perceptible(small[v["file"]], small[c["file"]]) < PERCEPT_MIN for c in chosen):
                continue
            if v["code"] == st["code"] or any(v["code"] == c["code"] for c in chosen):
                continue
            chosen.append(v)
        kinds = []  # prefer distinct kinds among the 3 distractors
        for v in chosen:
            if v["kind"] not in [c["kind"] for c in kinds]:
                kinds.append(v)
        for v in chosen:
            if len(kinds) >= 3:
                break
            if v not in kinds:
                kinds.append(v)
        if len(kinds) >= 3:
            evaluated.append({"st": st, "change": change_vis, "distractors": kinds[:3], "files": files,
                              "bounds": bounds, "detail": detail})

    # up to max_steps: most visible operations first, one per role while possible
    evaluated.sort(key=lambda c: -c["change"])
    picked, roles = [], set()
    for c in evaluated:
        if len(picked) < max_steps and c["st"]["role"] not in roles:
            picked.append(c)
            roles.add(c["st"]["role"])
    for c in evaluated:
        if len(picked) >= max_steps:
            break
        if c not in picked:
            picked.append(c)
    picked.sort(key=lambda c: c["st"]["k"])
    if len(picked) < min(2, max_steps):
        return []

    records = []
    ctx = meta["param_source"]
    for c in picked:
        st, k, m = c["st"], c["st"]["k"], c["st"].get("len", 1)
        d = out / cid / (f"k{k:02d}" if m == 1 else f"c{m}k{k:02d}")
        d.mkdir(parents=True, exist_ok=True)
        render = lambda key: render_dual(mesh(c["files"][key]), c["bounds"], 384, detail=c["detail"])
        render("before").save(d / "before.png")
        render("after").save(d / "after.png")
        dis = []
        for v in c["distractors"]:
            tile = d / f"opt_{Path(v['file']).stem}.png"
            render(v["file"]).save(tile)
            dis.append({"tile": str(tile), "code": v["code"], "kind": v["kind"], "edit": v["edit"]})
        ctx_k = ctx + ("\n\n# helper functions\n" + "\n\n".join(st["helpers"]) if st["helpers"] else "")
        records.append({"case": cid, "step": k, "chain": m, "role": st["role"], "feature": st["slug"], "dir": str(d),
                        "ctx": ctx_k, "code": st["code"], "distractors": dis,
                        "visibility": round(c["change"], 4)})
    return records


VIEWS_TEXT = ("Each image shows the part in panels: two opposite isometric views (camera at "
              "+X,-Y,+Z, then at -X,+Y,-Z; Z up), an X-ray wireframe from the first view's direction "
              "(visible edges solid, hidden edges dashed) and, when the change is small, a DETAIL panel "
              "that zooms on the orange box drawn in one of the views. All images in this question "
              "share the same scale, framing and zoom box.")
API_TEXT = ("The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before the "
            "operation(s) and `after` is the resulting solid.")


def make_items(rec, answer_pos, rng, out):
    """Place the true option at answer_pos (distractors shuffled around it), compose the
    options sheet, and return the forward item for one step or chain."""
    from PIL import Image, ImageDraw, ImageFont
    d, cid, k = Path(rec["dir"]), rec["case"], rec["step"]
    dis = rec["distractors"][:]
    rng.shuffle(dis)
    opts = dis[:answer_pos] + [{"tile": str(d / "after.png"), "code": rec["code"], "kind": "true"}] + dis[answer_pos:]
    letters = "ABCD"
    font = ImageFont.truetype("Helvetica.ttc", 30)
    tiles = [Image.open(o["tile"]) for o in opts]
    w, h = tiles[0].size
    sheet = Image.new("RGB", (2 * w, 2 * h), "white")
    for i, tile in enumerate(tiles):
        tile = tile.copy()
        ImageDraw.Draw(tile).text((10, 6), letters[i], fill=(200, 30, 30), font=font)
        sheet.paste(tile, ((i % 2) * w, (i // 2) * h))
    dr = ImageDraw.Draw(sheet)
    dr.line([(w, 0), (w, 2 * h)], fill=(150, 150, 150), width=3)
    dr.line([(0, h), (2 * w, h)], fill=(150, 150, 150), width=3)
    sheet.save(d / "forward_options.png")
    m = rec.get("chain", 1)
    rel = lambda name: f"{cid}/{d.name}/{name}"
    answer = letters[answer_pos]
    options = {letters[i]: {"kind": o["kind"], "edit": o.get("edit")} for i, o in enumerate(opts)}
    task = f"t3-fwd-{cid}-k{k:02d}" if m == 1 else f"t3-fwd{m}-{cid}-k{k:02d}"
    if m == 1:
        ops = f"Operation:\n```python\n{rec['code']}\n```"
        question = "Which candidate is `after`, the result of applying the operation to `before`?"
    else:
        ops = (f"Operations, applied in order: `step_1` takes `before`, each step takes the previous "
               f"step's result, and `step_{m}` returns `after`.\n```python\n{rec['code']}\n```")
        question = f"Which candidate is `after`, the result of applying all {m} operations to `before`?"
    return [{"case": cid, "step": k, "chain": m, "task": task, "role": rec["role"], "feature": rec["feature"],
             "id": f"{cid}_{d.name}_fwd", "type": "op_forward_mcq",
             "prompt": (f"{API_TEXT}\n\nParameters:\n```python\n{rec['ctx']}\n```\n\n{ops}\n\n"
                        f"Image 1 shows `before`. Image 2 shows four candidate results A-D. {VIEWS_TEXT}\n"
                        f"{question} Answer with a single letter."),
             "images": [rel("before.png"), rel("forward_options.png")],
             "answer": answer, "options": options, "grading": "exact_letter"}]


def build_case_safe(args):
    try:
        return build_case(*args)
    except Exception:
        traceback.print_exc()
        return []


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        chain = int(sys.argv[5]) if len(sys.argv) > 5 else 1
        if chain == 1:
            worker(*sys.argv[2:5])
        else:
            chain_worker(*sys.argv[2:5], chain)
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("cases")
    ap.add_argument("states")
    ap.add_argument("stats")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=33)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--chain", type=int, default=1, help="operations per question (1 = single step)")
    ap.add_argument("--case-list", help="catalog.csv of an earlier build: use exactly these cases")
    a = ap.parse_args()
    cases, states, out = Path(a.cases), Path(a.states), Path(a.out)
    work = out / ("_work" if a.chain == 1 else f"_work_chain{a.chain}")
    max_steps = 3 if a.chain == 1 else 2
    ranked = select_cases(a.stats, states, a.n)
    if a.case_list:
        keep = [r["id"] for r in csv.DictReader(open(a.case_list))]
        ranked = sorted((r for r in ranked if r["id"] in keep), key=lambda r: keep.index(r["id"]))
        a.n = len(ranked)
    print(f"{len(ranked)} eligible cases (complete, verified, >= {MIN_STEPS} steps, deduplicated)")
    records, used, pos = [], [], 0
    while len(used) < a.n and pos < len(ranked):
        batch = ranked[pos:pos + (a.n - len(used)) + 4]
        pos += len(batch)
        jobs = [(r["id"], str((cases / r["id"] / "model.py").resolve()),
                 str((states / r["id"] / "features.json").resolve()), str((work / r["id"]).resolve()), a.chain)
                for r in batch]
        with ProcessPoolExecutor(a.jobs) as ex:
            for cid, status in ex.map(run_worker, jobs):
                print(cid, "worker", status, flush=True)
        ready = [r for r in batch if (work / r["id"] / "steps.json").exists()]
        with ProcessPoolExecutor(a.jobs) as ex:
            built = list(ex.map(build_case_safe, [(r["id"], work / r["id"], states, out, max_steps) for r in ready]))
        for r, recs in zip(ready, built):
            if len(used) >= a.n:
                break
            cid = r["id"]
            if recs:
                used.append(r)
                records += recs
                print(cid, f"faces={r['faces']}", "steps", [x["step"] for x in recs],
                      [x["role"] for x in recs], flush=True)
            else:
                print(cid, "skipped (not enough usable steps)", flush=True)
    # balanced answers: each letter used len/4 (+-1) times, order shuffled with the seed
    rng = random.Random(a.seed)
    positions = [i % 4 for i in range(len(records))]
    rng.shuffle(positions)
    items = []
    for rec, pos_ in zip(records, positions):
        items += make_items(rec, pos_, rng, out)
    with open(out / "tasks.jsonl", "w") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    with open(out / "catalog.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(used[0]))
        w.writeheader()
        w.writerows(used)
    print(f"{len(used)} cases, {len(items)} items -> {out / 'tasks.jsonl'}")


if __name__ == "__main__":
    main()
