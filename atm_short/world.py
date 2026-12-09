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
rng0 = np.random.default_rng(51)
N_DUST = 380
DUST_P = np.stack([rng0.uniform(-200, 260, N_DUST), rng0.uniform(-160, 260, N_DUST), rng0.uniform(-60, 40, N_DUST)], 1)
DUST_V = np.stack([rng0.uniform(-0.6, 0.6, N_DUST), rng0.uniform(0.2, 1.0, N_DUST), rng0.uniform(-0.3, 0.3, N_DUST)], 1)
DUST_CC = C_DUST[rng0.integers(0, 4, N_DUST)]


def draw_particles(rgb, zbuf, cam, P, C, size=1):
    sx, sy, z = cam.project(cam.to_cam(P))
    for i in np.nonzero(z > 0.5)[0]:
        x = int(sx[i]); y = int(sy[i])
        if 0 <= x < W and 0 <= y < H and z[i] < zbuf[y, x] - 0.05:
            rgb[y, x] = C[i]
    return rgb


def world_frame(t, seed):
    s = scene.sim_time(t); v = scene.speed(t)
    cam, yaw = scene.camera_at(t)
    parts = scene.frame_parts(s)
    rgb, zbuf, idb = render(parts, cam, background(yaw))
    rgb = outline(rgb, zbuf, idb)
    P = DUST_P + DUST_V * (s % 300 if v < 2 else 0)
    P[:, 1] = (P[:, 1] + 160) % 420 - 160; P[:, 0] = (P[:, 0] + 200) % 460 - 200
    rgb = draw_particles(rgb, zbuf, cam, P, DUST_CC)
    return rgb, s, v
