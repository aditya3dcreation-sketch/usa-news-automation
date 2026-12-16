"""Washing machine spin cycle (1,200 RPM): drum in the XY plane (axis = z), units cm."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, extrude, annulus, circle, cylinder, Camera, rotz

FPS = 30
R_DRUM = 25.0                          # drum wall outer radius (cm)
RPM_MAX = 1200.0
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


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def rpm(t):
    if t < T_TITLE:
        return RPM_MAX
    if t < T1:
        return 45.0 + (RPM_MAX - 45.0) * (1 - _sm((t - T_TITLE) / REWIND))
    if t < _T[1]:
        return 45.0
    if t < _T[2]:
        return 45.0 + 355.0 * _sm((t - _T[1]) / (_T[2] - _T[1]))
    if t < _T[4]:
        return 400.0 + 800.0 * _sm((t - _T[2]) / (_T[4] - _T[2]) * 1.0)
    return RPM_MAX


def g_force(r):
    """centripetal acceleration at the drum wall in g: omega^2 r / g"""
    w = r * 2 * math.pi / 60.0
    return w * w * (R_DRUM / 100.0) / 9.81


def vis_rate(t):
    """visual revolutions per second (capped so the picture does not strobe)"""
    return 0.06 + 0.8 * _sm(rpm(t) / RPM_MAX)


_GRID = np.arange(0, DUR + 0.5, 1 / 240.0)
_CUM = np.concatenate([[0.0], np.cumsum([vis_rate(x) / 240.0 for x in _GRID[:-1]])]) * 360.0
_END = float(np.interp(DUR, _GRID, _CUM))
_RES = _END - 360.0 * round(_END / 360.0)


def angle(t):
    """drum angle in degrees; tweaked so the last frame matches the first (loop)"""
    return float(np.interp(t, _GRID, _CUM)) - _RES * _sm((t - T_UP) / (DUR - T_UP))


def pinned(t):
    return _sm((rpm(t) - 60.0) / 240.0)


def spray(t):
    return _sm((rpm(t) - 250.0) / 300.0)


# ------------------------------------------------------------------ geometry
def _poly(a0, a1, r0, r1):
    a0, a1 = math.radians(a0), math.radians(a1)
    return [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)),
            (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]


def drum_mesh():
    m = Mesh()
    for k in range(24):
        m.add(extrude(_poly(k * 15 + 3, k * 15 + 12, 22.0, R_DRUM), -8.0, 8.0, 'steel'))
    m.add(cylinder(22.0, -8.5, -8.0, 'chip', 40))                                   # back plate
    for k in range(4):                                                              # spokes on the back plate
        m.add(extrude(_poly(k * 90 - 5, k * 90 + 5, 2.0, 21.5), -8.0, -7.0, 'dsteel'))
    m.add(cylinder(3.0, -8.0, -6.5, 'gold', 16))
    for k in range(3):                                                              # lifters
        m.add(extrude(_poly(k * 120 - 4, k * 120 + 4, 19.0, 22.0), -7.5, 7.5, 'brass'))
    return m


def tub_mesh():
    m = Mesh()
    m.add(annulus(circle(30.0, 64), circle(27.5, 64), -9.5, 9.5, 'case'))
    m.add(cylinder(30.0, -10.5, -10.0, 'dsteel', 64))
    return m


P_DRUM = Part(drum_mesh(), 1)
P_TUB = Part(tub_mesh(), 2)
CLOTH_MAT = ['red', 'gold', 'white', 'copper', 'blue', 'green' if False else 'red']
P_CLOTH = [Part(box(-3.2, 3.2, -1.6, 1.6, -5.5, 5.5, CLOTH_MAT[i]), 10 + i) for i in range(6)]
_rng = np.random.default_rng(5)
_PILE = [(-10 + 4.0 * i, -17.0 + 1.5 * (i % 2)) for i in range(6)]


def frame_parts(t):
    I3 = np.eye(3); Z = np.zeros(3)
    a = angle(t)
    parts = [(P_TUB, I3, Z, None), (P_DRUM, rotz(math.radians(a)), Z, None)]
    w = pinned(t)
    for i, P in enumerate(P_CLOTH):
        wob = 0.25 * math.sin(t * 2.0 + i)
        px, py = _PILE[i][0] + 1.2 * math.sin(t * 1.3 + i), _PILE[i][1] + 0.6 * math.sin(t * 1.9 + 2 * i)
        th = math.radians(a + 60 * i)
        wx, wy = 20.3 * math.cos(th), 20.3 * math.sin(th)
        x = px * (1 - w) + wx * w; y = py * (1 - w) + wy * w
        rot = wob * (1 - w) + (th + math.pi / 2) * w
        parts.append((P, rotz(rot), np.array([x, y, 0.0]), None))
    return parts


# ------------------------------------------------------------------ droplets (drawn in world.py)
N_DROP = 120
_DA = _rng.uniform(0, 2 * math.pi, N_DROP)
_DP = _rng.uniform(0, 1, N_DROP)
_DZ = _rng.uniform(-6, 6, N_DROP)


def drop_points(t):
    f = spray(t)
    n = int(N_DROP * f)
    if n == 0:
        return None
    u = (_DP[:n] + 1.6 * t) % 1.0
    r = 22.5 + 7.0 * u
    a = _DA[:n] + math.radians(angle(t)) * 0.0
    return np.stack([r * np.cos(a), r * np.sin(a), np.full(n, 10.2)], 1)


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


COLD = (0, -10, 0)
SHOTS = [
    (0.0, T_COLD, COLD, COLD, -12, -12, 6, 6, 185, 178),
    (T_COLD, T_TITLE, COLD, COLD, -12, -12, 6, 6, 214, 206),
    (T_TITLE, _T[0], COLD, (0, -6, 0), -12, -10, 6, 6, 206, 165),
    (_T[0], _T[1], (0, -8, 0), (0, -8, 0), -10, 8, 6, 8, 165, 152),               # tumbling
    (_T[1], _T[2], (0, -2, 0), (0, 0, 0), 8, -8, 8, 6, 152, 165),                 # spin up
    (_T[2], _T[3], (-8, 0, 0), (-4, 0, 0), -8, 10, 6, 6, 132, 148),                # pinned to the wall
    (_T[3], _T[4], (16, 7, 0), (18, 10, 0), 18, 10, 6, 6, 86, 79),                # water out through the holes
    (_T[4], _T[5], (0, 0, 0), (0, 0, 0), 10, -12, 6, 6, 148, 185),                # more force
    (_T[5], T_UP + 1e-6, COLD, COLD, -12, -12, 6, 6, 185, 182),
    (T_UP, CARD[1], COLD, COLD, -12, -12, 6, 6, 198, 201),
    (CARD[1], DUR + 1e-6, COLD, COLD, -12, -12, 6, 6, 201, 185),                 # back to the cold open (loop)
]
LOG_SHOTS = ()


def shot_index(t):
    for i, sh in enumerate(SHOTS):
        if sh[0] <= t < sh[1]:
            return i
    return len(SHOTS) - 1


def camera_at(t):
    i = shot_index(t); t0, t1, A, B, y0, y1, p0, p1, d0, d1 = SHOTS[i]
    x = (t - t0) / (t1 - t0); u = ease(x) * 0.85 + 0.15 * x
    dist = d0 + (d1 - d0) * u
    a = np.array(A, float); b = np.array(B, float)
    tgt = a + (b - a) * u
    yaw = math.radians(y0 + (y1 - y0) * u); pit = math.radians(p0 + (p1 - p0) * u)
    pos = tgt + dist * np.array([math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit)])
    return Camera(pos, tgt, 40.0), yaw
