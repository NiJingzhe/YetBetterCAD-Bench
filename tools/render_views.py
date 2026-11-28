"""Four-view sheet of a STEP model (vision2step input), ray traced with Embree.

Layout (2x2, model coordinates, Z up):
  top-left  FRONT  (looking along +Y)     top-right    RIGHT (looking along -X)
  bottom-left TOP  (looking along -Z)     bottom-right ISOMETRIC (from +X -Y +Z)
FRONT / RIGHT / TOP share one scale so their proportions can be compared.
Lines are B-rep face boundaries and silhouettes (face-id / hit-miss changes per pixel);
shading is smooth inside each B-rep face (each face has its own vertices, so vertex
normals never blend across a CAD edge).

Usage:
  python tools/render_views.py model.step out.png
  python tools/render_views.py --catalog build/bench_100/catalog.csv --task vision2step build/vision_out
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont

from step_mesh import load_step, tessellate, brep_edges

# name, view direction (camera -> model), screen-up vector
VIEWS = [
    ("FRONT", (0, 1, 0), (0, 0, 1)),
    ("RIGHT", (-1, 0, 0), (0, 0, 1)),
    ("TOP", (0, 0, -1), (0, 1, 0)),
    ("ISOMETRIC", (-1, 1, -1), (0, 0, 1)),
]
BASE = np.array([0.56, 0.71, 0.86])
LINE = np.array([0.10, 0.12, 0.16])
BG = np.array([1.0, 1.0, 1.0])


def camera_basis(view_dir, up):
    f = np.asarray(view_dir, float)
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    return r, np.cross(r, f), f


def render_view(mesh, face_ids, view_dir, up, half_extent, center, px, ss=2):
    """Orthographic ray-traced shaded image (px x px, RGB float) of one view."""
    r, u, f = camera_basis(view_dir, up)
    n = px * ss
    t = (np.arange(n) + 0.5) / n * 2 - 1
    gx, gy = np.meshgrid(t * half_extent, -t * half_extent)
    back = 2 * np.linalg.norm(mesh.extents) + 1
    origins = (center - back * f + gx[..., None] * r + gy[..., None] * u).reshape(-1, 3)
    dirs = np.broadcast_to(f, origins.shape)
    locs, ray, tri = mesh.ray.intersects_location(origins, dirs, multiple_hits=False)

    fid = np.full(n * n, -1)
    fid[ray] = face_ids[tri]
    bary = trimesh.triangles.points_to_barycentric(mesh.triangles[tri], locs)
    nrm = np.einsum("ij,ijk->ik", bary, mesh.vertex_normals[mesh.faces[tri]])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    nrm = np.where((nrm @ f)[:, None] > 0, -nrm, nrm)  # face the camera
    light = -f + 0.6 * u - 0.4 * r
    light /= np.linalg.norm(light)
    shade = np.zeros(n * n)
    shade[ray] = 0.35 + 0.65 * np.clip(nrm @ light, 0, 1) + 0.15 * np.clip(nrm @ -f, 0, 1)

    img = np.tile(BG, (n * n, 1))
    img[ray] = np.clip(BASE[None] * shade[ray, None], 0, 1)
    img = img.reshape(n, n, 3)

    # edges: B-rep face changes and silhouettes (hit/miss is fid -1 vs >= 0)
    fid = fid.reshape(n, n)
    edge = np.zeros((n, n), bool)
    for a, b in ((fid[1:], fid[:-1]), (fid[:, 1:], fid[:, :-1])):
        e = a != b
        if a.shape[0] != n:
            edge[1:] |= e
            edge[:-1] |= e
        else:
            edge[:, 1:] |= e
            edge[:, :-1] |= e
    img[edge] = LINE
    return img.reshape(px, ss, px, ss, 3).mean(axis=(1, 3))


def draw_triad(draw, view_dir, up, origin, size, font):
    r, u, _ = camera_basis(view_dir, up)
    for axis, col in zip(np.eye(3), ((200, 40, 40), (40, 150, 40), (40, 70, 210))):
        x, y = axis @ r, axis @ u
        if np.hypot(x, y) < 1e-6:
            continue  # axis points straight at / away from the viewer
        end = (origin[0] + size * x, origin[1] - size * y)
        draw.line([origin, end], fill=col, width=3)
        lbl = "XYZ"[int(np.argmax(axis))]
        draw.text((end[0] + 4 * np.sign(x), end[1] - 8 - 4 * np.sign(y)), lbl, fill=col, font=font)


def load_render_mesh(step_path):
    """(mesh, per-triangle B-rep face id, B-rep edge polylines) of a STEP file."""
    shape = load_step(step_path)
    v, t, fids = tessellate(shape, return_face_ids=True)
    return trimesh.Trimesh(v, t, process=False), fids, brep_edges(shape)


def render_xray(model, view_dir, up, half_extent, center, px, ss=2):
    """Hidden-line wireframe: every B-rep edge, visible ones solid dark, occluded ones
    dashed grey, over a faint silhouette fill. Visibility from a ray-traced depth buffer."""
    mesh, _, edges = model
    r, u, f = camera_basis(view_dir, up)
    n = px * ss
    t = (np.arange(n) + 0.5) / n * 2 - 1
    gx, gy = np.meshgrid(t * half_extent, -t * half_extent)
    back = 2 * np.linalg.norm(mesh.extents) + 1
    o0 = center - back * f
    origins = (o0 + gx[..., None] * r + gy[..., None] * u).reshape(-1, 3)
    locs, ray, _ = mesh.ray.intersects_location(origins, np.broadcast_to(f, origins.shape), multiple_hits=False)
    depth = np.full(n * n, np.inf)
    depth[ray] = (locs - origins[ray]) @ f
    depth = depth.reshape(n, n)
    # nearest surface within 1 px, so edges lying on a silhouette count as visible
    pad = np.pad(depth, 1, constant_values=np.inf)
    near = np.min([pad[1 + dy:1 + dy + n, 1 + dx:1 + dx + n] for dy in (-1, 0, 1) for dx in (-1, 0, 1)], axis=0)

    img = Image.new("RGB", (n, n), "white")
    fill = np.isfinite(depth)
    arr = np.array(img)
    arr[fill] = (236, 241, 248)
    img = Image.fromarray(arr)
    draw = ImageDraw.Draw(img)
    tol = 0.01 * half_extent
    scale = n / (2 * half_extent)
    hidden_col, vis_col = (105, 115, 135), (25, 30, 40)
    segs_hidden, segs_vis = [], []
    for line in edges:
        # resample in screen space (~1 px) so visibility can change along an edge
        q = line - center
        sx, sy = q @ r * scale + n / 2, -(q @ u) * scale + n / 2
        seg = np.hypot(np.diff(sx), np.diff(sy))
        pts, xs, ys = [line[:1]], [sx[:1]], [sy[:1]]
        for i, L in enumerate(seg):
            k = max(1, int(np.ceil(L / 1.0)))
            w = (np.arange(1, k + 1) / k)[:, None]
            pts.append(line[i] + w * (line[i + 1] - line[i]))
            xs.append(sx[i] + w[:, 0] * (sx[i + 1] - sx[i]))
            ys.append(sy[i] + w[:, 0] * (sy[i + 1] - sy[i]))
        P, X, Y = np.vstack(pts), np.concatenate(xs), np.concatenate(ys)
        d = (P - o0) @ f
        ci = np.clip(X.astype(int), 0, n - 1)
        ri = np.clip(Y.astype(int), 0, n - 1)
        vis = d <= near[ri, ci] + tol
        arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))])
        for i in range(len(P) - 1):
            a, b = (X[i], Y[i]), (X[i + 1], Y[i + 1])
            if vis[i] and vis[i + 1]:
                segs_vis.append((a, b))
            elif (arc[i] // (5 * ss)) % 2 == 0:
                segs_hidden.append((a, b))
    for a, b in segs_hidden:  # hidden first, visible lines drawn on top
        draw.line([a, b], fill=hidden_col, width=ss)
    for a, b in segs_vis:
        draw.line([a, b], fill=vis_col, width=ss + 1)
    return np.asarray(img.resize((px, px), Image.LANCZOS), float) / 255


def iso_half_extent(bounds, vd, up, pad=1.15):
    """Half extent that fits the projected bounding box."""
    lo, hi = bounds
    r, u, _ = camera_basis(vd, up)
    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    return pad * max(np.ptp(corners @ r), np.ptp(corners @ u)) / 2


def render_iso(step_path, px=512, bounds=None):
    """Single isometric view (PIL image), same look as the sheet's ISOMETRIC panel.
    bounds: frame this box instead of the part's own (to compare several states)."""
    mesh, fids, _ = load_render_mesh(step_path)
    bounds = mesh.bounds if bounds is None else np.asarray(bounds)
    _, vd, up = VIEWS[3]
    vd, up = np.asarray(vd, float), np.asarray(up, float)
    img = render_view(mesh, fids, vd, up, iso_half_extent(bounds, vd, up), bounds.mean(axis=0), px)
    return Image.fromarray((img * 255).astype(np.uint8))


# opposite octants: together they see every side of the part
DUAL_VIEWS = [("VIEW 1 (from +X -Y +Z)", (-1, 1, -1)), ("VIEW 2 (from -X +Y -Z)", (1, -1, 1))]


def _screen_box(box, vd, up, half, center, px):
    """Pixel rectangle covering a 3D box's projection in an orthographic panel."""
    r, u, _ = camera_basis(vd, up)
    lo, hi = box
    c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) - center
    sx = (c @ r) / half * px / 2 + px / 2
    sy = -(c @ u) / half * px / 2 + px / 2
    return [float(sx.min()), float(sy.min()), float(sx.max()), float(sy.max())]


def render_dual(src, bounds, px=512, label=True, xray=True, detail=None):
    """Panels side by side (PIL, n*px x px), all framed on `bounds`:
    VIEW 1 and VIEW 2 (opposite isometric directions), X-RAY (hidden-line wireframe as
    VIEW 1) and, when detail=(view_index, roi_box) is given, DETAIL: the same view zoomed
    on roi_box, whose outline is also drawn on that view.
    src: STEP path or an already loaded load_render_mesh() tuple."""
    model = src if isinstance(src, tuple) else load_render_mesh(src)
    mesh, fids, _ = model
    bounds = np.asarray(bounds)
    try:
        font = ImageFont.truetype("Helvetica.ttc", max(12, px // 26))
    except OSError:
        font = ImageFont.load_default()
    up = np.array([0.0, 0.0, 1.0])
    half = max(iso_half_extent(bounds, np.asarray(vd, float), up) for _, vd in DUAL_VIEWS)
    center = bounds.mean(axis=0)
    panels = [(name, np.asarray(vd, float), "shaded", half, center) for name, vd in DUAL_VIEWS]
    if xray:
        panels.append(("X-RAY (as VIEW 1, hidden edges dashed)", np.asarray(DUAL_VIEWS[0][1], float), "xray", half, center))
    if detail is not None:
        vi, roi = detail
        roi = np.asarray(roi)
        vd = np.asarray(DUAL_VIEWS[vi][1], float)
        panels.append((f"DETAIL (zoom of the box in VIEW {vi + 1})", vd, "shaded",
                       iso_half_extent(roi, vd, up, pad=1.1), roi.mean(axis=0)))
    out = Image.new("RGB", (len(panels) * px, px), "white")
    for k, (name, vd, mode, h, c) in enumerate(panels):
        if mode == "xray":
            img = render_xray(model, vd, up, h, c, px)
        else:
            img = render_view(mesh, fids, vd, up, h, c, px)
        tile = Image.fromarray((img * 255).astype(np.uint8))
        d = ImageDraw.Draw(tile)
        if detail is not None and k == detail[0]:
            d.rectangle(_screen_box(np.asarray(detail[1]), vd, up, h, c, px), outline=(214, 120, 0), width=max(2, px // 160))
        if label:  # on a white plate so it stays readable over geometry
            x, y = 10, px - px // 18 - 8
            l, t, r, bt = d.textbbox((x, y), name, font=font)
            d.rectangle((l - 4, t - 3, r + 4, bt + 3), fill=(255, 255, 255))
            d.text((x, y), name, fill=(90, 90, 90), font=font)
        out.paste(tile, (k * px, 0))
    for k in range(1, len(panels)):
        ImageDraw.Draw(out).line([(k * px, 0), (k * px, px)], fill=(200, 200, 200), width=1)
    return out


def render_sheet(step_path, out_png, px=512, bounds=None):
    """bounds: frame this box instead of the part's own (to compare several states)."""
    mesh, fids, _ = load_render_mesh(step_path)
    lo, hi = mesh.bounds if bounds is None else np.asarray(bounds)
    center = (lo + hi) / 2
    pad = 1.15
    # common scale for the three orthographic views
    ortho_half = pad * max((hi - lo)[[0, 2]].max(), (hi - lo)[[1, 2]].max(), (hi - lo)[[0, 1]].max()) / 2
    try:
        font = ImageFont.truetype("Helvetica.ttc", 20)
        small = ImageFont.truetype("Helvetica.ttc", 15)
    except OSError:
        font = small = ImageFont.load_default()
    sheet = Image.new("RGB", (2 * px, 2 * px), "white")
    views_meta = []
    for k, (name, vd, up) in enumerate(VIEWS):
        vd, up = np.asarray(vd, float), np.asarray(up, float)
        half = iso_half_extent((lo, hi), vd, up, pad) if name == "ISOMETRIC" else ortho_half
        img = render_view(mesh, fids, vd, up, half, center, px)
        tile = Image.fromarray((img * 255).astype(np.uint8))
        d = ImageDraw.Draw(tile)
        d.text((14, 10), name, fill=(20, 20, 20), font=font)
        draw_triad(d, vd, up, (48, px - 40), 30, small)
        sheet.paste(tile, ((k % 2) * px, (k // 2) * px))
        views_meta.append({"name": name, "position": ["top-left", "top-right", "bottom-left", "bottom-right"][k],
                           "view_dir": vd.tolist(), "screen_up": up.tolist(),
                           "half_extent": float(half), "projection": "orthographic"})
    d = ImageDraw.Draw(sheet)
    d.line([(px, 0), (px, 2 * px)], fill=(180, 180, 180), width=2)
    d.line([(0, px), (2 * px, px)], fill=(180, 180, 180), width=2)
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    return {"bbox_min": lo.tolist(), "bbox_max": hi.tolist(), "views": views_meta,
            "same_scale": ["FRONT", "RIGHT", "TOP"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--catalog")
    ap.add_argument("--task", default="vision2step")
    ap.add_argument("--ids")
    ap.add_argument("--px", type=int, default=512)
    a = ap.parse_args()
    if not a.catalog:
        print(json.dumps(render_sheet(a.inputs[0], a.inputs[1], a.px), indent=1))
        return
    root, out_root = Path(a.catalog).parent, Path(a.inputs[0])
    rows = [r for r in csv.DictReader(open(a.catalog)) if r["task"] == a.task]
    if a.ids:
        rows = [r for r in rows if r["model_id"] in a.ids.split(",")]
    for r in rows:
        mid = r["model_id"]
        try:
            meta = render_sheet(root / r["step"], out_root / mid / f"{mid}_4view.png", a.px)
            meta.update(model_id=mid, step=r["step"])
            (out_root / mid / f"{mid}_4view.json").write_text(json.dumps(meta, indent=1))
            print(mid, "ok")
        except Exception as e:
            print(mid, "FAILED:", e)


if __name__ == "__main__":
    main()
