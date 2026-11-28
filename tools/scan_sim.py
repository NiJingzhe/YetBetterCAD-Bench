"""Simulated 3D scanning of a STEP model by ray casting.

Mimics a standard turntable workflow: the part rests on an opaque table on its
flattest side (shortest bounding-box axis is "up") and the depth sensor follows
a helical path around it (several turns, elevation rising from low to high),
always aimed at the bounding-box centre. Then the part is flipped onto its
opposite face and scanned again; both passes are merged.
Every pixel casts a ray; the first hit becomes a point only if it is also
lit by the projector (offset by a triangulation baseline), so narrow bores,
slots and deep pockets come back with holes as on a real structured-light
scanner. Points deep inside concavities (high ambient occlusion) are dropped
with rising probability to mimic inter-reflection decoding failures, so small
bores and pockets lose their walls/bottoms. Points stay in the STEP file's
coordinates.

Two presets (--preset):
  clean      the original simulator: hard incidence cutoff, range-dependent
             noise, perfect registration, no outliers (bit-identical output).
  realistic  (default) adds how real scanners fail beyond occlusion:
    * material optics per B-rep face (see assign_materials): matte, glossy
      metal (specular lobe saturates the camera -> lost), dark/absorbing (low
      return -> noisy / lost), translucent (subsurface scattering -> depth
      biased into the part, low pattern contrast -> often lost);
    * return intensity I = (albedo cos_p + ks cos_s^n) (R / r_proj)^2, SNR from a
      shot-noise + ambient model times cos_cam^view_exp (pattern foreshortening);
      noise sigma ~ 1/SNR, points dropped below snr_min (replaces the hard
      incidence cutoff: grazing -> dim -> noisy -> lost);
    * registration error: small random rigid error per view and a larger one for
      the flipped pass (layered double surfaces);
    * outliers: multipath ghost patches behind glossy / concave regions and
      sparse flying pixels at depth edges.
  Per-point labels (material, outlier kind, B-rep face) go to <id>_labels.npz;
  the PLY gets an extra trailing `intensity` property (relative SNR, 0..1).
  Coverage is measured on the delivered (misregistered) cloud against the true
  surface; coverage_area_frac_aligned is the same before misregistration.

Usage:
  python tools/scan_sim.py build/bench_100/models/scan2step/m000_abc.step out_dir [--seed 0]
  python tools/scan_sim.py --catalog build/bench_100/catalog.csv --task scan2step build/scan_out
"""
import argparse
import csv
import json
import time
from dataclasses import dataclass, asdict, field, replace
from pathlib import Path

import numpy as np
import trimesh

MATERIAL_NAMES = ("matte", "glossy", "dark", "translucent")
# albedo: diffuse reflectance; ks/shininess: Phong specular lobe (relative to the
# projector irradiance); contrast: fraction of the stripe pattern contrast that
# survives (subsurface scattering blurs it); subsurface: depth bias into the part
MATERIALS = {
    "matte":       dict(albedo=0.70, ks=0.0, shininess=1.0, contrast=1.0, subsurface=False),
    "glossy":      dict(albedo=0.35, ks=6.0, shininess=25.0, contrast=1.0, subsurface=False),
    "dark":        dict(albedo=0.07, ks=0.3, shininess=20.0, contrast=1.0, subsurface=False),
    "translucent": dict(albedo=0.60, ks=0.5, shininess=60.0, contrast=0.35, subsurface=True),
}


@dataclass
class ScannerConfig:
    preset: str = "realistic"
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
    max_incidence_deg: float = 90.0         # hard cutoff, camera and projector (clean: 78; optics uses SNR)
    noise_rel: float = 2e-4                 # sigma along ray, fraction of bbox diag ...
    noise_range_gain: float = 1.0           # ... scaled by (range / mean range)^2 * gain
    dropout: float = 0.02                   # random per-pixel dropout
    jitter_deg: float = 3.0                 # random pose jitter per stop
    max_points: int = 40000                 # final cloud size (voxel/random downsample)
    # material optics + SNR model
    optics: bool = True
    part_material_p: tuple = (0.45, 0.30, 0.15, 0.10)   # base material per solid (MATERIAL_NAMES order)
    face_override_p: float = 0.25           # chance a face gets a different finish than its solid ...
    face_material_p: tuple = (0.30, 0.55, 0.15, 0.0)    # ... drawn from this
    albedo_jitter: float = 0.2              # per-face log-normal albedo variation
    materials: dict = field(default_factory=lambda: {k: dict(v) for k, v in MATERIALS.items()})
    saturation: float = 2.0                 # relative intensity that saturates the camera (matte frontal ~0.7-1.2)
    snr_ref: float = 40.0                   # SNR of matte (albedo 0.7), frontal, at sensor distance
    snr_min: float = 5.0                    # decoding fails below this ...
    snr_jitter: float = 0.25                # ... with log-normal per-pixel scatter
    ambient: float = 0.3                    # ambient light, relative to the matte frontal signal
    view_exp: float = 0.5                   # SNR *= cos(camera incidence)^view_exp (pattern foreshortening)
    bloom_px: int = 2                       # saturated pixels also kill neighbours within this many px
    ao_material_gain: tuple = (1.0, 1.5, 0.7, 1.2)      # inter-reflection strength per material
    max_noise_gain: float = 8.0             # cap of sigma * snr / snr_ref
    translucent_bias_rel: float = 1.5e-3    # mean subsurface depth bias (exponential), x bbox diag
    translucent_noise_gain: float = 2.0
    # registration error (rigid, about the bbox centre)
    reg_view_rot_deg: float = 0.015         # per view, sigma (mostly turntable axis)
    reg_view_trans_rel: float = 1e-4        # per view, sigma per axis, x bbox diag
    reg_pass_rot_deg: tuple = (0.05, 0.2)   # flipped pass, uniform magnitude, random axis
    reg_pass_trans_rel: tuple = (5e-4, 2e-3)  # flipped pass, uniform magnitude, random direction
    # outliers
    ghost_rate: float = 0.012               # multipath: chance per (view, voxel) cell, x glossy/concavity weight
    ghost_offset_rel: tuple = (0.004, 0.03)  # ghost patch offset along the ray (behind), x bbox diag
    flyer_rate: float = 0.012               # fraction of depth-edge pixels that survive as flying pixels
    flyer_max_rel: float = 0.05             # max |depth jump| a flyer interpolates over, x bbox diag
    ply_intensity: bool = True              # append `intensity` to the PLY vertex


PRESETS = {
    "realistic": ScannerConfig(),
    "clean": ScannerConfig(preset="clean", max_incidence_deg=78.0, optics=False,
                           bloom_px=0, ao_material_gain=(1.0, 1.0, 1.0, 1.0),
                           reg_view_rot_deg=0.0, reg_view_trans_rel=0.0,
                           reg_pass_rot_deg=(0.0, 0.0), reg_pass_trans_rel=(0.0, 0.0),
                           ghost_rate=0.0, flyer_rate=0.0, ply_intensity=False),
}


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


def rotation(axis, deg):
    """Rodrigues rotation matrix."""
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    t = np.radians(deg)
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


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
    scanners discard them. Misses count as infinitely far. Also returns the depth
    step to the most different finite neighbour (0 if none)."""
    D = np.full(cfg.height * cfg.width, np.inf)
    D[ray_idx] = np.linalg.norm(locs - eye, axis=1)
    D = D.reshape(cfg.height, cfg.width)
    k = cfg.edge_px
    P = np.pad(D, k, constant_values=np.inf)
    edge = np.zeros_like(D, bool)
    jump = np.zeros_like(D)
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            if dy or dx:
                nb = P[k + dy:k + dy + cfg.height, k + dx:k + dx + cfg.width]
                with np.errstate(invalid="ignore"):
                    edge |= ~(np.abs(nb - D) <= cfg.edge_rel * D)
                    step = np.where(np.isfinite(nb) & np.isfinite(D), nb - D, 0.0)
                jump = np.where(np.abs(step) > np.abs(jump), step, jump)
    return edge.reshape(-1)[ray_idx], jump.reshape(-1)[ray_idx]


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


def assign_materials(face_solid, cfg, rng):
    """Material index per B-rep face. Each solid draws a base material (an assembly
    mixes parts); each face keeps it or, with face_override_p, gets another finish
    (e.g. machined, polished or blackened faces on a cast/painted part). Returns
    (material[n_faces], albedo[n_faces])."""
    n_solid = int(face_solid.max()) + 1
    base = rng.choice(len(MATERIAL_NAMES), n_solid, p=cfg.part_material_p)
    mat = base[face_solid]
    over = rng.random(len(mat)) < cfg.face_override_p
    mat[over] = rng.choice(len(MATERIAL_NAMES), int(over.sum()), p=cfg.face_material_p)
    alb = np.array([cfg.materials[m]["albedo"] for m in MATERIAL_NAMES])[mat]
    alb = alb * np.exp(rng.normal(0, cfg.albedo_jitter, len(mat)))
    return mat, np.clip(alb, 0.01, 0.95)


def optics(cfg, mtab, mat, alb, n, dirs, locs, eye, proj, radius, rng):
    """Return-intensity / SNR model for one view. Returns (keep, saturated, snr)."""
    v = -dirs
    nn = np.where((np.einsum("ij,ij->i", n, v) < 0)[:, None], -n, n)   # normal facing the camera
    lv = proj - locs
    rp = np.linalg.norm(lv, axis=1)
    lv /= rp[:, None]
    cos_c = np.clip(np.einsum("ij,ij->i", nn, v), 0, 1)
    cos_p = np.clip(np.einsum("ij,ij->i", nn, lv), 0, 1)
    refl = 2 * cos_p[:, None] * nn - lv                                  # mirror of the projector ray
    cos_s = np.clip(np.einsum("ij,ij->i", refl, v), 0, 1)
    E = (radius / rp) ** 2
    I = (alb * cos_p + mtab["ks"][mat] * cos_s ** mtab["shininess"][mat]) * E
    saturated = I > cfg.saturation
    s = I * mtab["contrast"][mat] / cfg.materials["matte"]["albedo"]
    a = cfg.ambient
    snr = cfg.snr_ref * s / np.sqrt(s + a) * np.sqrt(1 + a) * cos_c ** cfg.view_exp
    keep = ~saturated & (snr * np.exp(rng.normal(0, cfg.snr_jitter, len(snr))) > cfg.snr_min)
    return keep, saturated, snr


def scan(mesh, cfg, seed=0, face_ids=None, face_solid=None):
    rng = np.random.default_rng(seed)
    xr = np.random.default_rng([seed, 7])   # stream for realistic effects (clean stays bit-identical)
    lo, hi = mesh.bounds
    center = (lo + hi) / 2
    diag = float(np.linalg.norm(hi - lo))
    radius = cfg.standoff * (diag / 2) / np.tan(np.radians(cfg.fov_deg) / 2 * cfg.height / cfg.width)
    up_axis = int(np.argmin(hi - lo))
    n_part = len(mesh.faces)
    if face_ids is None:
        face_ids = np.zeros(n_part, int)
    if face_solid is None:
        face_solid = np.zeros(int(face_ids.max()) + 1, int)
    if cfg.optics:
        fmat, falb = assign_materials(face_solid, cfg, np.random.default_rng([seed, 11]))
    else:
        fmat, falb = np.zeros(len(face_solid), int), np.full(len(face_solid), cfg.materials["matte"]["albedo"])
    tmat, talb = fmat[face_ids], falb[face_ids]
    mtab = {k: np.array([cfg.materials[m][k] for m in MATERIAL_NAMES], float)
            for k in ("ks", "shininess", "contrast", "subsurface")}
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

    keys = ("pts", "nrm", "vid", "dirs", "tri", "bias", "flag", "inten")
    C = {k: [] for k in keys}
    hit_tris = np.zeros(n_part, bool)
    n_sat = n_snr = n_lit = 0
    for i, (p, target) in enumerate(zip(poses, targets)):
        eye = np.asarray(p["eye"])
        tri_normals = target.face_normals
        locs, dirs, tri, ray_idx = cast_view(target, eye, center, np.asarray(p["up"]), cfg)
        n = tri_normals[tri]
        cosang = np.abs(np.einsum("ij,ij->i", n, dirs))
        keep = (tri < n_part) & (cosang > cos_max) & (rng.random(len(locs)) > cfg.dropout)
        edge, jump = depth_edge_mask(locs, eye, ray_idx, cfg)
        keep &= ~edge
        # flying pixels: a few edge pixels survive with a depth mixed between fg and bg
        fly = (tri < n_part) & edge & (np.abs(jump) < cfg.flyer_max_rel * diag)
        fly &= xr.random(len(locs)) < cfg.flyer_rate if cfg.flyer_rate else False
        f_off = jump[fly] * xr.random(int(fly.sum()))
        f_locs, f_dirs, f_n, f_tri = locs[fly], dirs[fly], n[fly], tri[fly]
        locs, dirs, n, tri, pix = locs[keep], dirs[keep], n[keep], tri[keep], ray_idx[keep]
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
        locs, dirs, n, tri, pix = locs[lit], dirs[lit], n[lit], tri[lit], pix[lit]
        rng_dist = np.linalg.norm(locs - eye, axis=1)
        sigma = cfg.noise_rel * diag * cfg.noise_range_gain * (rng_dist / radius) ** 2
        bias = np.zeros(len(locs))
        inten = np.ones(len(locs))
        if cfg.optics:
            n_lit += len(locs)
            ok, sat, snr = optics(cfg, mtab, tmat[tri], talb[tri], n, dirs, locs, eye, proj, radius, xr)
            n_sat += int(sat.sum())
            if cfg.bloom_px and sat.any():   # saturated spots bloom over their neighbours
                from scipy.ndimage import binary_dilation
                img = np.zeros(cfg.height * cfg.width, bool)
                img[pix[sat]] = True
                img = binary_dilation(img.reshape(cfg.height, cfg.width), iterations=cfg.bloom_px).reshape(-1)
                ok &= ~img[pix]
            n_snr += int((~ok & ~sat).sum())
            locs, dirs, n, tri, sigma, snr = locs[ok], dirs[ok], n[ok], tri[ok], sigma[ok], snr[ok]
            sss = mtab["subsurface"][tmat[tri]] > 0
            sigma = sigma * np.clip(cfg.snr_ref / snr, 1, cfg.max_noise_gain) * np.where(
                sss, cfg.translucent_noise_gain, 1.0)
            bias = np.where(sss, xr.exponential(cfg.translucent_bias_rel * diag, len(locs)), 0.0)
            inten = np.clip(snr / cfg.snr_ref, 0, 1)
        locs = locs + dirs * rng.normal(0, 1, len(locs))[:, None] * sigma[:, None]
        if len(f_locs):
            locs, dirs, n, tri = (np.vstack([locs, f_locs]), np.vstack([dirs, f_dirs]),
                                  np.vstack([n, f_n]), np.concatenate([tri, f_tri]))
        flag = np.r_[np.zeros(len(bias), np.uint8), np.full(len(f_locs), 2, np.uint8)]
        bias = np.r_[bias, f_off]
        inten = np.r_[inten, np.full(len(f_locs), 0.05)]
        # orient normals toward the sensor (scanner software convention)
        flip = np.einsum("ij,ij->i", n, dirs) > 0
        n = np.where(flip[:, None], -n, n)
        hit_tris[tri] = True
        for k, a in zip(keys, (locs, n, np.full(len(locs), i, np.int16), dirs, tri, bias, flag, inten)):
            C[k].append(a)
        p["n_points"] = int(len(locs))

    C = {k: np.concatenate(v) for k, v in C.items()}
    pts, nrm = C["pts"], C["nrm"]
    # inter-reflection dropout, spatially coherent so the same patch fails in every
    # view (a real hole, not thinning): average occlusion per voxel, compare with a
    # per-voxel random threshold in [ao_start, ao_full]
    ao = ambient_occlusion(mesh, pts, nrm, cfg, diag, rng)
    _, inv = np.unique(np.floor((pts - lo) / (diag / 200)).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    ao_eff = ao * np.asarray(cfg.ao_material_gain)[tmat[C["tri"]]]   # glossy inter-reflects more
    ao_vox = np.bincount(inv, ao_eff) / np.bincount(inv)
    thresh = cfg.ao_start + (cfg.ao_full - cfg.ao_start) * rng.random(inv.max() + 1)
    ok = ao_vox[inv] < thresh[inv]
    C = {k: v[ok] for k, v in C.items()}
    ao = ao[ok]
    # multipath ghosts: light bouncing off a glossy / concave neighbour is decoded as a
    # longer path, so whole patches (per view and voxel) reappear behind the surface
    if cfg.ghost_rate > 0:
        w = np.where(tmat[C["tri"]] == 1, 1.0, 0.15) * (0.25 + ao) / 1.25
        cell = np.c_[C["vid"], np.floor((C["pts"] - lo) / (diag / 100)).astype(np.int64)]
        _, cinv = np.unique(cell, axis=0, return_inverse=True)
        cinv = cinv.reshape(-1)
        w_cell = np.bincount(cinv, w) / np.bincount(cinv)
        g_cell = xr.random(len(w_cell)) < cfg.ghost_rate * w_cell
        off = xr.uniform(*cfg.ghost_offset_rel, len(w_cell)) * diag
        g = g_cell[cinv] & (C["flag"] == 0)
        C["bias"][g] += off[cinv[g]]
        C["flag"][g] = 1
        C["inten"][g] *= 0.3
    pts = C["pts"] + C["dirs"] * C["bias"][:, None]
    nrm, vid = C["nrm"], C["vid"]
    raw_count = len(pts)
    # registration error: rigid transform per view about the centre (pass 1 also
    # carries one common, larger error); coverage below uses both versions
    pts_true = pts
    reg = np.array([cfg.reg_view_rot_deg, cfg.reg_view_trans_rel, *cfg.reg_pass_rot_deg,
                    *cfg.reg_pass_trans_rel]).any()
    pass_err = []
    if reg:
        pts, nrm = pts.copy(), nrm.copy()
        for pid, (up, _) in enumerate(passes):
            if pid == 0:
                Rp, tp, ang, tm = np.eye(3), np.zeros(3), 0.0, 0.0
            else:
                ang = xr.uniform(*cfg.reg_pass_rot_deg)
                tm = xr.uniform(*cfg.reg_pass_trans_rel) * diag
                d = xr.normal(size=3)
                Rp, tp = rotation(xr.normal(size=3), ang), tm * d / np.linalg.norm(d)
            pass_err.append({"pass": pid, "rot_deg": float(ang), "trans": float(tm),
                             "trans_rel": float(tm / diag), "trans_vec": tp.tolist()})
            for i, p in enumerate(poses):
                if p["pass"] != pid:
                    continue
                axis = np.asarray(up) + 0.3 * xr.normal(size=3)
                Rv = rotation(axis, xr.normal(0, cfg.reg_view_rot_deg)) @ Rp
                tv = tp + xr.normal(0, cfg.reg_view_trans_rel * diag, 3)
                m = vid == i
                pts[m] = (pts[m] - center) @ Rv.T + center + tv
                nrm[m] = nrm[m] @ Rv.T
                ang_of = lambda R: float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))
                p["reg_rot_deg"], p["reg_trans"] = ang_of(Rv), tv.tolist()        # total, incl. pass error
                p["reg_view_rot_deg"] = ang_of(Rv @ Rp.T)
                p["reg_view_trans"] = float(np.linalg.norm(tv - tp))
    # coverage on the raw cloud: a surface sample counts as scanned only if a scan
    # point lies within tol AND has a matching normal (so rim points on a face
    # next to a bore do not "cover" the bore wall)
    from scipy.spatial import cKDTree
    tol = diag / 400
    samples, s_face = trimesh.sample.sample_surface(mesh, 50000, seed=seed)
    s_n = mesh.face_normals[s_face]

    def coverage_of(P, N):
        dd, ii = cKDTree(P).query(samples, k=16, distance_upper_bound=tol)
        valid = np.isfinite(dd)
        ii = np.where(valid, ii, 0)
        agree = np.abs(np.einsum("skj,sj->sk", N[ii], s_n)) > 0.8
        return (valid & agree).any(axis=1)
    covered = coverage_of(pts, nrm)
    covered_aligned = coverage_of(pts_true, C["nrm"]) if reg else covered

    # voxel downsample (one random point per voxel), then random cap
    sel = np.arange(len(pts))
    if len(pts) > cfg.max_points:
        voxel = diag / 400
        keys_ = np.floor((pts - lo) / voxel).astype(np.int64)
        perm = rng.permutation(len(pts))
        _, first = np.unique(keys_[perm], axis=0, return_index=True)
        sel = perm[first]
        if len(sel) > cfg.max_points:
            sel = rng.choice(sel, cfg.max_points, replace=False)
    pts, nrm, vid = pts[sel], nrm[sel], vid[sel]
    flag, tri = C["flag"][sel], C["tri"][sel]
    labels = {"material": tmat[tri].astype(np.uint8), "outlier": flag,
              "face": face_ids[tri].astype(np.int32), "intensity": C["inten"][sel].astype(np.float32)}

    stats = {
        "bbox_min": lo.tolist(), "bbox_max": hi.tolist(), "bbox_diag": diag,
        "up_axis": "xyz"[up_axis],
        "sensor_radius": float(radius), "n_views": len(poses), "n_passes": len(passes),
        "raw_points": int(raw_count), "points": int(len(pts)),
        "coverage_area_frac": float(covered.mean()), "coverage_tol": tol,
        "hit_triangle_area_frac": float(mesh.area_faces[hit_tris].sum() / mesh.area),
        "preset": cfg.preset,
    }
    if cfg.optics or reg or cfg.ghost_rate or cfg.flyer_rate:
        s_mat = tmat[s_face]
        stats.update({
            "coverage_area_frac_aligned": float(covered_aligned.mean()),
            "coverage_note": "coverage_area_frac uses the delivered (misregistered) cloud against the true "
                             "surface; coverage_area_frac_aligned is before registration error",
            "outlier_ratio": float((flag > 0).mean()),
            "ghost_points": int((flag == 1).sum()), "flyer_points": int((flag == 2).sum()),
            "raw_outlier_ratio": float((C["flag"] > 0).mean()),
            "saturated_frac": n_sat / max(n_lit, 1), "snr_dropped_frac": n_snr / max(n_lit, 1),
            "registration": {"passes": pass_err,
                             "view_rot_deg_rms": float(np.sqrt(np.mean([p.get("reg_view_rot_deg", 0) ** 2
                                                                         for p in poses]))),
                             "view_trans_rms": float(np.sqrt(np.mean([p.get("reg_view_trans", 0) ** 2
                                                                      for p in poses])))},
            "materials": {m: {"faces": int((fmat == k).sum()),
                              "area_frac": float((s_mat == k).mean()),
                              "coverage": float(covered[s_mat == k].mean()) if (s_mat == k).any() else None,
                              "points": int((labels["material"] == k).sum())}
                          for k, m in enumerate(MATERIAL_NAMES)},
        })
    coverage = {"samples": samples.astype(np.float32), "covered": covered}
    return pts, nrm, vid, poses, stats, coverage, labels


def write_ply(path, pts, nrm, vid, intensity=None):
    fields = [("x", "<f4"), ("y", "<f4"), ("z", "<f4"),
              ("nx", "<f4"), ("ny", "<f4"), ("nz", "<f4"), ("view", "<i2")]
    if intensity is not None:
        fields.append(("intensity", "<f4"))
    data = np.zeros(len(pts), dtype=fields)
    for k, a in zip("xyz", pts.T):
        data[k] = a
    for k, a in zip(("nx", "ny", "nz"), nrm.T):
        data[k] = a
    data["view"] = vid
    header = ("ply\nformat binary_little_endian 1.0\n"
              f"element vertex {len(pts)}\n"
              "property float x\nproperty float y\nproperty float z\n"
              "property float nx\nproperty float ny\nproperty float nz\n"
              "property short view\n")
    if intensity is not None:
        data["intensity"] = intensity
        header += "property float intensity\n"
    with open(path, "wb") as fh:
        fh.write((header + "end_header\n").encode())
        fh.write(data.tobytes())


def read_ply(path):
    """Structured array of a binary PLY written by write_ply (any property list)."""
    raw = Path(path).read_bytes()
    end = raw.index(b"end_header\n") + len(b"end_header\n")
    types = {"float": "<f4", "short": "<i2", "uchar": "u1", "int": "<i4"}
    dt = [(ln.split()[2], types[ln.split()[1]]) for ln in raw[:end].decode().splitlines()
          if ln.startswith("property")]
    return np.frombuffer(raw[end:], dtype=dt)


def face_solids(shape, n_faces):
    """Solid index of every B-rep face (explorer order, as in tessellate)."""
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE
    out, e, s = [], TopExp_Explorer(shape, TopAbs_SOLID), 0
    while e.More():
        x = TopExp_Explorer(e.Current(), TopAbs_FACE)
        while x.More():
            out.append(s)
            x.Next()
        s += 1
        e.Next()
    return np.array(out) if len(out) == n_faces else np.zeros(n_faces, int)


def run_one(step_path, out_dir, cfg, seed=0, model_id=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    from step_mesh import load_step, tessellate   # lazy: OCP's TBB breaks open3d Poisson in viz_scan_compare
    model_id = model_id or Path(step_path).stem
    t0 = time.time()
    shape = load_step(step_path)
    v, f, fid = tessellate(shape, return_face_ids=True)
    mesh = trimesh.Trimesh(v, f, process=True)
    if len(mesh.faces) != len(fid):  # processing dropped faces: lose the face mapping
        fid = np.zeros(len(mesh.faces), int)
    pts, nrm, vid, poses, stats, coverage, labels = scan(mesh, cfg, seed, fid,
                                                         face_solids(shape, int(fid.max()) + 1))
    stats["seconds"] = round(time.time() - t0, 2)
    np.savez_compressed(out_dir / f"{model_id}_coverage.npz", **coverage)
    write_ply(out_dir / f"{model_id}.ply", pts, nrm, vid, labels["intensity"] if cfg.ply_intensity else None)
    np.savetxt(out_dir / f"{model_id}.xyz", pts, fmt="%.4f")
    if cfg.preset != "clean":
        np.savez_compressed(out_dir / f"{model_id}_labels.npz", **labels)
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
    ap.add_argument("--preset", choices=sorted(PRESETS), default="realistic")
    args = ap.parse_args()
    cfg = replace(PRESETS[args.preset])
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
                extra = (f" outliers={s['outlier_ratio']:.4f} reg={s['registration']['passes'][-1]['trans_rel']:.5f}"
                         if "outlier_ratio" in s else "")
                print(f"{r['model_id']} {r['dataset']:10s} faces={r['faces']:>5} "
                      f"pts={s['points']:>6} coverage={s['coverage_area_frac']:.3f}{extra} {s['seconds']}s")
            except Exception as e:  # keep the batch going, report failures
                print(f"{r['model_id']} FAILED: {e}")
    else:
        m = run_one(args.inputs[0], args.inputs[1], cfg, args.seed)
        print(json.dumps(m["stats"], indent=1))


if __name__ == "__main__":
    main()
