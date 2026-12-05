"""Background, gas particles (intake air, compression, fireball, exhaust) and the full 3D frame."""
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
    img = WALL[np.clip(np.floor(I * 3 + BAYER), 0, 3).astype(int)]
    gx = (_XX + shift) % 16; gy = _YY % 16
    img[(gx >= 7) & (gx < 9) & (gy >= 7) & (gy < 9)] = HOLE
    img[(_YY % 96) == 0] = HOLE
    return img


def col(*hs):
    return np.array([hexrgb(h) for h in hs], np.uint8)


C_AIR = col('#e8ffff', '#9ff8ff', '#c4cee2')
C_MIX = col('#ffffff', '#fff0a0', '#ffd23f')
C_FIRE = col('#ffffff', '#ffd060', '#ff8a3a', '#e0402a')
C_EXH = col('#8a93a8', '#46506a', '#c4cee2', '#ff8a3a')
C_DUST = col('#3a4a80', '#5a6aa8', '#8a9ad0', '#c8d4ff')

NP = 60            # particles per chamber
rng0 = np.random.default_rng(21)
CH_R = rng0.uniform(0.2, 1.0, (6, NP)) ** 0.5 * 3.4
CH_A = rng0.uniform(0, 2 * math.pi, (6, NP))
CH_F = rng0.uniform(0.05, 0.95, (6, NP))
CH_C = rng0.random((6, NP))
N_DUST = 450
DUST_P = np.stack([rng0.uniform(-80, 80, N_DUST), rng0.uniform(-20, 90, N_DUST), rng0.uniform(-50, 50, N_DUST)], 1)
DUST_V = np.stack([rng0.uniform(-0.4, 0.4, N_DUST), rng0.uniform(0.1, 0.6, N_DUST), rng0.uniform(-0.3, 0.3, N_DUST)], 1)
DUST_CC = C_DUST[rng0.integers(0, 4, N_DUST)]


def poly_pts(pts, fr):
    P = np.array(pts, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); L = seg.sum()
    cum = np.concatenate([[0], np.cumsum(seg)])
    d = np.clip(fr, 0, 0.9999) * L
    i = np.clip(np.searchsorted(cum, d, side='right') - 1, 0, len(seg) - 1)
    f = (d - cum[i]) / seg[i]
    return P[i] + (P[i + 1] - P[i]) * f[:, None]


def pick(pal, u):
    return pal[np.minimum((u * len(pal)).astype(int), len(pal) - 1)]


def particles(s, info, rng):
    out = []
    P = DUST_P + DUST_V * (s % 300)
    P[:, 1] = (P[:, 1] + 20) % 110 - 20; P[:, 0] = (P[:, 0] + 80) % 160 - 80
    out.append((P, DUST_CC, 1))
    for idx, (sg, k, piston_s, w) in enumerate(info):
        zk = scene.ZK[k]; d, m = scene.bank_vecs(sg)
        lower = piston_s + 2.4
        # ---- chamber contents by stroke
        if w < 180:
            frac, pal = w / 180.0, C_AIR
        elif w < 360:
            frac, pal = 1.0, (C_AIR if w < 270 else C_MIX)
        elif w < 540:
            frac, pal = (1.0 if w < 490 else max(0.0, 1.0 - (w - 490) / 50.0)), C_FIRE
        else:
            frac, pal = max(0.0, 1.0 - (w - 540) / 120.0), C_EXH
        n = int(frac * NP)
        if n > 0:
            rr, aa, ff = CH_R[idx, :n], CH_A[idx, :n], CH_F[idx, :n]
            u = lower + 0.25 + ff * max(scene.SEAT_U - lower - 0.7, 0.05)
            l = rr * np.cos(aa); ww = rr * np.sin(aa) * 0.95
            Pw = l[:, None] * m + u[:, None] * d + np.stack([np.zeros(n), np.zeros(n), np.full(n, zk) + ww], 1)
            size = 4 if (360 <= w < 420) else (3 if (420 <= w < 470 or w < 360 and w >= 330) else 2)
            out.append((Pw, pick(pal, CH_C[idx, :n]), size))
        # ---- spark flash
        if 350 <= w <= 372:
            r = np.random.default_rng(idx * 7 + int(w))
            Pw = scene.bank_pt(sg, 0, scene.SEAT_U - 0.9, zk + 0.6) + r.normal(0, 0.45, (10, 3))
            out.append((Pw, col('#ffffff', '#fff0a0')[r.integers(0, 2, 10)], 3))
        # ---- intake air streaming from the airbox to the valve
        if w < 300:
            path = scene.intake_path(sg, k)
            age = w - 7.0 * np.arange(16); ok = (age > 0) & (age < 150)
            if ok.any():
                Pw = poly_pts(path, age[ok] / 150.0)
                out.append((Pw, pick(C_AIR, np.random.default_rng(idx).random(ok.sum())), 2))
        # ---- exhaust gas leaving along the pipe
        wp = (w - 530.0) % 720.0
        age = wp - 8.0 * np.arange(20); ok = (age > 0) & (age < 300)
        if ok.any():
            path = scene.exhaust_path(sg, k)
            Pw = poly_pts(path, age[ok] / 300.0) + np.random.default_rng(idx + 50).normal(0, 0.25, (ok.sum(), 3)) * np.array([1, 1, 0.5])
            out.append((Pw, pick(C_EXH, np.random.default_rng(idx + 9).random(ok.sum())), 2))
    return out


def draw_particles(rgb, zbuf, cam, plist):
    for P, C, size in plist:
        if len(P) == 0:
            continue
        sx, sy, z = cam.project(cam.to_cam(P))
        for i in np.nonzero(z > 0.5)[0]:
            k = size if z[i] < 45 else max(1, size - 1)
            x = int(sx[i]) - (k // 2); y = int(sy[i]) - (k // 2)
            if 0 <= x < W - k + 1 and 0 <= y < H - k + 1 and z[i] < zbuf[y, x] - 0.05:
                rgb[y:y + k, x:x + k] = C[i]
    return rgb


def world_frame(t, seed):
    rng = np.random.default_rng(seed)
    s = scene.sim_time(t); v = scene.speed(t)
    fast = scene.REV * v > 2.0
    theta = rng.uniform(0, 720) if fast else scene.crank_deg(s)
    cam, yaw = scene.camera_at(t)
    parts, info = scene.frame_parts(theta, fast)
    rgb, zbuf, idb = render(parts, cam, background(yaw))
    rgb = outline(rgb, zbuf, idb)
    rgb = draw_particles(rgb, zbuf, cam, particles(s, info, rng))
    return rgb, s, v, theta
