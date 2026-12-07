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
C_PRESS = col('#ffffff', '#c8f0ff', '#fff0a0')
C_FIRE = col('#ffffff', '#ffd060', '#ff8a3a', '#e0402a')
C_HOT = col('#ffd060', '#ff8a3a', '#e0402a', '#c4cee2')
C_EXH = col('#8a93a8', '#46506a', '#c4cee2', '#ff8a3a')
C_COOL = col('#d0e8ff', '#8ab0ff', '#ffffff')
C_DUST = col('#3a4a80', '#5a6aa8', '#8a9ad0', '#c8d4ff')

rng0 = np.random.default_rng(31)
N_DUST = 400
DUST_P = np.stack([rng0.uniform(-70, 70, N_DUST), rng0.uniform(-45, 70, N_DUST), rng0.uniform(-40, 40, N_DUST)], 1)
DUST_V = np.stack([rng0.uniform(-0.3, 0.3, N_DUST), rng0.uniform(0.1, 0.5, N_DUST), rng0.uniform(-0.3, 0.3, N_DUST)], 1)
DUST_CC = C_DUST[rng0.integers(0, 4, N_DUST)]

N_CORE, N_BYP, N_COOL = 900, 260, 300
CORE_B = rng0.random(N_CORE); CORE_R = rng0.random(N_CORE); CORE_A = rng0.uniform(0, 2 * math.pi, N_CORE); CORE_C = rng0.random(N_CORE)
BYP_B = rng0.random(N_BYP); BYP_R = rng0.uniform(5.9, 10.3, N_BYP); BYP_A = rng0.uniform(0, 2 * math.pi, N_BYP); BYP_C = rng0.random(N_BYP)
COOL_B = rng0.random(N_COOL); COOL_BL = rng0.integers(0, 18, N_COOL); COOL_Z = rng0.integers(0, 2, N_COOL)
CORE_RATE = 55.0       # core flow: path lengths per sim-second
BYP_RATE = 70.0
COOL_RATE = 40.0
Z_TOP, Z_BOT = 35.0, -36.0


def pick(pal, u):
    return pal[np.minimum((u * len(pal)).astype(int), len(pal) - 1)]


def to_world(l, z):
    """local (x, y, z) -> world (R_HEAD)."""
    return np.stack([l[:, 0], z, -l[:, 1]], 1)


def particles(s, ah, al, fast, rng):
    out = []
    P = DUST_P + DUST_V * (s % 300)
    P[:, 1] = (P[:, 1] + 45) % 115 - 45; P[:, 0] = (P[:, 0] + 70) % 140 - 70
    out.append((P, DUST_CC, 1))
    # ---- bypass air (cold, fast): straight down the outer duct
    u = rng.random(N_BYP) if fast else (BYP_B + s * BYP_RATE / 72.0) % 1.0
    z = 41.0 - u * 50.0
    loc = np.stack([BYP_R * np.cos(BYP_A), BYP_R * np.sin(BYP_A)], 1)
    out.append((to_world(np.concatenate([loc, np.zeros((N_BYP, 1))], 1), z), pick(C_AIR, BYP_C), 2))
    # ---- core flow: air -> squeezed air -> fire -> hot gas -> exhaust plume
    u = rng.random(N_CORE) if fast else (CORE_B + s * CORE_RATE / 71.0) % 1.0
    z = Z_TOP - u * (Z_TOP - Z_BOT)
    rin = np.array([core_r(zz) for zz in z])
    r = np.where((z < 12.0) & (z > 2.5), 2.3 + CORE_R * 1.4, 1.6 + CORE_R * np.maximum(rin - 1.9, 0.2))
    loc = np.stack([r * np.cos(CORE_A), r * np.sin(CORE_A), np.zeros(N_CORE)], 1)
    Pw = to_world(loc, z)
    # sizes / colours per zone
    zones = [(z >= 12.0, C_AIR, 2), (z >= 12.0, None, 0)]
    m_air = z >= 12.0
    m_fire = (z < 12.0) & (z >= 2.5)
    m_hot = (z < 2.5) & (z >= -19.0)
    m_exh = z < -19.0
    pres = np.clip((30.0 - z) / 18.0, 0, 1)                      # 0 at fan, 1 at combustor entry
    for m, pal, size in ((m_air, None, 2), (m_fire, C_FIRE, 4), (m_hot, C_HOT, 3), (m_exh, C_EXH, 3)):
        if not m.any():
            continue
        if pal is None:
            cc = np.where((pres[m] > 0.5)[:, None], pick(C_PRESS, CORE_C[m]), pick(C_AIR, CORE_C[m]))
        else:
            cc = pick(pal, CORE_C[m])
        out.append((Pw[m], cc, size))
    # ---- flame core glow: dense bright particles inside the combustor
    n = 420
    zf = rng.uniform(3.0, 11.2, n)
    rf = rng.uniform(2.3, 3.8, n); af = rng.uniform(0, 2 * math.pi, n)
    out.append((to_world(np.stack([rf * np.cos(af), rf * np.sin(af), np.zeros(n)], 1), zf), pick(C_FIRE, rng.random(n)), 4))
    # ---- cooling air film on the HP turbine blades (rotates with the HP rotor)
    ph = rng.random(N_COOL) if fast else (COOL_B + s * COOL_RATE) % 1.0
    zc = np.array([-3.0, -6.8])[COOL_Z]
    rad = 2.0 + ph * (3.65 - 2.0)
    ang = ah + 2 * math.pi * COOL_BL / 18 + (0.25 + 0.42 + 0.45 + ph * 0.25) / rad
    loc = np.stack([rad * np.cos(ang), rad * np.sin(ang), np.zeros(N_COOL)], 1)
    out.append((to_world(loc, zc + 0.75 * (rng.random(N_COOL) - 0.5)), pick(C_COOL, rng.random(N_COOL)), 3))
    return out


def core_r(z):
    return scene.core_r_in(z)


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
    fast = scene.REV2 * v > 2.0
    cam, yaw = scene.camera_at(t)
    parts, ah, al = scene.frame_parts(s, fast, rng)
    rgb, zbuf, idb = render(parts, cam, background(yaw))
    rgb = outline(rgb, zbuf, idb)
    rgb = draw_particles(rgb, zbuf, cam, particles(s, ah, al, fast, rng))
    return rgb, s, v
