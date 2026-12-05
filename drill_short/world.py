"""Background, particles (air, exhaust, water, enamel chips, dust) and the full 3D frame."""
import math
import numpy as np
import scene
from engine import W, H, BAYER, hexrgb, render, outline

WALL = np.array([hexrgb(c) for c in ['#070b1c', '#0c1430', '#132044', '#1c2d5a']], np.uint8)
HOLE = np.array(hexrgb('#04060f'), np.uint8)
_YY, _XX = np.mgrid[0:H, 0:W].astype(float)


def background(yaw):
    shift = yaw * 60.0
    d = np.sqrt((_XX - 70 + shift * 0.3) ** 2 + ((_YY - 120) / 1.25) ** 2)
    I = np.clip(1.05 - d / 330.0, 0, 1) ** 1.3
    lvl = np.clip(np.floor(I * 3 + BAYER), 0, 3).astype(int)
    img = WALL[lvl]
    gx = (_XX + shift) % 16; gy = _YY % 16
    img[(gx >= 7) & (gx < 9) & (gy >= 7) & (gy < 9)] = HOLE
    img[(_YY % 96) == 0] = HOLE
    return img


def col(*hs):
    return np.array([hexrgb(h) for h in hs], np.uint8)


AIR_C = col('#e8ffff', '#9ff8ff', '#c4cee2')
WATER_C = col('#8fc6f0', '#e8f8ff', '#3f7fd0')
CHIP_C = col('#ffffff', '#ece6d6', '#c8bfa8')

rng0 = np.random.default_rng(11)
N_DUST = 500
DUST_P = np.stack([rng0.uniform(-70, 90, N_DUST), rng0.uniform(-30, 110, N_DUST), rng0.uniform(-40, 50, N_DUST)], 1)
DUST_V = np.stack([rng0.uniform(-0.4, 0.4, N_DUST), rng0.uniform(0.1, 0.6, N_DUST), rng0.uniform(-0.3, 0.3, N_DUST)], 1)
DUST_C = col('#3a4a80', '#5a6aa8', '#8a9ad0', '#c8d4ff')[rng0.integers(0, 4, N_DUST)]

V_AIR = 120000.0     # mm/s in the supply tube
V_WATER = 6000.0     # mm/s spray
CHIP_RATE = 4000.0   # enamel chip cycles per sim second
CHIP_BASE = np.random.default_rng(99).random(45)    # per-chip phase (shared with audio.py)
WATER_BASE = np.random.default_rng(98).random(70)   # per-droplet phase (shared with audio.py)


def poly_pts(pts, fr):
    P = np.array(pts, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); L = seg.sum()
    cum = np.concatenate([[0], np.cumsum(seg)])
    d = np.clip(fr, 0, 0.9999) * L
    i = np.clip(np.searchsorted(cum, d, side='right') - 1, 0, len(seg) - 1)
    f = (d - cum[i]) / seg[i]
    return P[i] + (P[i + 1] - P[i]) * f[:, None], L


def particles(s, a, fast, rng):
    out = []
    P = DUST_P + DUST_V * (s % 300)
    P[:, 1] = (P[:, 1] + 30) % 140 - 30; P[:, 0] = (P[:, 0] + 70) % 160 - 70
    out.append((P, DUST_C))
    r = np.random.default_rng(5)
    # supply air in the tube
    # (drawn on the tube's front face so the flow is visible; speed = real airflow x sim speed)
    n = 700
    _, L = poly_pts(scene.AIR_PATH, np.zeros(1))
    base = r.random(n)
    fr = rng.random(n) if fast else (base + s * V_AIR / L) % 1.0
    pts, _ = poly_pts(scene.AIR_PATH, fr)
    pts = pts + np.array([0, 0, 0.68]) + r.normal(0, 0.1, (n, 3)) * np.array([1, 1, 0])
    out.append((pts, col('#ffffff', '#ffffff', '#9ff8ff')[r.integers(0, 3, n)]))
    # jet + air carried round between the blades (co-rotates with the turbine)
    n = 60
    ang0 = r.uniform(0, 2 * math.pi, n); rad = r.uniform(2.4, 4.1, n); yy = r.uniform(-0.8, 0.8, n)
    th = ang0 + a
    out.append((np.stack([rad * np.cos(th), yy, -rad * np.sin(th)], 1), AIR_C[r.integers(0, 3, n)]))
    # exhaust air leaving up the neck
    n = 40
    _, L2 = poly_pts(scene.EXHAUST_PATH, np.zeros(1))
    base = r.random(n)
    fr = rng.random(n) if fast else (base + s * V_AIR * 0.4 / L2) % 1.0
    pts, _ = poly_pts(scene.EXHAUST_PATH, fr)
    pts = pts + r.normal(0, 0.5, (n, 3))
    out.append((pts, col('#7a87a4', '#c4cee2')[r.integers(0, 2, n)]))
    # water spray from nozzle to bur tip, then splash
    n = 70
    noz = np.array(scene.WATER_PATH[-1]); tgt = scene.BUR_TIP + np.array([0.3, 2.0, 0.3])
    L3 = np.linalg.norm(tgt - noz)
    base = WATER_BASE
    fr = rng.random(n) if fast else (base + s * V_WATER / L3) % 1.0
    spread = r.normal(0, 1, (n, 3)) * 0.35
    pts = noz + (tgt - noz) * fr[:, None] + spread * fr[:, None] * 2
    splash = fr > 0.85
    sd = r.normal(0, 1, (n, 3)); sd[:, 1] = np.abs(sd[:, 1]) * 0.5
    pts[splash] += sd[splash] * ((fr[splash] - 0.85) * 25)[:, None]
    out.append((pts, WATER_C[r.integers(0, 3, n)]))
    # enamel chips flung tangentially off the bur
    n = 45
    th0 = r.uniform(0, 2 * math.pi, n); base = CHIP_BASE
    age = rng.random(n) if fast else (base + s * CHIP_RATE) % 1.0
    th = th0
    tang = np.stack([-np.sin(th), np.zeros(n), -np.cos(th)], 1)   # direction of surface motion (clockwise)
    radial = np.stack([np.cos(th), np.zeros(n), -np.sin(th)], 1)
    start = scene.BUR_TIP + np.array([0, 0.4, 0]) + radial * 0.6
    vel = tang * 5.0 + radial * 1.5 + np.array([0, 2.5, 0])
    pts = start + vel * age[:, None] + np.array([0, -3.0, 0]) * (age ** 2)[:, None]
    out.append((pts, CHIP_C[r.integers(0, 3, n)]))
    return out


def draw_particles(rgb, zbuf, cam, plist):
    for P, C in plist:
        if len(P) == 0:
            continue
        sx, sy, z = cam.project(cam.to_cam(P))
        for i in np.nonzero(z > 0.5)[0]:
            k = 2 if z[i] < 40 else 1
            x = int(sx[i]); y = int(sy[i])
            if 0 <= x < W - k + 1 and 0 <= y < H - k + 1 and z[i] < zbuf[y, x] - 0.05:
                rgb[y:y + k, x:x + k] = C[i]
    return rgb


def world_frame(t, seed):
    rng = np.random.default_rng(seed)
    s = scene.sim_time(t); v = scene.speed(t)
    fast = scene.REV * v > 1.2
    cam, yaw = scene.camera_at(t)
    parts, a = scene.frame_parts(s, fast, rng)
    rgb, zbuf, idb = render(parts, cam, background(yaw))
    rgb = outline(rgb, zbuf, idb)
    rgb = draw_particles(rgb, zbuf, cam, particles(s, a, fast, rng))
    return rgb, s, v
