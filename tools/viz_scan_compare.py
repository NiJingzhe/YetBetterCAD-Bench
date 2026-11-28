"""Side-by-side preview of the clean vs realistic scan of a model, plus Poisson
reconstructions (open3d) so double surfaces, spikes and holes become visible.

Row 1: reference | clean cloud | realistic by material (outliers red) | by intensity | by signed
       deviation from the true surface, top and bottom (the flipped pass shows as a colour shift)
Row 2: Poisson of clean | Poisson of realistic (top, bottom) | both Poisson meshes coloured by
       signed deviation from the true surface | zoomed cross-section slab
Meshes are ray-cast (Embree z-buffer); red = back side of the surface seen (inside-out sheets).

Usage: python tools/viz_scan_compare.py build/bench_100 build/scan_out_realistic/clean \
         build/scan_out_realistic/realistic m014 m024 --out build/previews_realistic
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import open3d as o3d
import trimesh
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
from scan_sim import read_ply, MATERIAL_NAMES

MAT_COLORS = np.array([[0.62, 0.62, 0.58], [0.25, 0.55, 0.95], [0.12, 0.12, 0.12], [0.95, 0.75, 0.2]])


def load(root, mid):
    meta = json.loads((Path(root) / mid / f"{mid}.json").read_text())
    d = read_ply(Path(root) / mid / f"{mid}.ply")
    P = np.stack([d["x"], d["y"], d["z"]], 1).astype(float)
    N = np.stack([d["nx"], d["ny"], d["nz"]], 1).astype(float)
    lab = Path(root) / mid / f"{mid}_labels.npz"
    return meta, P, N, d["view"], (dict(np.load(lab)) if lab.exists() else None)


def poisson(P, N, depth=8):
    pcd = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(P))
    pcd.normals = o3d.utility.Vector3dVector(N)
    mesh, dens = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pcd, depth=depth, n_threads=1)
    # trim surface Poisson invented far from any sample (true holes), not a density quantile
    V = np.asarray(mesh.vertices)
    sp = np.median(cKDTree(P).query(P, k=2)[0][:, 1])
    mesh.remove_vertices_by_mask(cKDTree(P).query(V)[0] > 4 * sp)
    return trimesh.Trimesh(np.asarray(mesh.vertices), np.asarray(mesh.triangles), process=False)


def signed_dev(truth, P, n=400000):
    """Approximate signed distance: point-to-plane to the nearest dense surface sample."""
    S, f = trimesh.sample.sample_surface(truth, n, seed=0)
    d, i = cKDTree(S).query(P)
    side = np.einsum("ij,ij->i", P - S[i], truth.face_normals[f[i]])
    return np.where(d > 4 * np.abs(side), d * np.sign(side), side)


def cam(el, az):
    e, z = np.radians(el), np.radians(az)
    return np.array([np.cos(e) * np.cos(z), np.cos(e) * np.sin(z), np.sin(e)])


def raycast(mesh, c, r, el, az, res=480, face_val=None, lim=1.0):
    """Orthographic Embree render (grey Lambert, back faces red, white background);
    with face_val, faces are coloured by it (coolwarm, +-lim) instead."""
    f = -cam(el, az)
    up = np.array([0, 0, 1.0])
    rt = np.cross(f, up); rt /= np.linalg.norm(rt)
    u = np.cross(rt, f)
    g = (np.arange(res) + 0.5) / res * 2 - 1
    gx, gy = np.meshgrid(g * r, -g * r)
    o = c - 3 * r * f + gx[..., None] * rt + gy[..., None] * u
    o = o.reshape(-1, 3)
    d = np.broadcast_to(f, o.shape)
    img = np.ones((res * res, 3))
    tri, ray = mesh.ray.intersects_id(o, d, multiple_hits=False)
    n = mesh.face_normals[tri]
    light = -f + 0.6 * u + 0.3 * rt
    light /= np.linalg.norm(light)
    sh = 0.25 + 0.75 * np.abs(n @ light)
    back = n @ f > 0
    if face_val is None:
        img[ray] = np.where(back[:, None], [0.9, 0.35, 0.3], [0.75, 0.78, 0.82]) * sh[:, None]
    else:
        col = plt.get_cmap("coolwarm")(np.clip(face_val[tri] / lim / 2 + 0.5, 0, 1))[:, :3]
        img[ray] = col * (0.55 + 0.45 * sh[:, None])
    return img.reshape(res, res, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bench")
    ap.add_argument("clean_root")
    ap.add_argument("real_root")
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--out", default="previews")
    a = ap.parse_args()
    rows = {r["model_id"]: r for r in csv.DictReader(open(Path(a.bench) / "catalog.csv"))}
    Path(a.out).mkdir(parents=True, exist_ok=True)
    # Poisson first and single-threaded: multi-threaded PoissonRecon intermittently aborts ("Failed to close loop")
    meshes = {}
    for mid in a.ids:
        clouds = {k: load(root, mid)[1:3] for k, root in (("clean", a.clean_root), ("real", a.real_root))}
        meshes[mid] = {k: poisson(*v) for k, v in clouds.items()}
    for mid in a.ids:
        render(a, rows[mid], mid, meshes[mid])


def render(a, row, mid, meshes):
    from step_mesh import step_to_trimesh
    mc, Pc, Nc, _, _ = load(a.clean_root, mid)
    mr, Pr, Nr, Vr, lab = load(a.real_root, mid)
    s, sc = mr["stats"], mc["stats"]
    truth = step_to_trimesh(Path(a.bench) / row["step"])
    sdev = signed_dev(truth, Pr)
    mdev = {k: signed_dev(truth, m.triangles_center) for k, m in meshes.items()}
    ua = "xyz".index(s["up_axis"])
    perm = [(ua + 1) % 3, (ua + 2) % 3, ua]
    for m in meshes.values():
        m.vertices = m.vertices[:, perm]
    Pc, Nc, Pr, Nr = Pc[:, perm], Nc[:, perm], Pr[:, perm], Nr[:, perm]
    lo, hi = np.array(s["bbox_min"])[perm], np.array(s["bbox_max"])[perm]
    c, r, diag = (lo + hi) / 2, (hi - lo).max() / 2, s["bbox_diag"]
    view_pass = np.array([v["pass"] for v in mr["views"]])[Vr]
    out = lab["outlier"] > 0
    el, az = 30, 45

    def frame3d(ax, title):
        ax.view_init(el, az)
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.axis("off")
        ax.set_title(title, fontsize=9)

    def cloud(ax, P, N, colors, title, cmap=None, vmin=None, vmax=None, shade=True):
        facing = (N @ cam(el, az) > 0) | out if P is Pr else N @ cam(el, az) > 0
        sz = np.where(out[facing], 5.0, 1.0) if P is Pr else 1.0
        if cmap is None:
            sh = 0.45 + 0.55 * np.clip(N @ (cam(el, az) + np.array([0, 0, 0.5])) / 1.2, 0, 1)
            colors = np.clip(colors * (sh[:, None] if shade else 1), 0, 1)
            if P is Pr:
                colors[out] = (0.9, 0.05, 0.05)
        ax.scatter(P[facing, 0], P[facing, 1], P[facing, 2], s=sz, c=colors[facing], linewidths=0,
                   depthshade=False, cmap=cmap, vmin=vmin, vmax=vmax)
        frame3d(ax, title)

    fig = plt.figure(figsize=(30, 11))
    ax = fig.add_subplot(2, 6, 1)
    ax.imshow(Image.open(Path(a.bench) / row["isometric"]))
    ax.set_title(f"{mid} reference ({row['dataset']}, {row['faces']} faces, {row['solids']} solids)", fontsize=9)
    ax.axis("off")
    cloud(fig.add_subplot(2, 6, 2, projection="3d"), Pc, Nc, np.tile([0.55, 0.6, 0.65], (len(Pc), 1)),
          f"clean: {sc['points']} pts, coverage {sc['coverage_area_frac']:.1%}")
    mats = " ".join(f"{m}={k}" for m, k in zip(MATERIAL_NAMES, ("grey", "blue", "black", "yellow")))
    cloud(fig.add_subplot(2, 6, 3, projection="3d"), Pr, Nr, MAT_COLORS[lab["material"]],
          f"realistic by material ({mats}), outliers red")
    cloud(fig.add_subplot(2, 6, 4, projection="3d"), Pr, Nr, lab["intensity"],
          f"realistic intensity (SNR/ref), coverage {s['coverage_area_frac']:.1%}", cmap="inferno", vmin=0, vmax=1)
    lim = 1.5e-3 * diag
    cloud(fig.add_subplot(2, 6, 5, projection="3d"), Pr, Nr, sdev,
          f"signed deviation from true surface (+-{lim:.2f} mm)", cmap="coolwarm", vmin=-lim, vmax=lim)
    el, az = -40, 225
    cloud(fig.add_subplot(2, 6, 6, projection="3d"), Pr, Nr, sdev, "signed deviation, from below",
          cmap="coolwarm", vmin=-lim, vmax=lim)
    for k, (key, e_, a_, zoom, title) in enumerate((
            ("clean", 30, 45, 1, "Poisson (depth 8) of clean cloud"),
            ("real", 30, 45, 1, "Poisson of realistic cloud"),
            ("real", -40, 225, 1, "Poisson of realistic, from below"),
            ("clean_dev", -40, 225, 1, "Poisson of clean, deviation from truth, below"),
            ("real_dev", -40, 225, 1, "Poisson of realistic, deviation from truth, below"))):
        ax = fig.add_subplot(2, 6, 7 + k)
        mk = key.replace("_dev", "")
        ax.imshow(raycast(meshes[mk], c, r, e_, a_, face_val=mdev[mk] if key.endswith("_dev") else None, lim=lim))
        ax.set_title(title + (" (red = back side)" if k == 2 else ""), fontsize=9)
        ax.axis("off")
    # zoomed slab through the centre (normal = display x): pass 0 vs pass 1 layers
    ax = fig.add_subplot(2, 6, 12)
    th = diag / 150
    slab_c, slab_r = np.abs(Pc[:, 0] - c[0]) < th, np.abs(Pr[:, 0] - c[0]) < th
    p0, p1 = slab_r & (view_pass == 0) & ~out, slab_r & (view_pass == 1) & ~out
    zc = c[1:]
    if p0.any() and p1.any():
        d, _ = cKDTree(Pr[p0][:, 1:]).query(Pr[p1][:, 1:])
        cand = Pr[p1][d < diag / 300][:, 1:]
        if len(cand):
            zc = cand[np.argmin(np.linalg.norm(cand - np.median(cand, 0), axis=1))]
    w = diag * 0.025
    for m, col, lbl, sz in ((slab_c, "#999999", "clean", 4), (p0, "#1f77b4", "realistic pass 0", 6),
                            (p1, "#ff7f0e", "realistic pass 1 (flipped)", 6),
                            (slab_r & out, "#d62728", "outliers", 10)):
        P = Pc if m is slab_c else Pr
        ax.scatter(P[m, 1], P[m, 2], s=sz, c=col, label=lbl, linewidths=0)
    ax.set_xlim(zc[0] - w, zc[0] + w); ax.set_ylim(zc[1] - w, zc[1] + w); ax.set_aspect("equal")
    ax.legend(fontsize=7, loc="upper right", markerscale=2)
    ax.set_title(f"cross-section slab {2 * th:.2f} mm thick (window {2 * w:.1f} mm)", fontsize=9)
    reg = s["registration"]["passes"][-1]
    fig.suptitle(f"{mid}: outliers {s['outlier_ratio']:.2%} (ghost {s['ghost_points']}, flyer {s['flyer_points']}), "
                 f"saturated {s['saturated_frac']:.1%}, SNR-dropped {s['snr_dropped_frac']:.1%} of lit pixels, "
                 f"flip-pass misregistration {reg['rot_deg']:.3f} deg / {reg['trans']:.3f} mm "
                 f"({reg['trans_rel']:.2%} diag); |dev| median {np.median(np.abs(sdev[~out])):.3f} mm "
                 f"(clean noise sigma ~{2e-4 * diag:.3f} mm)", fontsize=11)
    fig.tight_layout()
    fig.savefig(Path(a.out) / f"{mid}_compare.png", dpi=85)
    plt.close(fig)
    print(Path(a.out) / f"{mid}_compare.png")


if __name__ == "__main__":
    main()
