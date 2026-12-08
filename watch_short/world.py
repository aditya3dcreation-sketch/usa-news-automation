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


C_DUST = col('#3a4a80', '#5a6aa8', '#8a9ad0', '#c8d4ff')
C_SPARK = col('#ffffff', '#fff0a0', '#ffd23f')
rng0 = np.random.default_rng(41)
N_DUST = 420
DUST_P = np.stack([rng0.uniform(-70, 70, N_DUST), rng0.uniform(-60, 80, N_DUST), rng0.uniform(-30, 30, N_DUST)], 1)
DUST_V = np.stack([rng0.uniform(-0.3, 0.3, N_DUST), rng0.uniform(0.1, 0.5, N_DUST), rng0.uniform(-0.3, 0.3, N_DUST)], 1)
DUST_CC = C_DUST[rng0.integers(0, 4, N_DUST)]


def particles(s, v, rng):
    out = []
    P = DUST_P + DUST_V * (s % 300 if v < 2 else 0)
    P[:, 1] = (P[:, 1] + 60) % 140 - 60; P[:, 0] = (P[:, 0] + 70) % 140 - 70
    out.append((P, DUST_CC, 1))
    # spark burst at the pallets for a moment after every tick (only readable at slow speed)
    if v < 2.0:
        fr = (scene.BPS * s) % 1.0
        if fr < 0.25:
            n = 14
            side = 1 if int(round(scene.BPS * s)) % 2 == 0 else -1
            c = np.array([scene.PPOS[0] + side * scene.PAL[0], scene.PPOS[1] + scene.PAL[1], 3.9])
            r = np.random.default_rng(int(scene.BPS * s) * 13 + 5)
            vel = r.normal(0, 1, (n, 3)) * np.array([1.0, 1.0, 0.6]) * 6.0
            P = c + vel * fr * 0.9
            out.append((P, C_SPARK[r.integers(0, 3, n)], 2))
    return out


def draw_particles(rgb, zbuf, cam, plist):
    for P, C, size in plist:
        if len(P) == 0:
            continue
        sx, sy, z = cam.project(cam.to_cam(P))
        for i in np.nonzero(z > 0.5)[0]:
            k = size if z[i] < 60 else max(1, size - 1)
            x = int(sx[i]) - (k // 2); y = int(sy[i]) - (k // 2)
            if 0 <= x < W - k + 1 and 0 <= y < H - k + 1 and z[i] < zbuf[y, x] - 0.05:
                rgb[y:y + k, x:x + k] = C[i]
    return rgb


def world_frame(t, seed):
    rng = np.random.default_rng(seed)
    s = scene.sim_time(t); v = scene.speed(t)
    cam, yaw = scene.camera_at(t)
    parts, phi, psi = scene.frame_parts(s)
    rgb, zbuf, idb = render(parts, cam, background(yaw))
    rgb = outline(rgb, zbuf, idb)
    rgb = draw_particles(rgb, zbuf, cam, particles(s, v, rng))
    return rgb, s, v
