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
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parent
BOOL_SWAP = {"cut_rsolid": "union_rsolid", "union_rsolid": "cut_rsolid"}
MIN_STEPS = 5          # case must have a long enough operation chain
DEDUP_DIST = 0.08      # shape-signature distance below which two cases are near duplicates
VIS_DIFF = 0.004       # min fraction of changed pixels for a change to count as visible
VIS_DIFF_MODIFY = 0.0015  # fillets / chamfers change little area; lower bar for role "modify"


def vis_threshold(role):
    return VIS_DIFF_MODIFY if role == "modify" else VIS_DIFF
MAX_VARIANTS = 8       # code variants tried per step
VARIANT_TIMEOUT = 60   # s; an edited constraint/parameter can send the solver into a very long run
MAX_CAND_STEPS = 8     # steps per case that get variants (chosen by volume change, mixed roles)


# ----------------------------------------------------------------------------- code edits

def canonical(src, before_name, after_name, params=()):
    """Comment-free cell source with neutral names: def step(...), before, after."""
    fdef = ast.parse(src).body[0]
    fdef.name = "step"
    fdef.decorator_list = []
    ren = {before_name: "before", after_name: "after"}
    for n in ast.walk(fdef):
        if isinstance(n, ast.Name) and n.id in ren:
            n.id = ren[n.id]
        elif isinstance(n, ast.arg) and n.arg in ren:
            n.arg = ren[n.arg]
    # signature lists exactly the names read (some sources omit some)
    reads = {n.id for n in ast.walk(fdef) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    args = sorted(reads & set(params)) + (["before"] if "before" in reads else [])
    fdef.args.args = [ast.arg(a) for a in args]
    return ast.unparse(fdef)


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


# ----------------------------------------------------------------------------- main

def pixel_diff(a, b):
    a, b = np.asarray(a, float) / 255, np.asarray(b, float) / 255
    return float((np.abs(a - b).max(axis=2) > 0.08).mean())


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
    cid, model_py, fj, out = args
    out = Path(out)
    if (out / "steps.json").exists():
        return cid, "cached"
    out.mkdir(parents=True, exist_ok=True)
    timeouts = 0
    for _ in range(max_restarts):
        p = subprocess.Popen([sys.executable, __file__, "--worker", model_py, fj, str(out)],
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


def build_case(cid, work, states, out):
    """Render, validate and pick 2-3 steps for one case. Saves before / after / distractor
    renders and returns one record per step; answer positions are assigned globally in main."""
    from PIL import Image, ImageDraw, ImageFont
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

    # visible change of every candidate step first (2 renders each), largest first
    steps = []
    for st in meta["steps"]:
        k = st["k"]
        b = frame([state[k - 1], state[k]])
        change = pixel_diff(render_dual(mesh(state[k - 1]), b, 160, label=False),
                            render_dual(mesh(state[k]), b, 160, label=False))
        if change >= vis_threshold(st["role"]):
            steps.append((change, st))
    steps.sort(key=lambda x: -x[0])

    cands, roles = [], set()
    for change, st in steps:
        if len(cands) >= 3:
            break
        if st["role"] in roles and len(steps) - steps.index((change, st)) > 3 - len(cands):
            continue  # try other roles first while enough steps remain
        k, d = st["k"], work / st["dir"]
        files = {"before": state[k - 1], "after": state[k]}
        files.update({v["file"]: d / v["file"] for v in st["variants"]})
        bounds = frame(files.values())
        small = {key: render_dual(mesh(p), bounds, 160, label=False) for key, p in files.items()}
        thr = vis_threshold(st["role"])
        chosen = []
        for v in sorted(st["variants"], key=lambda v: -pixel_diff(small[v["file"]], small["after"])):
            img = small[v["file"]]
            if pixel_diff(img, small["after"]) < thr:
                continue
            if any(pixel_diff(img, small[c["file"]]) < thr for c in chosen):
                continue
            if v["code"] == st["code"] or any(v["code"] == c["code"] for c in chosen):
                continue
            chosen.append(v)
        # prefer distinct kinds among the 3 distractors
        kinds = []
        for v in chosen:
            if v["kind"] not in [c["kind"] for c in kinds]:
                kinds.append(v)
        for v in chosen:
            if len(kinds) >= 3:
                break
            if v not in kinds:
                kinds.append(v)
        if len(kinds) < 3:
            continue
        cands.append({"st": st, "change": change, "distractors": kinds[:3], "files": files, "bounds": bounds})
        roles.add(st["role"])
    picked = sorted(cands, key=lambda c: c["st"]["k"])
    if len(picked) < 2:
        return []

    records = []
    ctx = meta["param_source"]
    for c in picked:
        st, k = c["st"], c["st"]["k"]
        d = out / cid / f"k{k:02d}"
        d.mkdir(parents=True, exist_ok=True)
        render_dual(mesh(c["files"]["before"]), c["bounds"], 384).save(d / "before.png")
        render_dual(mesh(c["files"]["after"]), c["bounds"], 384).save(d / "after.png")
        dis = []
        for v in c["distractors"]:
            tile = d / f"opt_{Path(v['file']).stem}.png"
            render_dual(mesh(c["files"][v["file"]]), c["bounds"], 384).save(tile)
            dis.append({"tile": str(tile), "code": v["code"], "kind": v["kind"], "edit": v["edit"]})
        ctx_k = ctx + ("\n\n# helper functions\n" + "\n\n".join(st["helpers"]) if st["helpers"] else "")
        records.append({"case": cid, "step": k, "role": st["role"], "feature": st["slug"], "dir": str(d),
                        "ctx": ctx_k, "code": st["code"], "distractors": dis})
    return records


VIEWS_TEXT = ("Each image shows the part in three panels: two opposite isometric views (left: camera at "
              "+X,-Y,+Z; middle: camera at -X,+Y,-Z; Z up) and an X-ray wireframe from the left view's "
              "direction (visible edges solid, hidden edges dashed). All images in this question share "
              "the same scale and framing.")
API_TEXT = ("The code uses the SimpleCADAPI Python SDK (`scad`); `before` is the solid before this "
            "operation and the function returns the new solid `after`.")


def make_items(rec, answer_pos, rng, out):
    """Place the true option at answer_pos (distractors shuffled around it), compose the
    forward options sheet, and return the forward + inverse items for one step."""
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
    rel = lambda name: f"{cid}/k{k:02d}/{name}"
    answer = letters[answer_pos]
    options = {letters[i]: {"kind": o["kind"], "edit": o.get("edit")} for i, o in enumerate(opts)}
    base = {"case": cid, "step": k, "role": rec["role"], "feature": rec["feature"]}
    code_block = "\n\n".join(f"Option {letters[i]}:\n```python\n{o['code']}\n```" for i, o in enumerate(opts))
    return [
        {**base, "id": f"{cid}_k{k:02d}_fwd", "type": "op_forward_mcq",
         "prompt": (f"{API_TEXT}\n\nParameters:\n```python\n{rec['ctx']}\n```\n\n"
                    f"Operation:\n```python\n{rec['code']}\n```\n\n"
                    f"Image 1 shows `before`. Image 2 shows four candidate results A-D. {VIEWS_TEXT}\n"
                    "Which candidate is `after`, the result of applying the operation to `before`? "
                    "Answer with a single letter."),
         "images": [rel("before.png"), rel("forward_options.png")],
         "answer": answer, "options": options, "grading": "exact_letter"},
        {**base, "id": f"{cid}_k{k:02d}_inv", "type": "op_inverse_mcq",
         "prompt": (f"{API_TEXT}\n\nParameters:\n```python\n{rec['ctx']}\n```\n\n"
                    f"Image 1 shows `before`, image 2 shows `after`. {VIEWS_TEXT}\n\n"
                    f"Which operation turns `before` into `after`?\n\n{code_block}\n\n"
                    "Answer with a single letter."),
         "images": [rel("before.png"), rel("after.png")],
         "answer": answer, "options": options, "grading": "exact_letter"},
    ]


def build_case_safe(args):
    try:
        return build_case(*args)
    except Exception:
        traceback.print_exc()
        return []


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        worker(*sys.argv[2:5])
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("cases")
    ap.add_argument("states")
    ap.add_argument("stats")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=33)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    cases, states, out = Path(a.cases), Path(a.states), Path(a.out)
    work = out / "_work"
    ranked = select_cases(a.stats, states, a.n)
    print(f"{len(ranked)} eligible cases (complete, verified, >= {MIN_STEPS} steps, deduplicated)")
    records, used, pos = [], [], 0
    while len(used) < a.n and pos < len(ranked):
        batch = ranked[pos:pos + (a.n - len(used)) + 4]
        pos += len(batch)
        jobs = [(r["id"], str((cases / r["id"] / "model.py").resolve()),
                 str((states / r["id"] / "features.json").resolve()), str((work / r["id"]).resolve()))
                for r in batch]
        with ProcessPoolExecutor(a.jobs) as ex:
            for cid, status in ex.map(run_worker, jobs):
                print(cid, "worker", status, flush=True)
        ready = [r for r in batch if (work / r["id"] / "steps.json").exists()]
        with ProcessPoolExecutor(a.jobs) as ex:
            built = list(ex.map(build_case_safe, [(r["id"], work / r["id"], states, out) for r in ready]))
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
                print(cid, "skipped (fewer than 2 usable steps)", flush=True)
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
