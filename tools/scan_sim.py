"""Simulated 3D scanning of a STEP model by ray casting.

Mimics a standard turntable workflow: the part rests on an opaque table on its
flattest side (shortest bounding-box axis is "up") and the depth sensor follows
a helical path around it (several turns, elevation rising from low to high),
always aimed at the bounding-box centre. Then the part is flipped onto its
opposite face and scanned again; both passes are merged (already registered).
Every pixel casts a ray; the first hit becomes a point only if it is also
lit by the projector (offset by a triangulation baseline), so narrow bores,
slots and deep pockets come back with holes as on a real structured-light
scanner. Points deep inside concavities (high ambient occlusion) are dropped
with rising probability to mimic inter-reflection decoding failures, so small
bores and pockets lose their walls/bottoms. Remaining holes come from genuine
occlusion, plus
grazing-angle dropout and range-dependent noise like a real structured-light /
ToF sensor. Points stay in the STEP file's coordinates.

Usage:
  python tools/scan_sim.py build/bench_100/models/scan2step/m000_abc.step out_dir [--seed 0]
  python tools/scan_sim.py --catalog build/bench_100/catalog.csv --task scan2step build/scan_out
"""
import argparse
import csv
import json
from dataclasses import dataclass, asdict, field
from pathlib import Path

import numpy as np
import trimesh

from step_mesh import step_to_trimesh


@dataclass
class ScannerConfig:
    helix_turns: float = 3.0                # sensor turns per pass
    stops_per_turn: int = 16                # captures per turn
    elev_range_deg: tuple = (10.0, 75.0)    # helix elevation, low -> high, above the table
    flip_pass: bool = True                  # second pass with the part flipped over
    turntable: bool = True                  # opaque table under the part; False = free-floating
    width: int = 320                        # sensor resolution
    height: int = 240
    fov_deg: float = 40.0                   # horizontal FOV
    standoff: float = 1.15                  # distance margin (1.0 = bbox sphere fills FOV)
    baseline: float = 0.25                  # camera-projector baseline, fraction of standoff distance
    edge_px: int = 1                        # flying-pixel filter: drop pixels within edge_px of ...
    edge_rel: float = 0.01                  # ... a depth jump larger than edge_rel * range
    ao_rays: int = 16                       # inter-reflection: hemisphere rays per point
    ao_radius_rel: float = 0.08             # occluders counted within this distance (x bbox diag)
    ao_start: float = 0.45                  # occlusion fraction where dropout starts ...
    ao_full: float = 0.85                   # ... and where every point is lost
    max_incidence_deg: float = 78.0         # drop hits steeper than this (no return), camera and projector
    noise_rel: float = 2e-4                 # sigma along ray, fraction of bbox diag ...
    noise_range_gain: float = 1.0           # ... scaled by (range / mean range)^2 * gain
    dropout: float = 0.02                   # random per-pixel dropout
    jitter_deg: float = 3.0                 # random pose jitter per stop
    max_points: int = 40000                 # final cloud size (voxel/random downsample)


def look_at(eye, target, up=np.array([0.0, 0.0, 1.0])):
    f = target - eye
    f /= np.linalg.norm(f)
    if abs(f @ up) > 0.999:
        up = np.array([0.0, 1.0, 0.0])
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return r, u, f


def frame(up):
    """Orthonormal (h1, h2, up) with h1/h2 spanning the turntable plane."""
    h1 = np.cross(up, [1.0, 0, 0] if abs(up[0]) < 0.9 else [0, 1.0, 0])
    h1 /= np.linalg.norm(h1)
    return h1, np.cross(up, h1), up


def sensor_poses(center, radius, up, cfg, rng, pass_id=0):
    """Helical trajectory: azimuth sweeps helix_turns * 360 deg while elevation ramps up."""
    h1, h2, up = frame(up)
    n = int(round(cfg.helix_turns * cfg.stops_per_turn))
    az0 = rng.uniform(0, 360)
    e_lo, e_hi = cfg.elev_range_deg
    poses = []
    for k in range(n):
        t = k / max(n - 1, 1)
        az = np.radians(az0 + 360 * cfg.helix_turns * t + rng.normal(0, cfg.jitter_deg))
        e = np.radians(e_lo + (e_hi - e_lo) * t + rng.normal(0, cfg.jitter_deg))
        d = np.cos(e) * np.cos(az) * h1 + np.cos(e) * np.sin(az) * h2 + np.sin(e) * up
        poses.append({"pass": pass_id, "up": up.tolist(),
                      "azimuth_deg": float(np.degrees(az)) % 360,
                      "elevation_deg": float(np.degrees(e)),
                      "eye": (center + radius * d).tolist()})
    return poses


def with_table(mesh, center, up, rest_level, diag):
    """Append an opaque square table (2 triangles) at rest_level along up."""
    h1, h2, _ = frame(up)
    base = center + (rest_level - center @ up - 1e-4 * diag) * up
    L = 2 * diag
    quad = np.array([base + sx * L * h1 + sy * L * h2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return trimesh.Trimesh(np.vstack([mesh.vertices, quad]),
                           np.vstack([mesh.faces, len(mesh.vertices) + np.array([[0, 1, 2], [0, 2, 3]])]),
                           process=False)


def cast_view(mesh, eye, target, up, cfg):
    r, u, f = look_at(np.asarray(eye), target, up)
    tx = np.tan(np.radians(cfg.fov_deg) / 2)
    ty = tx * cfg.height / cfg.width
    xs = (np.arange(cfg.width) + 0.5) / cfg.width * 2 - 1
    ys = (np.arange(cfg.height) + 0.5) / cfg.height * 2 - 1
    gx, gy = np.meshgrid(xs * tx, ys * ty)
    dirs = f + gx[..., None] * r - gy[..., None] * u
    dirs = (dirs / np.linalg.norm(dirs, axis=-1, keepdims=True)).reshape(-1, 3)
    origins = np.broadcast_to(eye, dirs.shape)
    locs, ray_idx, tri_idx = mesh.ray.intersects_location(origins, dirs, multiple_hits=False)
    return locs, dirs[ray_idx], tri_idx, ray_idx


def depth_edge_mask(locs, eye, ray_idx, cfg):
    """True for hits near a depth discontinuity (mixed / flying pixels), as real
    scanners discard them. Misses count as infinitely far."""
    D = np.full(cfg.height * cfg.width, np.inf)
    D[ray_idx] = np.linalg.norm(locs - eye, axis=1)
    D = D.reshape(cfg.height, cfg.width)
    k = cfg.edge_px
    P = np.pad(D, k, constant_values=np.inf)
    edge = np.zeros_like(D, bool)
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            if dy or dx:
                nb = P[k + dy:k + dy + cfg.height, k + dx:k + dx + cfg.width]
                with np.errstate(invalid="ignore"):
                    edge |= ~(np.abs(nb - D) <= cfg.edge_rel * D)
    return edge.reshape(-1)[ray_idx]


def ambient_occlusion(mesh, pts, nrm, cfg, diag, rng):
    """Fraction of cosine-weighted hemisphere rays (around nrm) blocked within
    ao_radius_rel * diag. ~0 on open faces, ~0.5 in a 90 deg inner corner, ->1 in deep bores."""
    k = cfg.ao_rays
    n = np.repeat(nrm, k, axis=0)
    t1 = np.cross(n, np.where(np.abs(n[:, :1]) < 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]]))
    t1 /= np.linalg.norm(t1, axis=1, keepdims=True)
    t2 = np.cross(n, t1)
    u1, u2 = rng.random(len(n)), rng.random(len(n))
    r, phi = np.sqrt(u1), 2 * np.pi * u2
    d = (r * np.cos(phi))[:, None] * t1 + (r * np.sin(phi))[:, None] * t2 + np.sqrt(1 - u1)[:, None] * n
    o = np.repeat(pts, k, axis=0) + 1e-3 * diag * n
    hits, ray, _ = mesh.ray.intersects_location(o, d, multiple_hits=False)
    blocked = np.zeros(len(o), bool)
    blocked[ray] = np.linalg.norm(hits - o[ray], axis=1) < cfg.ao_radius_rel * diag
    return blocked.reshape(-1, k).mean(axis=1)


def scan(mesh, cfg, seed=0):
    rng = np.random.default_rng(seed)
    lo, hi = mesh.bounds
    center = (lo + hi) / 2
    diag = float(np.linalg.norm(hi - lo))
    radius = cfg.standoff * (diag / 2) / np.tan(np.radians(cfg.fov_deg) / 2 * cfg.height / cfg.width)
    up_axis = int(np.argmin(hi - lo))
    n_part = len(mesh.faces)
    # pass 0: resting on the min side; pass 1: flipped, resting on the max side
    passes = [(np.eye(3)[up_axis], lo[up_axis])]
    if cfg.flip_pass:
        passes.append((-np.eye(3)[up_axis], -hi[up_axis]))
    poses, targets = [], []
    for pid, (up, rest) in enumerate(passes):
        tgt = with_table(mesh, center, up, rest, diag) if cfg.turntable else mesh
        for p in sensor_poses(center, radius, up, cfg, rng, pid):
            poses.append(p)
            targets.append(tgt)
    cos_max = np.cos(np.radians(cfg.max_incidence_deg))

    pts, nrm, vid = [], [], []
    hit_tris = np.zeros(n_part, bool)
    for i, (p, target) in enumerate(zip(poses, targets)):
        eye = np.asarray(p["eye"])
        tri_normals = target.face_normals
        locs, dirs, tri, ray_idx = cast_view(target, eye, center, np.asarray(p["up"]), cfg)
        n = tri_normals[tri]
        cosang = np.abs(np.einsum("ij,ij->i", n, dirs))
        keep = (tri < n_part) & (cosang > cos_max) & (rng.random(len(locs)) > cfg.dropout)
        keep &= ~depth_edge_mask(locs, eye, ray_idx, cfg)
        locs, dirs, n, tri = locs[keep], dirs[keep], n[keep], tri[keep]
        # triangulation: the projector (offset sideways by the baseline) must also see the point
        right, _, _ = look_at(eye, center, np.asarray(p["up"]))
        proj = eye + cfg.baseline * radius * right
        pv = locs - proj
        pdist = np.linalg.norm(pv, axis=1)
        pdirs = pv / pdist[:, None]
        hit_d = np.full(len(locs), np.inf)
        plocs, pray, _ = target.ray.intersects_location(np.broadcast_to(proj, pdirs.shape), pdirs,
                                                         multiple_hits=False)
        hit_d[pray] = np.linalg.norm(plocs - proj, axis=1)
        lit = (hit_d > pdist - 1e-3 * diag) & (np.abs(np.einsum("ij,ij->i", n, pdirs)) > cos_max)
        locs, dirs, n, tri = locs[lit], dirs[lit], n[lit], tri[lit]
        rng_dist = np.linalg.norm(locs - eye, axis=1)
        sigma = cfg.noise_rel * diag * cfg.noise_range_gain * (rng_dist / radius) ** 2
        locs = locs + dirs * rng.normal(0, 1, len(locs))[:, None] * sigma[:, None]
        # orient normals toward the sensor (scanner software convention)
        flip = np.einsum("ij,ij->i", n, dirs) > 0
        n = np.where(flip[:, None], -n, n)
        hit_tris[tri] = True
        pts.append(locs); nrm.append(n); vid.append(np.full(len(locs), i, np.int16))
        p["n_points"] = int(len(locs))

    pts, nrm, vid = np.vstack(pts), np.vstack(nrm), np.concatenate(vid)
    # inter-reflection dropout, spatially coherent so the same patch fails in every
    # view (a real hole, not thinning): average occlusion per voxel, compare with a
    # per-voxel random threshold in [ao_start, ao_full]
    ao = ambient_occlusion(mesh, pts, nrm, cfg, diag, rng)
    _, inv = np.unique(np.floor((pts - lo) / (diag / 200)).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    ao_vox = np.bincount(inv, ao) / np.bincount(inv)
    thresh = cfg.ao_start + (cfg.ao_full - cfg.ao_start) * rng.random(inv.max() + 1)
    ok = ao_vox[inv] < thresh[inv]
    pts, nrm, vid = pts[ok], nrm[ok], vid[ok]
    raw_count = len(pts)
    # coverage on the raw cloud: a surface sample counts as scanned only if a scan
    # point lies within tol AND has a matching normal (so rim points on a face
    # next to a bore do not "cover" the bore wall)
    from scipy.spatial import cKDTree
    tol = diag / 400
    samples, s_face = trimesh.sample.sample_surface(mesh, 50000, seed=seed)
    s_n = mesh.face_normals[s_face]
    dd, ii = cKDTree(pts).query(samples, k=16, distance_upper_bound=tol)
    valid = np.isfinite(dd)
    ii = np.where(valid, ii, 0)
    agree = np.abs(np.einsum("skj,sj->sk", nrm[ii], s_n)) > 0.8
    covered = (valid & agree).any(axis=1)

    # voxel downsample (one random point per voxel), then random cap
    if len(pts) > cfg.max_points:
        voxel = diag / 400
        keys = np.floor((pts - lo) / voxel).astype(np.int64)
        perm = rng.permutation(len(pts))
        _, first = np.unique(keys[perm], axis=0, return_index=True)
        sel = perm[first]
        if len(sel) > cfg.max_points:
            sel = rng.choice(sel, cfg.max_points, replace=False)
        pts, nrm, vid = pts[sel], nrm[sel], vid[sel]

    stats = {
        "bbox_min": lo.tolist(), "bbox_max": hi.tolist(), "bbox_diag": diag,
        "up_axis": "xyz"[up_axis],
        "sensor_radius": float(radius), "n_views": len(poses), "n_passes": len(passes),
        "raw_points": int(raw_count), "points": int(len(pts)),
        "coverage_area_frac": float(covered.mean()), "coverage_tol": tol,
        "hit_triangle_area_frac": float(mesh.area_faces[hit_tris].sum() / mesh.area),
    }
    coverage = {"samples": samples.astype(np.float32), "covered": covered}
    return pts, nrm, vid, poses, stats, coverage


def write_ply(path, pts, nrm, vid):
    data = np.zeros(len(pts), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"),
                                     ("nx", "<f4"), ("ny", "<f4"), ("nz", "<f4"),
                                     ("view", "<i2")])
    for k, a in zip("xyz", pts.T):
        data[k] = a
    for k, a in zip(("nx", "ny", "nz"), nrm.T):
        data[k] = a
    data["view"] = vid
    header = ("ply\nformat binary_little_endian 1.0\n"
              f"element vertex {len(pts)}\n"
              "property float x\nproperty float y\nproperty float z\n"
              "property float nx\nproperty float ny\nproperty float nz\n"
              "property short view\nend_header\n")
    with open(path, "wb") as fh:
        fh.write(header.encode())
        fh.write(data.tobytes())


def run_one(step_path, out_dir, cfg, seed=0, model_id=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    model_id = model_id or Path(step_path).stem
    mesh = step_to_trimesh(step_path)
    pts, nrm, vid, poses, stats, coverage = scan(mesh, cfg, seed)
    np.savez_compressed(out_dir / f"{model_id}_coverage.npz", **coverage)
    write_ply(out_dir / f"{model_id}.ply", pts, nrm, vid)
    np.savetxt(out_dir / f"{model_id}.xyz", pts, fmt="%.4f")
    meta = {"model_id": model_id, "step": str(step_path), "seed": seed,
            "mesh_triangles": int(len(mesh.faces)), "watertight": bool(mesh.is_watertight),
            "scanner": asdict(cfg), "stats": stats, "views": poses}
    (out_dir / f"{model_id}.json").write_text(json.dumps(meta, indent=1))
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+", help="STEP file + out dir, or out root with --catalog")
    ap.add_argument("--catalog")
    ap.add_argument("--task", default="scan2step")
    ap.add_argument("--ids", help="comma-separated model_ids (catalog mode)")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    cfg = ScannerConfig()
    if args.catalog:
        root = Path(args.catalog).parent
        out_root = Path(args.inputs[0])
        rows = [r for r in csv.DictReader(open(args.catalog)) if r["task"] == args.task]
        if args.ids:
            ids = set(args.ids.split(","))
            rows = [r for r in rows if r["model_id"] in ids]
        for r in rows:
            try:
                m = run_one(root / r["step"], out_root / r["model_id"], cfg, args.seed, r["model_id"])
                s = m["stats"]
                print(f"{r['model_id']} {r['dataset']:10s} faces={r['faces']:>5} "
                      f"pts={s['points']:>6} coverage={s['coverage_area_frac']:.3f}")
            except Exception as e:  # keep the batch going, report failures
                print(f"{r['model_id']} FAILED: {e}")
    else:
        m = run_one(args.inputs[0], args.inputs[1], cfg, args.seed)
        print(json.dumps(m["stats"], indent=1))


if __name__ == "__main__":
    main()
