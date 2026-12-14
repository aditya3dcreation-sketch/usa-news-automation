"""Pressure cooker (15 psi gauge): model, timeline, state, cameras. Profile in XY (y up), extruded along z. Units ~ cm."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, cylinder, extrude, Camera

FPS = 30
P_SET = 15.0                           # regulator weight lifts at 15 psi (gauge)
T_COLD, T_TITLE = 1.4, 3.2
REWIND = 0.8
T1 = T_TITLE + REWIND
STEP_D = [1.9] * 6
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)
T_UP = T_STEPS[-1]
T_CARD0 = T_UP + 0.4
DUR = T_UP + 6.0
CARD = (T_UP + 0.2, DUR - 1.7)
NFRAMES = int(round(DUR * FPS))
_T = T_STEPS
T_VENT = _T[3] + 0.3                   # pressure reaches the set point and the weight starts to lift


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def pressure(t):
    """gauge pressure in psi over video time (time-lapse of a real cook)"""
    if t < T_TITLE:
        return P_SET
    if t < T1:
        return P_SET * (1 - _sm((t - T_TITLE) / REWIND))          # rewind
    if t < _T[1]:
        return 0.0
    return P_SET * _sm((t - _T[1]) / (T_VENT - _T[1]))


def boil_temp(p_psi):
    """boiling point of water (deg C) at gauge pressure p (Antoine equation, 99-374 C range)"""
    p_mmhg = (14.696 + p_psi) * 51.715
    return 1810.94 / (8.14019 - math.log10(p_mmhg)) - 244.485


def water_temp(t):
    if t < T1:
        return boil_temp(pressure(t)) if t >= T_TITLE else boil_temp(P_SET)
    if t < _T[1]:
        return 25.0 + 75.0 * _sm((t - T1) / (_T[1] - T1))
    return boil_temp(pressure(t))


def venting(t):
    return pressure(t) >= P_SET - 0.05


T_BOIL = T1 + 1.2                      # bubbles start near the end of step 1


def boiling(t):
    return water_temp(t) >= 99.0 and (t < T1 or t >= T_BOIL)


# ------------------------------------------------------------------ geometry
def build_static():
    out = []
    pot = Mesh()
    pot.add(box(-8.6, 8.6, -0.8, 0.0, -3.2, 3.2, 'steel'))                              # base
    pot.add(box(-8.6, -8.0, 0.0, 12.0, -3.2, 3.2, 'steel')); pot.add(box(8.0, 8.6, 0.0, 12.0, -3.2, 3.2, 'steel'))
    pot.add(box(-8.0, 8.0, 0.0, 12.0, -3.2, -2.8, 'dsteel'))                            # back wall
    pot.add(box(-11.5, -8.6, 9.0, 10.4, -1.0, 1.0, 'dsteel')); pot.add(box(8.6, 11.5, 9.0, 10.4, -1.0, 1.0, 'dsteel'))   # handles
    out.append((pot, 'pot'))
    lid = Mesh()
    lid.add(box(-9.0, 9.0, 12.0, 12.8, -3.4, 3.4, 'case'))
    lid.add(box(-8.0, 8.0, 11.8, 12.0, -3.0, 3.0, 'chip'))                               # gasket
    lid.add(box(-2.5, 2.5, 12.8, 14.0, -1.0, 1.0, 'dsteel'))                             # lid handle
    lid.add(box(3.6, 4.4, 12.8, 15.5, -0.5, 0.5, 'steel'))                               # vent pipe
    out.append((lid, 'lid'))
    burner = Mesh()
    burner.add(box(-7.5, 7.5, -3.2, -1.8, -2.5, 2.5, 'dsteel'))
    out.append((burner, 'burner'))
    wat = Mesh()
    wat.add(box(-8.0, 8.0, 0.0, 4.0, -2.8, 2.8, 'blue'))
    out.append((wat, 'water'))
    return out


STATIC = [(Part(m, i + 1), n) for i, (m, n) in enumerate(build_static())]


def weight_mesh():
    m = Mesh()
    m.add(box(-1.6, 1.6, 0.0, 1.5, -1.6, 1.6, 'red'))
    m.add(box(-0.3, 0.3, 1.5, 1.9, -0.3, 0.3, 'gold'))
    return m


P_WEIGHT = Part(weight_mesh(), 20)


def flame_mesh(t):
    m = Mesh()
    r = np.random.default_rng(int(t * 30))
    for k in range(7):
        x = -6.0 + 2.0 * k
        h = 1.0 + 0.8 * r.random()
        m.add(extrude([(x - 0.7, -1.8), (x + 0.7, -1.8), (x, -1.8 + h)], -0.4, 0.4, 'hot'))
    return m


def frame_parts(t):
    I3 = np.eye(3); Z = np.zeros(3)
    parts = [(p, I3, Z, None) for p, _ in STATIC]
    lift = 0.0
    if venting(t):
        lift = 0.55 + 0.18 * math.sin(2 * math.pi * 6.0 * t)
    parts.append((P_WEIGHT, I3, np.array([0.0 + 4.0, 15.5 + lift, 0.0]), None))
    if t < T_UP + 0.1:
        parts.append((Part(flame_mesh(t), 30), I3, Z, None))
    else:
        parts.append((Part(flame_mesh(t), 30), I3, Z, None))
    return parts


# ------------------------------------------------------------------ particles (drawn in world.py)
_rng = np.random.default_rng(23)
N_STEAM = 130
STEAM_P = np.stack([_rng.uniform(-7.5, 7.5, N_STEAM), _rng.uniform(4.3, 11.6, N_STEAM), _rng.uniform(-2.5, 2.5, N_STEAM)], 1)
STEAM_R = _rng.uniform(0, 1, N_STEAM)
N_BUB = 40
BUB_P = np.stack([_rng.uniform(-7.5, 7.5, N_BUB), _rng.uniform(0.2, 3.8, N_BUB), np.full(N_BUB, 3.0)], 1)
BUB_R = _rng.uniform(0, 1, N_BUB)
N_VENT = 36
VENT_R = _rng.uniform(0, 1, N_VENT)
VENT_X = _rng.uniform(-0.6, 0.6, N_VENT)


def steam_points(t):
    """(positions) drifting steam inside the head space; more of it as pressure rises"""
    p = pressure(t)
    if t >= T1 and t < _T[1] - 0.3:
        frac = 0.0 if t < T_BOIL else 0.12
    else:
        frac = 0.12 + 0.88 * min(p / P_SET, 1.0)
    n = int(N_STEAM * frac)
    P = STEAM_P[:n].copy()
    P[:, 1] = 4.3 + (P[:, 1] - 4.3 + 1.2 * t * (0.5 + STEAM_R[:n])) % 7.3
    P[:, 0] = P[:, 0] + 0.4 * np.sin(t * 2 + STEAM_R[:n] * 6)
    P[:, 2] = 3.0
    return P


def bubble_points(t):
    if not boiling(t):
        return None
    P = BUB_P.copy()
    P[:, 1] = 0.2 + (BUB_P[:, 1] + 3.0 * t * (0.6 + BUB_R)) % 3.7
    P[:, 0] = P[:, 0] + 0.2 * np.sin(t * 5 + BUB_R * 6)
    return P


def vent_points(t):
    if not venting(t):
        return None
    u = (VENT_R + 2.5 * t) % 1.0
    P = np.stack([4.0 + VENT_X * (1 + 4 * u) + 1.5 * u * np.sin(VENT_R * 9), 16.4 + 9.0 * u, np.full(N_VENT, 0.0)], 1)
    return P


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


WIDE = (1.0, 8.0, 0.0)
COLD = ((4.0, 15.0, 0.0), -15, 10, 30)
# (t0, t1, targetA, targetB, yaw0, yaw1, pitch0, pitch1, dist0, dist1)
SHOTS = [
    (0.0, T_COLD, (4.0, 15.0, 0.0), (4.0, 15.0, 0.0), -15, -15, 10, 10, 30, 28),
    (T_COLD, T_TITLE, WIDE, WIDE, -12, -12, 8, 8, 58, 56),
    (T_TITLE, _T[0], WIDE, (0, 5, 0), -12, -8, 8, 6, 56, 46),
    (_T[0], _T[1], (0, 5, 0), (0, 5, 0), -8, 6, 6, 8, 46, 42),                  # heat: water -> bubbles
    (_T[1], _T[2], (0, 6, 0), (0, 6, 0), 6, -6, 8, 8, 48, 46),                  # steam fills the sealed pot
    (_T[2], _T[3], (0, 6, 0), (0, 7, 0), -6, 4, 8, 8, 48, 46),                  # pressure up, boiling point up
    (_T[3], _T[4], (4, 13, 0), (4, 14, 0), 4, -10, 8, 10, 34, 30),              # the weight lifts
    (_T[4], _T[5], (3, 11, 0), (2, 10, 0), -10, 12, 10, 8, 38, 46),             # steam vents, pressure holds
    (_T[5], T_UP + 1e-6, (2, 10, 0), WIDE, 12, -12, 8, 8, 46, 54),              # hotter water cooks faster
    (T_UP, CARD[1], WIDE, WIDE, -12, -12, 8, 8, 56, 58),
    (CARD[1], DUR + 1e-6, WIDE, (4.0, 15.0, 0.0), -12, -15, 8, 10, 58, 30),     # back to the cold open (loop)
]
LOG_SHOTS = (2, 8, 10)


def shot_index(t):
    for i, sh in enumerate(SHOTS):
        if sh[0] <= t < sh[1]:
            return i
    return len(SHOTS) - 1


def camera_at(t):
    i = shot_index(t); t0, t1, A, B, y0, y1, p0, p1, d0, d1 = SHOTS[i]
    x = (t - t0) / (t1 - t0); u = ease(x) * 0.85 + 0.15 * x
    dist = d0 * (d1 / d0) ** u if i in LOG_SHOTS else d0 + (d1 - d0) * u
    a = np.array(A, float); b = np.array(B, float)
    tgt = a + (b - a) * u
    yaw = math.radians(y0 + (y1 - y0) * u); pit = math.radians(p0 + (p1 - p0) * u)
    pos = tgt + dist * np.array([math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit)])
    return Camera(pos, tgt, 40.0), yaw
