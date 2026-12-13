"""Hydraulic jack: model, timeline, mechanism state, cameras. Profile in XY (y up), extruded along z. Units ~ cm."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, cylinder, Camera

FPS = 30
SMALL_W, BIG_W = 2.0, 8.0
RATIO = (BIG_W / SMALL_W) ** 2          # piston diameters 4x -> areas 16x -> force 16x
PUSH_KG = 50
LIFT_KG = PUSH_KG * RATIO               # 800 kg (friction ignored)
STROKE = 6.0
SLOW = 1 / 5.0
FF = 3.0
T_COLD, T_TITLE = 1.4, 3.2
RAMP_DN, RAMP_UP, RAMP_BACK = 0.8, 0.6, 0.5
T1 = T_TITLE + RAMP_DN
STEP_D = [1.9] * 6
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)
T_UP = T_STEPS[-1]
T_FF0 = T_UP + RAMP_UP
T_FF_END = T_FF0 + 3.4
T_CARD0 = T_FF_END + 0.5
DUR = T_FF_END + RAMP_BACK + 4.7
CARD = (T_FF_END + 0.3, DUR - 1.7)
T_RESET0 = DUR - 1.3
NFRAMES = int(round(DUR * FPS))


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def speed(t):
    if t < T_TITLE:
        return 1.0
    if t < T1:
        return 10 ** (math.log10(SLOW) * _sm((t - T_TITLE) / RAMP_DN))
    if t < T_UP:
        return SLOW
    if t < T_FF0:
        return SLOW * (FF / SLOW) ** _sm((t - T_UP) / RAMP_UP)
    if t < T_FF_END:
        return FF
    if t < T_FF_END + RAMP_BACK:
        return FF ** (1 - _sm((t - T_FF_END) / RAMP_BACK))
    return 1.0


_TS = np.linspace(0, DUR, int(DUR * 6000) + 1)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


S1 = sim_time(T1)
_n_pre = max(1, round(S1 / 0.76))
P = S1 / _n_pre                          # stroke period (s); the slow-motion starts exactly at the start of a downstroke


def phase(s):
    n = math.floor(s / P)
    return n, (s / P) - n


def piston_q(p):
    """small piston bottom height"""
    if p < 0.35: return 9.0 - STROKE * _sm(p / 0.35)
    if p < 0.45: return 3.0
    if p < 0.80: return 3.0 + STROKE * _sm((p - 0.45) / 0.35)
    return 9.0


def down_frac(p):
    return _sm(p / 0.35) if p < 0.35 else 1.0


def state(t, s):
    """(q small piston, pb big piston, strokes done, phase p, flow 'down'/'up'/None)"""
    n, p = phase(s)
    q = piston_q(p)
    pb = 0.2 + (STROKE / RATIO) * (n + down_frac(p))
    done = n + (1 if p >= 0.35 else 0)
    if t >= T_RESET0:                                   # release valve opens: everything returns to the start state (loop)
        a = _sm((t - T_RESET0) / 1.0)
        q = q + (9.0 - q) * a
        pb = pb + (0.2 - pb) * a
        flow = None
    else:
        flow = 'down' if p < 0.35 else ('up' if 0.45 <= p < 0.80 else None)
    return q, pb, done, p, flow


# ------------------------------------------------------------------ geometry
XS0, XS1 = -6.0, -4.0                   # small cylinder bore
XB0, XB1 = 4.0, 12.0                    # big cylinder bore
XT0, XT1 = -12.0, -8.0                  # tank
HB, HS = 9.0, 10.0                      # bore heights
ROD_B = (7.4, 8.6)
Z = 2.9
ROD_LEN = 13.0


def build_static():
    out = []
    m = Mesh()
    m.add(box(-15, 16, -3.6, -2.2, -3.4, 3.4, 'chip'))                                   # base
    m.add(box(-8, 12.8, -2.2, -2.0, -Z - 0.3, Z + 0.3, 'dsteel'))                       # channel floor
    m.add(box(XB0 - 0.8, XB0, 0, HB, -Z - 0.3, Z + 0.3, 'case'))                        # big cylinder walls
    m.add(box(XB1, XB1 + 0.8, 0, HB, -Z - 0.3, Z + 0.3, 'case'))
    m.add(box(XB0 - 0.8, ROD_B[0], HB, HB + 0.8, -Z - 0.3, Z + 0.3, 'case'))            # cap with rod hole
    m.add(box(ROD_B[1], XB1 + 0.8, HB, HB + 0.8, -Z - 0.3, Z + 0.3, 'case'))
    m.add(box(XS0 - 1.0, XS0, 0, HS, -Z - 0.3, Z + 0.3, 'case'))                        # small cylinder walls
    m.add(box(XS1, XS1 + 1.0, 0, HS, -Z - 0.3, Z + 0.3, 'case'))
    m.add(box(XS0 - 1.0, XS1 + 1.0, HS, HS + 0.8, -Z - 0.3, Z + 0.3, 'case'))
    m.add(box(XS0 - 1.0, -4.0 - 0.0, -0.4, 0.0, -Z - 0.3, Z + 0.3, 'dsteel'))
    m.add(box(XS1, XB0 - 0.8, 0.0, 0.3, -Z - 0.3, Z + 0.3, 'case'))                      # channel roof between the cylinders
    m.add(box(XT0 - 0.8, XT0, -2.0, 7.0, -Z - 0.3, Z + 0.3, 'case'))                    # tank walls
    m.add(box(XT1, XT1 + 0.6, 0.0, 7.0, -Z - 0.3, Z + 0.3, 'case'))
    m.add(box(-8, XS0 - 1.0, 0.0, 0.3, -Z - 0.3, Z + 0.3, 'case'))
    out.append((m, 'body'))
    seats = Mesh()
    for xv, w in ((-7.4, 0.3), (-2.0, 0.3)):                                              # valve seats (flow gap in the middle)
        seats.add(box(xv, xv + w, -2.0, -1.35, -Z, Z, 'dsteel')); seats.add(box(xv, xv + w, -0.65, 0.0, -Z, Z, 'dsteel'))
    out.append((seats, 'seats'))
    return out


STATIC = [(Part(m, i + 1), n) for i, (m, n) in enumerate(build_static())]
BALL = 0.5
V1_X = (-1.4, -0.2)       # closed / open ball centre
V2_X = (-6.8, -5.9)


def frame_parts(t, s):
    I3 = np.eye(3); Zv = np.zeros(3)
    q, pb, done, p, flow = state(t, s)
    parts = [(pp, I3, Zv, None) for pp, _ in STATIC]
    oil = 'copper'
    def oilbox(x0, x1, y0, y1, pid):
        return (Part(box(x0, x1, y0, y1, -Z + 0.2, Z - 0.2, oil), pid), I3, Zv, None)
    parts.append(oilbox(XB0, XB1, 0.0, pb, 10))                                           # oil in the big bore
    parts.append(oilbox(XS0, XS1, 0.0, q, 11))                                            # oil in the small bore
    parts.append(oilbox(-8.0, XB1, -2.0, 0.0, 12))                                        # oil in the channel
    tank_h = max(2.6, 5.2 - 0.05 * (STROKE * (done)) / 1.0 * 0.4)
    parts.append(oilbox(XT0, XT1, -2.0, tank_h, 13))                                      # oil in the tank
    # pistons, rods, hand, load
    big = Mesh()
    big.add(box(XB0 + 0.1, XB1 - 0.1, 0.0, 1.2, -Z + 0.3, Z - 0.3, 'steel'))
    big.add(box(ROD_B[0], ROD_B[1], 1.2, ROD_LEN, -1.0, 1.0, 'steel'))
    big.add(box(XB0 - 0.4, XB1 + 0.4, ROD_LEN, ROD_LEN + 0.6, -Z, Z, 'case'))
    big.add(box(XB0 + 1.0, XB1 - 1.0, ROD_LEN + 0.6, ROD_LEN + 3.8, -2.2, 2.2, 'blue'))
    big.add(box(XB0 + 1.6, XB1 - 1.6, ROD_LEN + 3.8, ROD_LEN + 4.3, -1.6, 1.6, 'steel'))
    parts.append((Part(big, 20), I3, np.array([0, pb, 0.0]), None))
    sm_ = Mesh()
    sm_.add(box(XS0 + 0.1, XS1 - 0.1, 0.0, 1.0, -Z + 0.5, Z - 0.5, 'steel'))
    sm_.add(box(-5.3, -4.7, 1.0, 6.2, -0.6, 0.6, 'steel'))
    sm_.add(box(-6.6, -3.4, 6.2, 7.4, -1.6, 1.6, 'tooth'))                               # the hand
    parts.append((Part(sm_, 21), I3, np.array([0, q, 0.0]), None))
    # check valves (balls): flow gives open/closed
    v1_open = flow == 'down'; v2_open = flow == 'up'
    for k, (xs, op, pid) in enumerate(((V1_X, v1_open, 30), (V2_X, v2_open, 31))):
        x = xs[1] if op else xs[0]
        b = Mesh(); b.add(cylinder(BALL, -0.6, 0.6, 'hot' if op else 'red', n=12, cx=x, cy=-1.0))
        parts.append((Part(b, pid), I3, Zv, None))
    return parts


# oil droplets move along the flow path (down: small bore -> channel -> big bore; up: tank -> channel -> small bore)
PATH_A = [(-5.0, 1.5), (-5.0, -1.0), (8.0, -1.0), (8.0, 1.8)]
PATH_B = [(-10.0, 2.0), (-10.0, -1.0), (-5.0, -1.0), (-5.0, 1.5)]


def _on_path(path, u):
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path[:-1], path[1:])]
    d = (u % 1.0) * sum(seg)
    for (a, b), l in zip(zip(path[:-1], path[1:]), seg):
        if d <= l:
            f = d / l
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        d -= l
    return path[-1]


_rng = np.random.default_rng(31)
DROP_U = _rng.uniform(0, 1, 14)


def droplets(t, s):
    q, pb, done, p, flow = state(t, s)
    if flow is None:
        return None
    n, _ = phase(s)
    path = PATH_A if flow == 'down' else PATH_B
    prog = (p / 0.35) if flow == 'down' else ((p - 0.45) / 0.35)
    pts = []
    for u0 in DROP_U:
        x, y = _on_path(path, u0 * 0.3 + 0.7 * prog)
        pts.append((x, y, Z - 0.1))
    return np.array(pts)


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


_T = T_STEPS
WIDE = (0.5, 10.0, 0.0)
# (t0, t1, targetA, targetB, yaw0, yaw1, pitch0, pitch1, dist0, dist1)
SHOTS = [
    (0.0, T_COLD, WIDE, WIDE, -15, -15, 6, 6, 70, 68),
    (T_COLD, T_TITLE, WIDE, WIDE, -15, -15, 6, 6, 68, 70),
    (T_TITLE, _T[0], WIDE, (-1, 4, 0), -15, -10, 6, 8, 70, 30),
    (_T[0], _T[1], (-1, 4, 0), (-1, 4, 0), -10, -5, 8, 8, 30, 28),                  # push: oil goes right
    (_T[1], _T[2], (-2, 1, 0), (-2, 1, 0), 0, -8, 6, 8, 26, 22),                  # pull: valve traps the load
    (_T[2], _T[3], (6, 5, 0), (6, 7, 0), -12, 8, 8, 6, 38, 34),                     # push again: big piston creeps up
    (_T[3], _T[4], (-6, 2, 0), (-6, 2, 0), 8, -6, 8, 8, 28, 24),                    # pull: oil from the tank
    (_T[4], _T[5], WIDE, WIDE, -10, -15, 6, 6, 66, 64),                             # 4x width = 16x area
    (_T[5], T_UP + 1e-6, (8, 18, 0), WIDE, -15, -15, 6, 6, 28, 66),                 # the load
    (T_UP, T_FF_END, WIDE, WIDE, -15, -15, 6, 6, 68, 68),                           # fast-forward
    (T_FF_END, CARD[1], WIDE, WIDE, -15, -15, 6, 6, 68, 70),
    (CARD[1], DUR + 1e-6, WIDE, WIDE, -15, -15, 6, 6, 70, 70),
]
LOG_SHOTS = (2, 8)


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
