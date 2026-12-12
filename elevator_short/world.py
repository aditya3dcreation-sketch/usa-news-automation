"""Background, sparks and the full 3D frame."""
import math
import numpy as np
import scene
from engine import W, H, BAYER, hexrgb, render, outline

WALL = np.array([hexrgb(c) for c in ['#070b1c', '#0c1430', '#132044', '#1c2d5a']], np.uint8)
HOLE = np.array(hexrgb('#04060f'), np.uint8)
_YY, _XX = np.mgrid[0:H, 0:W].astype(float)
C_SPARK = np.array([hexrgb(c) for c in ['#ffffff', '#fff0a0', '#ffd23f']], np.uint8)


def background(yaw):
    shift = yaw * 60.0
    d = np.sqrt((_XX - 70 + shift * 0.3) ** 2 + ((_YY - 120) / 1.25) ** 2)
    I = np.clip(1.05 - d / 330.0, 0, 1) ** 1.3
    img = WALL[np.clip(np.floor(I * 3 + BAYER), 0, 3).astype(int)]
    gx = (_XX + shift) % 16; gy = _YY % 16
    img[(gx >= 7) & (gx < 9) & (gy >= 7) & (gy < 9)] = HOLE
    img[(_YY % 96) == 0] = HOLE
    return img


def draw_sparks(rgb, zbuf, cam, sp):
    if sp is None:
        return rgb
    P, ci = sp
    sx, sy, z = cam.project(cam.to_cam(P))
    for i in np.nonzero(z > 0.5)[0]:
        x = int(sx[i]); y = int(sy[i]); k = 2 if z[i] < 12 else 1
        if 0 <= x < W - k and 0 <= y < H - k and z[i] < zbuf[y, x] - 0.02:
            rgb[y:y + k, x:x + k] = C_SPARK[ci[i]]
    return rgb


def world_frame(t, seed):
    s = scene.sim_time(t); v = scene.speed(t)
    cam, yaw = scene.camera_at(t)
    parts = scene.frame_parts(t, s)
    rgb, zbuf, idb = render(parts, cam, background(yaw))
    rgb = outline(rgb, zbuf, idb)
    rgb = draw_sparks(rgb, zbuf, cam, scene.sparks(t, s, seed))
    return rgb, s, v
