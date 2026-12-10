"""Background, dust, air-cushion particles and the full 3D frame."""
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


C_AIR = col('#3a6ae0', '#5a8af0', '#8ab0ff', '#d0e0ff')
rng0 = np.random.default_rng(61)
N_AIR = 46
AIR_DA = rng0.uniform(-0.22, 0.04, N_AIR)            # angle offset around the head (air dragged by the disc)
AIR_DR = rng0.uniform(-2.2, 2.2, N_AIR)
AIR_Z = rng0.uniform(0.55, 1.35, N_AIR)
AIR_C = C_AIR[rng0.integers(0, 4, N_AIR)]


def particles(t, s, v):
    out = []
    if v < 0.1:
        h = scene.head_pos(t); r = float(np.hypot(*h)); a0 = math.atan2(h[1], h[0])
        ph = (scene.platter_angle(s) * 0.5) % 0.26                      # slow drift of the air layer along the track
        a = a0 + AIR_DA * 0.0 - 0.26 + ((AIR_DA + 0.22) / 0.26 * 0.26 + ph) % 0.26
        P = np.stack([(r + AIR_DR) * np.cos(a), (r + AIR_DR) * np.sin(a), AIR_Z], 1)
        out.append((P, AIR_C, 2))
    return out


def draw_particles(rgb, zbuf, cam, plist):
    for P, C, size in plist:
        sx, sy, z = cam.project(cam.to_cam(P))
        for i in np.nonzero(z > 0.5)[0]:
            k = size
            x = int(sx[i]) - (k // 2); y = int(sy[i]) - (k // 2)
            if 0 <= x < W - k + 1 and 0 <= y < H - k + 1 and z[i] < zbuf[y, x] - 0.02:
                rgb[y:y + k, x:x + k] = C[i]
    return rgb


def world_frame(t, seed):
    s = scene.sim_time(t); v = scene.speed(t)
    cam, yaw = scene.camera_at(t)
    parts = scene.frame_parts(t, s, v)
    rgb, zbuf, idb = render(parts, cam, background(yaw))
    rgb = outline(rgb, zbuf, idb)
    rgb = draw_particles(rgb, zbuf, cam, particles(t, s, v))
    return rgb, s, v
