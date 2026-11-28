"""Preview: reference isometric + scanned point cloud from 3 viewpoints.

Usage: python tools/viz_scan.py build/bench_100 build/scan_out m014 m024 m005 --out build/previews
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("bench")
ap.add_argument("scan_root")
ap.add_argument("ids", nargs="+")
ap.add_argument("--out", default="previews")
a = ap.parse_args()
rows = {r["model_id"]: r for r in csv.DictReader(open(Path(a.bench) / "catalog.csv"))}
Path(a.out).mkdir(exist_ok=True)

for mid in a.ids:
    meta = json.loads((Path(a.scan_root) / mid / f"{mid}.json").read_text())
    raw = np.fromfile(Path(a.scan_root) / mid / f"{mid}.ply", dtype=np.uint8)
    hdr_end = raw.tobytes().index(b"end_header\n") + len("end_header\n")
    dt = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("nx", "<f4"),
                   ("ny", "<f4"), ("nz", "<f4"), ("view", "<i2")])
    d = np.frombuffer(raw[hdr_end:].tobytes(), dtype=dt)
    P = np.stack([d["x"], d["y"], d["z"]], 1)
    N = np.stack([d["nx"], d["ny"], d["nz"]], 1)
    s = meta["stats"]
    # display in the turntable frame: rotate so the scan's up axis maps to z
    ua = "xyz".index(s["up_axis"])
    perm = [(ua + 1) % 3, (ua + 2) % 3, ua]
    P, N = P[:, perm], N[:, perm]
    cov = np.load(Path(a.scan_root) / mid / f"{mid}_coverage.npz")
    S, covered = cov["samples"][:, perm], cov["covered"]
    lo, hi = np.array(s["bbox_min"])[perm], np.array(s["bbox_max"])[perm]
    c, r = (lo + hi) / 2, (hi - lo).max() / 2

    def frame3d(ax, el, az, title):
        ax.view_init(el, az)
        ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
        ax.set_box_aspect((1, 1, 1)); ax.axis("off")
        ax.set_title(title, fontsize=9)

    fig = plt.figure(figsize=(20, 4.4))
    ax = fig.add_subplot(1, 5, 1)
    ax.imshow(Image.open(Path(a.bench) / rows[mid]["isometric"]))
    ax.set_title(f"{mid} reference ({rows[mid]['dataset']}, {rows[mid]['faces']} faces)", fontsize=9)
    ax.axis("off")
    for k, (el, az) in enumerate([(30, 45), (30, 225), (-45, 135)]):
        ax = fig.add_subplot(1, 5, k + 2, projection="3d")
        e, z = np.radians(el), np.radians(az)
        cam = np.array([np.cos(e) * np.cos(z), np.cos(e) * np.sin(z), np.sin(e)])
        facing = N @ cam > 0
        Q = P[facing]
        shade = 0.25 + 0.75 * np.clip(N[facing] @ (cam + np.array([0, 0, 0.5])) / 1.2, 0, 1)
        ax.scatter(Q[:, 0], Q[:, 1], Q[:, 2], s=1.2, c=shade, cmap="viridis", vmin=0, vmax=1.1,
                   linewidths=0, depthshade=False)
        frame3d(ax, el, az, f"scan cloud, el={el} az={az}" + ("  (from below)" if el < 0 else ""))
    ax = fig.add_subplot(1, 5, 5, projection="3d")
    for m, col, sz in ((covered, "#bbbbbb", 0.6), (~covered, "#e0302a", 2.0)):
        ax.scatter(S[m, 0], S[m, 1], S[m, 2], s=sz, c=col, linewidths=0, depthshade=False)
    frame3d(ax, -25, 135, "true surface: red = never scanned (holes)")
    fig.suptitle(f"{s['points']} pts ({s['raw_points']} raw, {s['n_views']} sensor stops) · "
                 f"surface coverage {s['coverage_area_frac']:.1%}", fontsize=10)
    fig.tight_layout()
    fig.savefig(Path(a.out) / f"{mid}_scan.png", dpi=110)
    plt.close(fig)
    print(Path(a.out) / f"{mid}_scan.png")
