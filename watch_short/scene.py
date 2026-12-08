"""Mechanical watch escapement (28,800 beats/hour = 8 ticks/s): model, timeline, mechanism state, cameras.
Plate lies in the XY plane (camera looks along -Z). Units ~ mm."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import (Mesh, Part, box, cylinder, extrude, annulus, circle, gear_profile, Camera, MAT, _norm, rotz)

FPS = 30
BPS = 8.0                      # beats (ticks) per second = 28,800 per hour
TICKS_DAY = int(BPS * 86400)   # 691,200
SLOW = 0.1
T_COLD, T_TITLE = 1.4, 3.2
RAMP_DN, FF_LEN = 0.8, 2.6
STEP_D = [1.9, 1.9, 1.9, 1.9, 1.9, 1.9]      # SPRING, GEARS, ESCAPE WHEEL, FORK, BALANCE, TICK
T_RAMP = T_TITLE
T1 = T_RAMP + RAMP_DN
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)
T_UP = T_STEPS[-1]                      # fast-forward starts
T_FF_END = T_UP + FF_LEN
DUR = T_FF_END + 4.8
NFRAMES = int(round(DUR * FPS))


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def _base_speed(t):
    if t < T_RAMP:
        return 1.0
    if t < T1:
        return 10 ** (math.log10(SLOW) * _sm((t - T_RAMP) / RAMP_DN))
    return SLOW


_TSN = np.linspace(0, DUR, int(DUR * 6000) + 1)


def _build(k):
    v = np.empty_like(_TSN)
    for i, t in enumerate(_TSN):
        if t < T_UP:
            v[i] = _base_speed(t)
        elif t < T_FF_END:
            v[i] = SLOW * math.exp(k * (t - T_UP))
        else:
            v[i] = 1.0
    cum = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(_TSN))])
    return v, cum


def _s_end(k):
    return float(np.interp(T_FF_END, _TSN, _build(k)[1]))


_lo, _hi = 1.0, 12.0          # bisect the fast-forward rate so exactly one day (86,400 s) elapses by the end of it
for _ in range(60):
    _mid = (_lo + _hi) / 2
    if _s_end(_mid) < 86400.0:
        _lo = _mid
    else:
        _hi = _mid
K_FF = (_lo + _hi) / 2
_V, _CUM = _build(K_FF)
_TS = _TSN


def speed(t):
    return float(np.interp(t, _TS, _V))


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


# ------------------------------------------------------------------ mechanism kinematics
A_BAL = 3.6                 # balance amplitude (rad)
THETA_F = math.radians(6.0)  # pallet fork swing
W_STEP = 0.06


def _fstep(q):
    x = q + W_STEP; n = math.floor(x); fr = x - n
    return n + (_sm(fr / (2 * W_STEP)) if fr < 2 * W_STEP else 1.0)


def balance_angle(s):
    return A_BAL * math.sin(2 * math.pi * 4.0 * s)


def fork_angle(s):
    return -THETA_F * math.cos(math.pi * _fstep(BPS * s))


def escape_angle(s):
    """escape wheel / escape pinion angle (rad): clockwise, 12 deg (half a tooth pitch) per beat."""
    return -math.radians(12.0) * _fstep(BPS * s)


MOD = 0.6
N_BAR, N_TP, N_TW, N_FP, N_FW, N_EP, N_ESC = 44, 10, 40, 8, 40, 8, 15
BAR = np.array([0.0, 34.0]); TPOS = BAR + (MOD * (N_BAR + N_TP) / 2) * np.array([0, -1.0])
A2 = math.radians(-50); FPOS = TPOS + (MOD * (N_TW + N_FP) / 2) * np.array([math.cos(A2), math.sin(A2)])
A3 = math.radians(-110); EPOS = FPOS + (MOD * (N_FW + N_EP) / 2) * np.array([math.cos(A3), math.sin(A3)])
A1 = math.radians(-90)
PPOS = EPOS + np.array([0, -9.5])
BPOS = PPOS + np.array([0, -10.4])
ESC_R, ESC_RF = 5.6, 3.7
PAL = 2.94, 5.45            # pallet stone offsets from the fork pivot (x, y)
JEWEL_R = 2.4


def _inv(theta2, alpha, n1, n2):
    """angle of the driving wheel (n1 teeth) given the driven pinion angle, for a meshed pair on line-of-centres alpha."""
    return alpha - (theta2 - alpha - math.pi - math.pi / n2) * n2 / n1


def train_angles(s):
    te = escape_angle(s)
    tf = _inv(te, A3, N_FW, N_EP)           # fourth wheel (+ fourth pinion, same arbor)
    tt = _inv(tf, A2, N_TW, N_FP)           # third wheel (+ third pinion)
    tb = _inv(tt, A1, N_BAR, N_TP)          # barrel
    return te, tf, tt, tb


# ------------------------------------------------------------------ geometry
def gear(N, z0, z1, mat, hub=0.9, spokes=0, hole=0.0):
    prof, angs, rf = gear_profile(N, MOD)
    m = extrude(prof, z0, z1, mat)
    return m


def wheel_open(N, z0, z1, mat, spokes=4, hub=0.7):
    prof, angs, rf = gear_profile(N, MOD)
    rin = rf - 0.7
    inner = [(rin * math.cos(a), rin * math.sin(a)) for a in angs]
    m = annulus(prof, inner, z0, z1, mat)
    for sidx in range(spokes):
        a = 2 * math.pi * sidx / spokes + math.pi / 4
        sp = box(hub * 0.6, rin + 0.05, -0.28, 0.28, z0 + 0.02, z1 - 0.02, mat)
        c, s_ = math.cos(a), math.sin(a)
        V = np.array(sp.V); V = np.stack([V[:, 0] * c - V[:, 1] * s_, V[:, 0] * s_ + V[:, 1] * c, V[:, 2]], 1)
        Nn = np.array(sp.N); Nn = np.stack([Nn[:, 0] * c - Nn[:, 1] * s_, Nn[:, 0] * s_ + Nn[:, 1] * c, Nn[:, 2]], 1)
        sp.V = [tuple(v) for v in V]; sp.N = [tuple(v) for v in Nn]
        m.add(sp)
    m.add(cylinder(hub, z0 - 0.05, z1 + 0.05, mat, n=12))
    return m


def escape_wheel(z0, z1):
    p = 2 * math.pi / N_ESC; pts = []
    for i in range(N_ESC):
        a = i * p
        pts += [(ESC_RF, a), (ESC_R, a + 0.32 * p), (ESC_R, a + 0.40 * p), (ESC_RF, a + 0.62 * p)]
    poly = [(r * math.cos(a), r * math.sin(a)) for r, a in pts]
    m = extrude(poly, z0, z1, 'gold')
    m.add(cylinder(1.0, z0 - 0.05, z1 + 0.05, 'steel', n=12))
    return m


def _bar(x0, y0, x1, y1, w, z0, z1, mat):
    d = np.array([x1 - x0, y1 - y0], float); L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]]) * w / 2
    a = np.array([x0, y0]); b = np.array([x1, y1])
    return extrude([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], z0, z1, mat)


def fork_mesh(z0, z1):
    m = Mesh()
    m.add(_bar(0, 0, PAL[0], PAL[1], 0.8, z0, z1, 'steel'))
    m.add(_bar(0, 0, -PAL[0], PAL[1], 0.8, z0, z1, 'steel'))
    m.add(_bar(0, 0, 0, -8.0, 1.0, z0, z1, 'steel'))
    for sx in (-1, 1):
        m.add(_bar(sx * 0.9, -8.0, sx * 0.9, -5.6, 0.45, z0, z1, 'steel'))          # fork prongs
        m.add(box(sx * PAL[0] - 0.6, sx * PAL[0] + 0.6, PAL[1] - 0.5, PAL[1] + 0.5, z0 - 0.05, z1 + 0.05, 'red'))   # pallet stones
    m.add(cylinder(1.0, z0 - 0.05, z1 + 0.05, 'gold', n=12))
    return m


def balance_mesh():
    m = Mesh()
    outer = circle(8.0, 36); inner = circle(7.2, 36)
    m.add(annulus(outer, inner, 4.4, 5.0, 'brass'))
    for k in range(4):
        a = 2 * math.pi * k / 4 + math.pi / 4
        sp = box(0.5, 7.4, -0.3, 0.3, 4.45, 4.95, 'brass')
        c, s_ = math.cos(a), math.sin(a)
        V = np.array(sp.V); V = np.stack([V[:, 0] * c - V[:, 1] * s_, V[:, 0] * s_ + V[:, 1] * c, V[:, 2]], 1)
        Nn = np.array(sp.N); Nn = np.stack([Nn[:, 0] * c - Nn[:, 1] * s_, Nn[:, 0] * s_ + Nn[:, 1] * c, Nn[:, 2]], 1)
        sp.V = [tuple(v) for v in V]; sp.N = [tuple(v) for v in Nn]
        m.add(sp)
        m.add(cylinder(0.6, 4.2, 5.2, 'gold', n=8, cx=8.0 * math.cos(a), cy=8.0 * math.sin(a)))      # timing weights
    m.add(cylinder(0.7, 3.0, 5.8, 'steel', n=10))                                                  # staff
    m.add(cylinder(2.0, 3.15, 3.65, 'gold', n=16))                                                 # impulse roller
    m.add(cylinder(0.5, 3.0, 3.8, 'red', n=8, cx=0, cy=JEWEL_R))                                   # impulse jewel (at +90 deg)
    return m


def hairspring_mesh(phi):
    m = Mesh(); turns = 5.5; n = 120
    pts = []
    for i in range(n + 1):
        u = i / n; r = 0.9 + 4.9 * u; a = 2 * math.pi * turns * u + phi * (1 - u)
        pts.append((r, a))
    for (r0, a0), (r1, a1) in zip(pts[:-1], pts[1:]):
        w = 0.28
        P = lambda r, a: (r * math.cos(a), r * math.sin(a))
        i0, o0, i1, o1 = P(r0 - w, a0), P(r0 + w, a0), P(r1 - w, a1), P(r1 + w, a1)
        z = 5.4
        m.quad((*i0, z), (*o0, z), (*o1, z), (*i1, z), (0, 0, 1), 'steel')
    return m


def spring_mesh():
    m = Mesh()
    m.add(cylinder(12.6, 1.0, 1.15, 'dsteel', n=44))
    turns = 6.0; n = 160; pts = []
    for i in range(n + 1):
        u = i / n; r = 2.2 + 9.6 * u; a = 2 * math.pi * turns * u
        pts.append((r, a))
    for (r0, a0), (r1, a1) in zip(pts[:-1], pts[1:]):
        w = 0.34
        P = lambda r, a: (r * math.cos(a), r * math.sin(a))
        i0, o0, i1, o1 = P(r0 - w, a0), P(r0 + w, a0), P(r1 - w, a1), P(r1 + w, a1)
        m.quad((*i0, 1.3), (*o0, 1.3), (*o1, 1.3), (*i1, 1.3), (0, 0, 1), 'steel')
    m.add(cylinder(1.6, 1.0, 1.7, 'gold', n=14))
    m.add(box(0.3, 2.6, -0.2, 0.2, 1.7, 1.8, 'red'))
    return m


def build_static():
    out = []
    out.append((box(-24, 30, -46, 54, -1.4, -0.4, 'pcb'), 'plate'))
    jew = Mesh()
    for p, ztop in ((BAR, 1.9), (TPOS, 2.6), (FPOS, 3.3), (EPOS, 4.2), (PPOS, 4.2), (BPOS, 6.1)):
        jew.add(cylinder(0.75, -0.4, ztop - 0.3, 'dsteel', n=8, cx=p[0], cy=p[1]))
        jew.add(cylinder(0.9, -0.4, -0.1, 'red', n=10, cx=p[0], cy=p[1]))
    for x, y in ((-20, 50), (26, 50), (-20, -42), (26, -42)):
        jew.add(cylinder(1.3, -0.4, 0.3, 'gold', n=10, cx=x, cy=y))
    out.append((jew, 'jewels'))
    return out


def build_moving():
    mv = {}
    mv['barrel'] = (spring_mesh(), BAR)
    bw = Mesh(); bw.add(wheel_open(N_BAR, 0.2, 0.8, 'brass', spokes=0, hub=0.8))
    bw.add(cylinder(12.6, 0.9, 1.0, 'dsteel', n=44))
    mv['barrel_gear'] = (bw, BAR)
    mv['tpin'] = (gear(N_TP, 0.2, 0.8, 'steel'), TPOS)
    tw = Mesh(); tw.add(wheel_open(N_TW, 1.2, 1.7, 'brass', spokes=4, hub=0.7)); tw.add(cylinder(0.5, 0.2, 2.5, 'steel', n=8))
    mv['twheel'] = (tw, TPOS)
    mv['fpin'] = (gear(N_FP, 1.2, 1.7, 'steel'), FPOS)
    fw = Mesh(); fw.add(wheel_open(N_FW, 2.2, 2.7, 'brass', spokes=4, hub=0.7)); fw.add(cylinder(0.5, 1.2, 3.2, 'steel', n=8))
    mv['fwheel'] = (fw, FPOS)
    ep = Mesh(); ep.add(gear(N_EP, 2.2, 2.7, 'steel')); ep.add(escape_wheel(3.2, 3.7)); ep.add(cylinder(0.5, 2.2, 4.0, 'steel', n=8))
    mv['escape'] = (ep, EPOS)
    mv['fork'] = (fork_mesh(3.2, 3.7), PPOS)
    mv['balance'] = (balance_mesh(), BPOS)
    return mv


STATIC = [(Part(m, i), name) for i, (m, name) in enumerate(build_static())]
_MOV = build_moving()
MOV = {k: (Part(m, 100 + i), pos) for i, (k, (m, pos)) in enumerate(_MOV.items())}


def frame_parts(s):
    I3 = np.eye(3); Z = np.zeros(3)
    te, tf, tt, tb = train_angles(s)
    phi = balance_angle(s); psi = fork_angle(s)
    ang = {'barrel': tb, 'barrel_gear': tb, 'tpin': tt, 'twheel': tt, 'fpin': tf, 'fwheel': tf, 'escape': te, 'fork': psi, 'balance': phi}
    parts = [(p, I3, Z, None) for p, _ in STATIC]
    for k, (p, pos) in MOV.items():
        parts.append((p, rotz(ang[k]), np.array([pos[0], pos[1], 0.0]), None))
    hs = Part(hairspring_mesh(phi), 300)
    parts.append((hs, I3, np.array([BPOS[0], BPOS[1], 0.0]), None))
    return parts, phi, psi


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


_T = T_STEPS
SHOTS = [
    (0.0, T_COLD, (4.3, -11, 0), (4.3, -12, 0), -22, -12, 28, 30, 30, 27),                     # cold open: fork + escape wheel, real speed
    (T_COLD, T_TITLE, (3, 4, 0), (3, 4, 0), -16, -10, 20, 18, 128, 122),                       # title: whole movement
    (T_TITLE, _T[0], (3, 4, 0), (0, 34, 0), -10, -22, 18, 30, 122, 44),                        # push in to the barrel
    (_T[0], _T[1], (0, 34, 0), (0, 31, 0), -22, 12, 30, 24, 44, 36),                           # SPRING
    (_T[1], _T[2], (5, 12, 0), (5, 10, 0), 16, -14, 24, 28, 54, 44),                           # GEARS
    (_T[2], _T[3], (4.3, -6, 0), (4.3, -7, 0), 14, -10, 28, 36, 32, 26),                       # ESCAPE WHEEL
    (_T[3], _T[4], (4.3, -13, 0), (4.3, -14, 0), -24, 24, 34, 28, 24, 19),                     # FORK
    (_T[4], _T[5], (4.3, -26, 0), (4.3, -27, 0), 20, -16, 36, 26, 40, 30),                     # BALANCE
    (_T[5], T_UP + 1e-6, (4.3, -17, 0), (4.3, -17, 0), -10, 14, 24, 30, 54, 42),               # TICK: escapement + balance together
    (T_UP, T_FF_END, (3, 4, 0), (3, 4, 0), 14, -14, 20, 22, 124, 116),                         # fast forward: whole movement
    (T_FF_END, DUR - 1.6, (3, 4, 0), (3, 4, 0), -14, -16, 22, 20, 116, 120),                   # final card
    (DUR - 1.6, DUR + 1e-6, (3, 4, 0), (4.3, -11, 0), -16, -22, 20, 28, 120, 30),              # push back to the cold open (loop)
]
LOG_SHOTS = (2, 11)


def shot_index(t):
    for i, sh in enumerate(SHOTS):
        if sh[0] <= t < sh[1]:
            return i
    return len(SHOTS) - 1


def camera_at(t):
    i = shot_index(t); t0, t1, A, B, y0, y1, p0, p1, d0, d1 = SHOTS[i]
    x = (t - t0) / (t1 - t0); u = ease(x) * 0.85 + 0.15 * x
    dist = d0 * (d1 / d0) ** u if i in LOG_SHOTS else d0 + (d1 - d0) * u
    tgt = np.array(A, float) + (np.array(B, float) - np.array(A, float)) * u
    yaw = math.radians(y0 + (y1 - y0) * u); pit = math.radians(p0 + (p1 - p0) * u)
    pos = tgt + dist * np.array([math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit)])
    return Camera(pos, tgt, 40.0), yaw
