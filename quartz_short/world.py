"""Background wall, bench, particles, and the full 3D frame (before UI)."""
import math
import numpy as np
from engine import W, H, BAYER, hexrgb, render, outline, Part, box, rotz
import scene

WALL = np.array([hexrgb(c) for c in ['#070b1c', '#0c1430', '#132044', '#1c2d5a']], np.uint8)
HOLE = np.array(hexrgb('#04060f'), np.uint8)


def background(yaw):
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    shift = yaw * 60.0
    # soft lamp light from upper-left, dithered into 4 navy steps
    d = np.sqrt(((xx - 70 + shift * 0.3) / 1.0) ** 2 + ((yy - 120) / 1.25) ** 2)
    I = np.clip(1.05 - d / 330.0, 0, 1) ** 1.3
    lvl = np.clip(np.floor(I * 3 + BAYER), 0, 3).astype(int)
    img = WALL[lvl]
    # pegboard holes with parallax
    gx = (xx + shift) % 16; gy = yy % 16
    holes = (gx >= 7) & (gx < 9) & (gy >= 7) & (gy < 9)
    img[holes] = HOLE
    # plank seams
    seam = ((yy % 96) == 0)
    img[seam] = HOLE
    return img


BENCH = Part(box(-60, 60, -19.0, -17.0, -30, 30, 'wood'), 50)
PEDESTAL = Part(box(-5.0, 5.0, -17.0, -13.7, -3.0, 3.6, 'wood'), 51)
LIP = Part(box(-5.0, 5.0, -15.2, -13.7, 3.6, 4.4, 'wood'), 52)

rng0 = np.random.default_rng(7)
N_DUST = 420
DUST_P = np.stack([rng0.uniform(-30, 30, N_DUST), rng0.uniform(-18, 30, N_DUST), rng0.uniform(-6, 24, N_DUST)], 1)
DUST_V = np.stack([rng0.uniform(-0.25, 0.25, N_DUST), rng0.uniform(0.05, 0.35, N_DUST), rng0.uniform(-0.2, 0.2, N_DUST)], 1)
DUST_C = np.array([hexrgb(c) for c in ['#3a4a80', '#5a6aa8', '#8a9ad0', '#c8d4ff']], np.uint8)[rng0.integers(0, 4, N_DUST)]


def particles(st, cam, fast, rng, v):
    """list of (world xyz array (n,3), rgb (n,3) uint8, size px)."""
    out = []
    s = st['s']
    # floating dust (moves in sim time -> freezes in slow-mo)
    P = DUST_P + DUST_V * ((s - scene.S0) % 400)[None]
    P[:, 1] = (P[:, 1] + 18) % 48 - 18
    P[:, 0] = (P[:, 0] + 30) % 60 - 30
    out.append((P, DUST_C, 1))
    # battery -> chip DC current: electrons drift along the trace (sim time)
    pts = scene.TRACES['bat']
    fr = (np.arange(10) / 10 + s * 1.5) % 1.0
    E = np.array([[*scene.poly_point(pts, f), scene.Z_PLATE + 0.12] for f in fr])
    out.append((E, np.tile(np.array(hexrgb('#9ff8ff'), np.uint8), (len(E), 1)), 1))
    # chip <-> crystal AC drive: electrons slosh in phase with the crystal
    ph = rng.random() if fast else st['xtal_phase']
    for key, sgn in (('xa', 1), ('xb', -1)):
        pts = scene.TRACES[key]
        base = np.arange(8) / 8
        fr = np.clip(base + sgn * 0.05 * math.sin(2 * math.pi * ph), 0, 0.999)
        E = np.array([[*scene.poly_point(pts, f), scene.Z_PLATE + 0.12] for f in fr])
        out.append((E, np.tile(np.array(hexrgb('#9ff8ff'), np.uint8), (len(E), 1)), 1))
    # sparks at the crystal electrodes on each drive half-cycle
    cyc = st['cycle'] if not fast else int(rng.integers(0, 1 << 30))
    age = st['xtal_phase'] if not fast else rng.random()
    for c in (cyc, cyc - 1):
        a = age + (cyc - c)
        if a > 0.7:
            continue
        r = np.random.default_rng(c & 0xffffffff)
        n = 10
        base = np.stack([r.choice(scene.FORK_X, n) + r.uniform(-0.2, 0.2, n), r.uniform(3.4, 6.8, n), np.full(n, 1.15)], 1)
        vel = np.stack([r.uniform(-1.2, 1.2, n), r.uniform(-0.6, 1.2, n), r.uniform(0.4, 1.6, n)], 1)
        P = base + vel * a
        col = np.array([hexrgb('#fff6a0'), hexrgb('#ffd23f'), hexrgb('#9ff8ff')], np.uint8)[r.integers(0, 3, n)]
        out.append((P, col, 1))
    # motor pulse: current rushes down the trace + sparks at the coil, dust puff at landing
    u = st['u']
    if u < scene.DRIVE_T * 1.5:
        g = u / scene.DRIVE_T
        fr = (np.arange(16) / 16 + g * 1.0) % 1.0
        fr = fr[fr < min(g * 1.5, 1.0)] if g < 0.66 else fr
        E = np.array([[*scene.poly_point(scene.TRACES['mot'], f), scene.Z_PLATE + 0.12] for f in fr]) if len(fr) else np.zeros((0, 3))
        out.append((E, np.tile(np.array(hexrgb('#fff6a0'), np.uint8), (len(E), 1)), 1))
    if u < scene.DRIVE_T * 2:
        r = np.random.default_rng(st['k'] & 0xffffffff)
        n = 40
        base = np.stack([r.uniform(scene.COIL[0], scene.COIL[1], n), np.full(n, scene.COIL[2]) + r.uniform(-0.6, 0.6, n), r.uniform(1.4, 2.0, n)], 1)
        vel = np.stack([r.uniform(-1, 1, n), r.uniform(-1, 1, n), r.uniform(0.5, 2.5, n)], 1) * 160
        a = u
        P = base + vel * a + np.array([0, 0, -1]) * 900 * a * a
        col = np.array([hexrgb('#fff6a0'), hexrgb('#ffd23f'), hexrgb('#ff8a3a')], np.uint8)[r.integers(0, 3, n)]
        keep = P[:, 2] > 0.3
        out.append((P[keep], col[keep], 1))
    lu = u - scene.STEP_T
    if 0 <= lu < 0.06:
        r = np.random.default_rng((st['k'] * 7) & 0xffffffff)
        n = 24
        ang = r.uniform(0, 2 * math.pi, n)
        base = np.stack([scene.C_R[0] + 1.1 * np.cos(ang), scene.C_R[1] + 1.1 * np.sin(ang), np.full(n, 1.5)], 1)
        vel = np.stack([np.cos(ang), np.sin(ang), r.uniform(0.3, 1.0, n)], 1) * 35
        P = base + vel * lu
        col = np.array([hexrgb('#c4cee2'), hexrgb('#8a9ad0')], np.uint8)[r.integers(0, 2, n)]
        out.append((P, col, 1))
    return out


def draw_particles(rgb, zbuf, cam, plist):
    for P, C, size in plist:
        if len(P) == 0:
            continue
        Pc = cam.to_cam(P)
        sx, sy, z = cam.project(Pc)
        ok = (z > 0.5)
        sz = np.where(z < 22, 2, 1) if size == 1 else np.full(len(z), size)
        for i in np.nonzero(ok)[0]:
            x = int(sx[i]); y = int(sy[i]); k = int(sz[i])
            if 0 <= x < W - k + 1 and 0 <= y < H - k + 1:
                if z[i] < zbuf[y, x] - 0.05:
                    rgb[y:y + k, x:x + k] = C[i]
    return rgb


def world_frame(t, frame_seed):
    rng = np.random.default_rng(frame_seed)
    s = scene.sim_time(t); v = scene.speed(t)
    st = scene.mech_state(s)
    fast = scene.F_XTAL * v > 6.0
    cam, yaw = scene.camera_at(t)
    parts, disp = scene.frame_parts(st, fast, rng)
    I3 = np.eye(3); Z = np.zeros(3)
    parts += [(BENCH, I3, Z, None), (PEDESTAL, I3, Z, None), (LIP, I3, Z, None)]
    # watch stands upright on the pedestal (already modelled upright: dial faces +z, 12 o'clock is +y)
    bg = background(yaw)
    rgb, zbuf, idb = render(parts, cam, bg)
    rgb = outline(rgb, zbuf, idb)
    rgb = draw_particles(rgb, zbuf, cam, particles(st, cam, fast, rng, v))
    return rgb, st, v
