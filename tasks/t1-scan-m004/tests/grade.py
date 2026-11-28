"""YetBetterCAD Bench grader for STEP answers (copied into every T1/T2 task's tests/).

  python3 grade.py <answer.step> <reference.step[.gz]> <out_dir>

Writes <out_dir>/reward.txt and <out_dir>/metrics.json.

  reward = IoU^4 * (0.5 + 0.5 * topo)

IoU^4: the last few percent of overlap matter most (IoU 0.9 -> 0.66, 0.95 -> 0.81).
topo in [0, 1] compares B-rep structure (face / edge / vertex / solid counts and the mix
of surface types), so a bounding box or a blob with the right volume cannot score well.
Volume IoU is computed on voxels, not with B-rep booleans or point classification
(both break on non-manifold or coincident geometry). Each solid is tessellated, then
voxelised by ray parity along X, Y and Z with a per-voxel majority vote; assemblies are
voxelised solid by solid and OR-ed, so touching or overlapping solids do not cancel.
Work is split into (shape, solid, axis) jobs over a process pool. The answer is compared
in place: no re-alignment, so position, orientation and absolute size all count.
"""
import gzip
import json
import math
import multiprocessing as mp
import os
from concurrent.futures import ProcessPoolExecutor
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import (GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane, GeomAbs_Sphere,
                         GeomAbs_Torus)
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Bnd import Bnd_Box
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import (TopAbs_EDGE, TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID,
                        TopAbs_VERTEX)
from OCP.TopExp import TopExp

try:  # OCP 7.9 (task image)
    from OCP.TopTools import TopTools_IndexedMapOfShape as _ShapeMap
except ImportError:  # OCP 8.0
    from OCP.collections import IndexedMap_TopoDS_Shape_TopTools_ShapeMapHasher as _ShapeMap
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

VOXELS = 256  # voxels along the longest side of the union bounding box
PAIR_CHUNK = 4_000_000  # max (triangle, column) candidate pairs held in memory at once
IOU_POWER = 4
TOPO_FLOOR = 0.5  # reward = IoU^4 * (TOPO_FLOOR + (1 - TOPO_FLOOR) * topo)
SURFACE_KINDS = {GeomAbs_Plane: "plane", GeomAbs_Cylinder: "cylinder", GeomAbs_Cone: "cone",
                 GeomAbs_Sphere: "sphere", GeomAbs_Torus: "torus"}  # anything else: "freeform"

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
    return out or [shape]  # a bare shell / compound without solids is voxelised as a whole


def triangles(shape, deflection):
    """(T, 3, 3) float64 triangles of one shape (meshed in place)."""
    BRepMesh_IncrementalMesh(shape, deflection, False, 0.3, True)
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
    return np.concatenate(tris) if tris else np.zeros((0, 3, 3))


def _parity(job):
    """Occupancy of one solid's sub-grid by ray parity along one axis.
    job = (tris, axis, origin, h, lo_idx, shape). Rays run through voxel centres along
    `axis`; every surface crossing toggles inside/outside from the next centre on, so
    occupancy is the running count of toggles mod 2 (np.add.at + cumsum)."""
    tris, axis, origin, h, lo_idx, shape = job
    u, v = [a for a in range(3) if a != axis]
    n = np.array(shape)
    # rays slightly off the centres (irrational fractions) so they do not graze edges
    cu = origin[u] + (lo_idx[u] + np.arange(n[u]) + 0.5 + 1.31e-4) * h
    cv = origin[v] + (lo_idx[v] + np.arange(n[v]) + 0.5 + 2.71e-4) * h
    toggles = np.zeros(tuple(n[a] + (1 if a == axis else 0) for a in range(3)), np.uint8)
    P = tris[:, :, [u, v]]
    W = tris[:, :, axis]
    iu0 = np.clip(np.ceil((P[:, :, 0].min(1) - cu[0]) / h), 0, n[u]).astype(np.int64)
    iu1 = np.clip(np.floor((P[:, :, 0].max(1) - cu[0]) / h), -1, n[u] - 1).astype(np.int64)
    iv0 = np.clip(np.ceil((P[:, :, 1].min(1) - cv[0]) / h), 0, n[v]).astype(np.int64)
    iv1 = np.clip(np.floor((P[:, :, 1].max(1) - cv[0]) / h), -1, n[v] - 1).astype(np.int64)
    su, sv = np.maximum(iu1 - iu0 + 1, 0), np.maximum(iv1 - iv0 + 1, 0)
    cnt = su * sv
    keep = np.nonzero(cnt)[0]
    # chunk triangles so the expanded (triangle, column) pairs fit in memory
    cs = np.cumsum(cnt[keep])
    start = 0
    while start < len(keep):
        base = cs[start - 1] if start else 0
        stop = max(int(np.searchsorted(cs, base + PAIR_CHUNK, side="right")), start + 1)
        ids = keep[start:stop]
        start = stop
        c = cnt[ids]
        t = np.repeat(ids, c)
        local = np.arange(c.sum()) - np.repeat(np.cumsum(c) - c, c)
        iu = iu0[t] + local // sv[t]
        iv = iv0[t] + local % sv[t]
        pu, pv = cu[iu], cv[iv]
        a, b, cc = P[t, 0], P[t, 1], P[t, 2]
        # signed areas -> barycentric weights of the ray in the projected triangle
        e0 = (b[:, 0] - pu) * (cc[:, 1] - pv) - (cc[:, 0] - pu) * (b[:, 1] - pv)
        e1 = (cc[:, 0] - pu) * (a[:, 1] - pv) - (a[:, 0] - pu) * (cc[:, 1] - pv)
        e2 = (a[:, 0] - pu) * (b[:, 1] - pv) - (b[:, 0] - pu) * (a[:, 1] - pv)
        area = e0 + e1 + e2
        inside = (np.abs(area) > 1e-18) & (((e0 >= 0) & (e1 >= 0) & (e2 >= 0)) |
                                           ((e0 <= 0) & (e1 <= 0) & (e2 <= 0)))
        if not inside.any():
            continue
        t, iu, iv = t[inside], iu[inside], iv[inside]
        w = (e0[inside] * W[t, 0] + e1[inside] * W[t, 1] + e2[inside] * W[t, 2]) / area[inside]
        k = np.floor((w - origin[axis]) / h - lo_idx[axis] - 0.5).astype(np.int64) + 1
        k = np.clip(k, 0, n[axis])
        idx = [None, None, None]
        idx[axis], idx[u], idx[v] = k, iu, iv
        np.add.at(toggles, tuple(idx), 1)
    occ = (np.cumsum(toggles, axis=axis, dtype=np.uint32) & 1).astype(bool)
    occ = np.take(occ, np.arange(n[axis]), axis=axis)
    return np.packbits(occ), occ.shape


def voxelize(shape_solids, origin, h, dims, pool):
    """OR over solids of the per-solid X/Y/Z parity majority, on the global grid."""
    grid = np.zeros(dims, bool)
    jobs, meta = [], []
    for tris in shape_solids:
        if not len(tris):
            continue
        lo = np.clip(np.floor((tris.reshape(-1, 3).min(0) - origin) / h).astype(int) - 1, 0, dims)
        hi = np.clip(np.ceil((tris.reshape(-1, 3).max(0) - origin) / h).astype(int) + 1, 0, dims)
        shape = tuple(int(x) for x in hi - lo)
        if min(shape) <= 0:
            continue
        for axis in range(3):
            jobs.append((tris, axis, origin, h, lo, shape))
        meta.append((lo, shape))
    results = list(pool.map(_parity, jobs)) if pool else [_parity(j) for j in jobs]
    for i, (lo, shape) in enumerate(meta):
        votes = sum(np.unpackbits(p)[:np.prod(s)].reshape(s).astype(np.uint8)
                    for p, s in results[3 * i:3 * i + 3])
        sl = tuple(slice(lo[a], lo[a] + shape[a]) for a in range(3))
        grid[sl] |= votes >= 2
    return grid


def voxel_iou(a, b, res=VOXELS):
    lo_a, hi_a = bounds(a)
    lo_b, hi_b = bounds(b)
    lo, hi = np.minimum(lo_a, lo_b), np.maximum(hi_a, hi_b)
    h = float((hi - lo).max()) / res
    origin = lo - h  # one empty voxel of margin
    dims = tuple(int(x) for x in np.ceil((hi - lo) / h).astype(int) + 2)
    defl = 0.25 * h  # tessellation finer than a voxel
    tri_a = [triangles(s, defl) for s in solids(a)]
    tri_b = [triangles(s, defl) for s in solids(b)]
    workers = min(os.cpu_count() or 1, 8)
    ctx = mp.get_context("spawn")  # workers only run numpy; never fork an OCCT process
    with ProcessPoolExecutor(workers, mp_context=ctx) as pool:
        ga = voxelize(tri_a, origin, h, dims, pool)
        gb = voxelize(tri_b, origin, h, dims, pool)
    union = np.count_nonzero(ga | gb)
    iou = np.count_nonzero(ga & gb) / union if union else 0.0
    return float(iou), {"grid": list(dims), "voxel_mm": h, "workers": workers,
                        "answer_voxels": int(ga.sum()), "reference_voxels": int(gb.sum())}


def count(shape, kind):
    m = _ShapeMap()
    TopExp.MapShapes_s(shape, kind, m)
    return m.Extent()


def topo_signature(shape):
    kinds = {k: 0 for k in list(SURFACE_KINDS.values()) + ["freeform"]}
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    seen = _ShapeMap()
    while exp.More():
        f = exp.Current()
        exp.Next()
        if seen.Contains(f):
            continue
        seen.Add(f)
        kinds[SURFACE_KINDS.get(BRepAdaptor_Surface(_as_face(f)).GetType(), "freeform")] += 1
    return {"solids": count(shape, TopAbs_SOLID), "faces": count(shape, TopAbs_FACE),
            "edges": count(shape, TopAbs_EDGE), "vertices": count(shape, TopAbs_VERTEX),
            "surface_kinds": kinds}


def topo_score(sa, sr):
    """Mean of per-item similarities in [0, 1].
    Counts: sqrt(min/max), lenient to convention (a cylinder stored as 1 or 2 faces
    gives 0.71) but harsh to a 6-face box standing in for a 300-face part (0.14).
    Surface mix: 1 - total variation distance between face-type distributions."""
    parts = {}
    for k in ("solids", "faces", "edges", "vertices"):
        a, r = sa[k], sr[k]
        parts[k] = 1.0 if a == r else (math.sqrt(min(a, r) / max(a, r)) if max(a, r) else 1.0)
    ka, kr = sa["surface_kinds"], sr["surface_kinds"]
    na, nr = max(sum(ka.values()), 1), max(sum(kr.values()), 1)
    parts["surface_mix"] = 1 - 0.5 * sum(abs(ka[k] / na - kr[k] / nr) for k in kr)
    return float(np.mean(list(parts.values()))), parts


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
    iou, vox = voxel_iou(ans, ref)
    m["iou_method"] = "voxel ray-parity, 3-axis majority"
    m["voxels"] = vox
    sig_a, sig_r = topo_signature(ans), topo_signature(ref)
    m["topo"], m["topo_parts"] = topo_score(sig_a, sig_r)
    m["topo_answer"], m["topo_reference"] = sig_a, sig_r
    m["iou"] = float(min(max(iou, 0.0), 1.0))
    m["reward"] = m["iou"] ** IOU_POWER * (TOPO_FLOOR + (1 - TOPO_FLOOR) * m["topo"])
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
    answer, reference, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    try:
        metrics = grade(answer, reference)
    except Exception as e:
        metrics = {"valid": False, "iou": 0.0, "error": f"grader error: {e}"}
    reward = metrics.get("reward", 0.0)
    reward = reward if math.isfinite(reward) else 0.0
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1))
    (out / "reward.txt").write_text(f"{reward:.6f}\n")
    print(json.dumps(metrics))
