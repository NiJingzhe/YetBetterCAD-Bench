"""YetBetterCAD Bench grader for STEP answers (copied into every T1/T2 task's tests/).

  python3 grade.py <answer.step> <reference.step[.gz]> <out_dir>

Writes <out_dir>/reward.txt (volume IoU in [0, 1]) and <out_dir>/metrics.json.
Volume IoU comes from an exact OpenCASCADE boolean (common), run in a child process
with a time limit; if it fails or times out (an arbitrary answer can make a boolean
very slow), it falls back to Monte-Carlo point classification. The answer is compared in place: no
re-alignment, so position, orientation and absolute size all count.
"""
import gzip
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Bnd import Bnd_Box
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE, TopAbs_IN, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt

BOOL_TIMEOUT = 120  # s
MC_POINTS = 4000

# OCP renamed static methods between releases (Face_s -> Face, Add_s kept); resolve once
_as_face = getattr(TopoDS, "Face_s", None) or TopoDS.Face
_as_solid = getattr(TopoDS, "Solid_s", None) or TopoDS.Solid


def load(path):
    path = Path(path)
    if path.suffix == ".gz":
        tmp = tempfile.NamedTemporaryFile(suffix=".step", delete=False)
        with gzip.open(path, "rb") as src, open(tmp.name, "wb") as dst:
            shutil.copyfileobj(src, dst)
        path = Path(tmp.name)
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone:
        raise ValueError(f"cannot read STEP: {path}")
    reader.TransferRoots()
    return reader.OneShape()


def volume(shape):
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    return abs(g.Mass())


def bounds(shape):
    box = Bnd_Box()
    BRepBndLib.Add_s(shape, box)
    lo, hi = box.CornerMin(), box.CornerMax()
    return np.array([lo.X(), lo.Y(), lo.Z()]), np.array([hi.X(), hi.Y(), hi.Z()])


def surface_samples(shape, n, rng):
    """Area-weighted random points on the tessellated surface."""
    lo, hi = bounds(shape)
    BRepMesh_IncrementalMesh(shape, 1e-3 * float(np.linalg.norm(hi - lo)), False, 0.3, True)
    tris = []
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face = _as_face(exp.Current())
        exp.Next()
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is None:
            continue
        trsf = loc.Transformation()
        v = np.array([[p.X(), p.Y(), p.Z()] for p in
                      (tri.Node(i).Transformed(trsf) for i in range(1, tri.NbNodes() + 1))])
        t = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)]) - 1
        tris.append(v[t])
    if not tris:
        return np.zeros((0, 3))
    tris = np.concatenate(tris)
    area = 0.5 * np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    idx = rng.choice(len(tris), n, p=area / area.sum())
    a, b = rng.random(n), rng.random(n)
    flip = a + b > 1
    a[flip], b[flip] = 1 - a[flip], 1 - b[flip]
    t = tris[idx]
    return t[:, 0] + a[:, None] * (t[:, 1] - t[:, 0]) + b[:, None] * (t[:, 2] - t[:, 0])


def solids(shape):
    out, exp = [], TopExp_Explorer(shape, TopAbs_SOLID)
    while exp.More():
        out.append(_as_solid(exp.Current()))
        exp.Next()
    return out


def membership(shape, pts, tol):
    """Boolean mask: point inside any solid of shape. One classifier per solid, reused,
    and only for points inside that solid's bounding box."""
    out = np.zeros(len(pts), bool)
    for sol in solids(shape):
        lo, hi = bounds(sol)
        cand = np.nonzero(~out & np.all((pts >= lo) & (pts <= hi), axis=1))[0]
        if not len(cand):
            continue
        cls = BRepClass3d_SolidClassifier(sol)
        for i in cand:
            cls.Perform(gp_Pnt(*map(float, pts[i])), tol)
            if cls.State() == TopAbs_IN:
                out[i] = True
    return out


def mc_iou(a, b, rng, n=MC_POINTS):
    lo_a, hi_a = bounds(a)
    lo_b, hi_b = bounds(b)
    lo, hi = np.minimum(lo_a, lo_b), np.maximum(hi_a, hi_b)
    pts = rng.uniform(lo, hi, (n, 3))
    tol = 1e-6 * float(np.linalg.norm(hi - lo))
    ia, ib = membership(a, pts, tol), membership(b, pts, tol)
    union = (ia | ib).sum()
    return float((ia & ib).sum() / union) if union else 0.0


def exact_intersection(answer, reference):
    """Common volume from a child process, or None on failure / timeout."""
    try:
        p = subprocess.run([sys.executable, __file__, "--intersect", str(answer), str(reference)],
                           capture_output=True, text=True, timeout=BOOL_TIMEOUT)
        return float(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else None
    except (subprocess.TimeoutExpired, ValueError, IndexError):
        return None


def grade(answer, reference):
    rng = np.random.default_rng(0)
    ref = load(reference)
    m = {"valid": False, "iou": 0.0}
    if not Path(answer).exists():
        m["error"] = "no answer file at " + str(answer)
        return m
    try:
        ans = load(answer)
    except Exception as e:  # unreadable STEP scores 0
        m["error"] = str(e)
        return m
    va, vr = volume(ans), volume(ref)
    if va <= 0:
        m["error"] = "answer has no solid volume"
        return m
    m["valid"] = True
    inter = exact_intersection(answer, reference)
    iou = None if inter is None else inter / (va + vr - inter)
    if iou is not None and -1e-6 <= iou <= 1.0 + 1e-6:
        m["iou_method"] = "exact_boolean"
    else:
        iou = mc_iou(ans, ref, rng)
        m["iou_method"] = f"monte_carlo, {MC_POINTS} points (boolean failed or timed out)"
    m["iou"] = float(min(max(iou, 0.0), 1.0))
    lo_r, hi_r = bounds(ref)
    lo_a, hi_a = bounds(ans)
    diag = float(np.linalg.norm(hi_r - lo_r))
    ext_r, ext_a = hi_r - lo_r, hi_a - lo_a
    m["bbox_rel_err"] = float(np.max(np.abs(ext_a - ext_r) / np.maximum(ext_r, 1e-9)))
    m["volume_rel_err"] = float(abs(va - vr) / vr) if vr > 0 else None
    # same seed for both, so identical shapes sample identical points (chamfer exactly 0)
    sa = surface_samples(ans, 8000, np.random.default_rng(1))
    sr = surface_samples(ref, 8000, np.random.default_rng(1))
    if len(sa) and len(sr):
        from scipy.spatial import cKDTree
        cd = (cKDTree(sr).query(sa)[0].mean() + cKDTree(sa).query(sr)[0].mean()) / 2
        m["chamfer_over_diag"] = float(cd / diag)
    return m


if __name__ == "__main__":
    if sys.argv[1] == "--intersect":
        op = BRepAlgoAPI_Common(load(sys.argv[2]), load(sys.argv[3]))
        op.Build()
        if not op.IsDone():
            sys.exit(1)
        print(volume(op.Shape()))
        sys.exit(0)
    answer, reference, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    try:
        metrics = grade(answer, reference)
    except Exception as e:
        metrics = {"valid": False, "iou": 0.0, "error": f"grader error: {e}"}
    reward = metrics["iou"] if math.isfinite(metrics["iou"]) else 0.0
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1))
    (out / "reward.txt").write_text(f"{reward:.6f}\n")
    print(json.dumps(metrics))
