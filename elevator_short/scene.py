"""Elevator overspeed safety (brake failure -> governor trips -> safety wedges grip the guide rails). Profile in XY (y up), z toward camera. Units: metres."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, cylinder, extrude, annulus, circle, Camera, rotz

FPS = 30
G = 9.81
T_COLD, T_TITLE = 1.4, 3.2
RAMP_DN, RAMP_UP = 0.8, 0.6
T1 = T_TITLE + RAMP_DN
# sim-time length of each of the 6 steps (s); each step lasts 1.9 s of video -> speed = sim/1.9
SD = [0.06, 0.04, 0.12, 0.12, 0.12, 0.10]
STEP_D = [1.9] * 6
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)
T_UP = T_STEPS[-1]
CARD = (T_UP + RAMP_UP, 0.0)
T_CARD0 = T_UP + RAMP_UP + 0.5
DUR = T_UP + RAMP_UP + 6.2
CARD = (T_UP + RAMP_UP, DUR - 1.6)
NFRAMES = int(round(DUR * FPS))

# ---- physics of the run-away (numbers are typical, simplified)
V0 = 1.0                  # rated speed, m/s
A_RUN = 0.35 * G          # unbalanced load accelerates the car once the brake fails
V_TRIP = 1.2              # governor trips (about 120 % of rated speed)
DELAY = 0.04              # governor rope -> safety gear engages (s)
A_DEC = 0.5 * G           # progressive safety gear: average deceleration
TAU_TRIP = (V_TRIP - V0) / A_RUN
TAU_E = TAU_TRIP + DELAY
V_E = V0 + A_RUN * TAU_E
TAU_S = TAU_E + V_E / A_DEC
DIST_E = V0 * TAU_E + 0.5 * A_RUN * TAU_E ** 2
DIST_S = DIST_E + V_E ** 2 / (2 * A_DEC)


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


SPD = [d / 1.9 for d in SD]


def speed(t):
    if t < T_TITLE:
        return 1.0
    if t < T1:
        return 10 ** (math.log10(SPD[0]) * _sm((t - T_TITLE) / RAMP_DN))
    if t < T_UP:
        return SPD[min(int((t - T1) / 1.9), 5)]
    if t < T_UP + RAMP_UP:
        return SPD[5] ** (1 - _sm((t - T_UP) / RAMP_UP))
    return 1.0


_TS = np.linspace(0, DUR, int(DUR * 6000) + 1)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


S_F = sim_time(T1)                 # the brake fails here
Y_F = 3.0
Y0 = Y_F + V0 * S_F                # start height so that the car is at Y_F when the brake fails
T_RISE0 = CARD[0] + 0.2            # after the card appears the car is reset to its start height
T_RISE1 = DUR - 0.3


def car_state(t, s):
    """(y of the car floor, speed m/s downward, tau since failure or None)"""
    if t >= T_RISE0:
        y_stop = Y_F - DIST_S
        return y_stop + (Y0 - y_stop) * _sm((t - T_RISE0) / (T_RISE1 - T_RISE0)), 0.0, None
    if s < S_F:
        return Y0 - V0 * s, V0, None
    tau = s - S_F
    if tau < TAU_E:
        return Y_F - V0 * tau - 0.5 * A_RUN * tau ** 2, V0 + A_RUN * tau, tau
    if tau < TAU_S:
        u = tau - TAU_E
        return Y_F - DIST_E - V_E * u + 0.5 * A_DEC * u ** 2, V_E - A_DEC * u, tau
    return Y_F - DIST_S, 0.0, tau


def tripped(tau):
    return tau is not None and tau >= TAU_TRIP


def engaged(t, tau):
    return tau is not None and tau >= TAU_E and t < T_RISE0


# ------------------------------------------------------------------ geometry
XS, YS, RS = 1.6, 11.5, 1.6        # sheave centre and radius
X_CW, CW0, CW_H = 3.2, 1.0, 1.8
X_GOV, Y_GOV, R_GOV = -2.9, 11.0, 0.6
Y_PIT = -1.0
CAR_H = 2.6


def build_static():
    out = []
    m = Mesh()
    m.add(box(-5, 6, -2.2, 13.5, -2.7, -2.5, 'chip'))                          # shaft back wall
    for yy in (0, 3, 6, 9, 12):                                                 # floor marks (show the motion)
        m.add(box(-5, 6, yy - 0.04, yy + 0.04, -2.5, -2.4, 'case'))
    m.add(box(-5, 6, -2.4, -2.2, -2.7, 0.8, 'dsteel'))                         # pit floor
    out.append((m, 'shaft'))
    r = Mesh()
    r.add(box(-1.4, -1.3, -2.2, 13.0, -0.25, 0.25, 'steel')); r.add(box(1.3, 1.4, -2.2, 13.0, -0.25, 0.25, 'steel'))
    out.append((r, 'rails'))
    mach = Mesh()                                                              # drive machine behind the sheave
    mach.add(box(XS - 1.0, XS + 1.0, YS - 0.8, YS + 0.8, -1.7, -0.6, 'copper'))
    mach.add(cylinder(0.5, -1.9, -1.7, 'dsteel', n=14, cx=XS, cy=YS))
    out.append((mach, 'machine'))
    pit = Mesh()
    pit.add(cylinder(0.6, -0.15, 0.15, 'dsteel', n=16, cx=X_GOV, cy=Y_PIT))   # governor rope tension pulley
    out.append((pit, 'pit'))
    return out


def car_mesh():
    m = Mesh()
    m.add(box(-1.1, 1.1, 0.0, 0.15, -0.8, 0.8, 'dsteel'))
    m.add(box(-1.1, 1.1, 0.15, 2.6, -0.8, -0.7, 'case'))
    m.add(box(-1.1, -1.0, 0.15, 2.6, -0.8, 0.8, 'case')); m.add(box(1.0, 1.1, 0.15, 2.6, -0.8, 0.8, 'case'))
    m.add(box(-1.1, 1.1, 2.5, 2.6, -0.8, 0.8, 'case'))
    m.add(box(-0.3, 0.3, 0.15, 1.25, -0.2, 0.2, 'blue'))                       # passenger
    m.add(box(-0.22, 0.22, 1.25, 1.7, -0.2, 0.2, 'tooth'))
    m.add(box(-2.3, -1.1, 1.2, 1.35, -0.1, 0.1, 'steel'))                      # arm that the governor rope pulls
    return m


def cw_mesh():
    m = Mesh()
    m.add(box(-0.5, 0.5, 0.0, CW_H, -0.6, 0.6, 'dsteel'))
    for k in range(6):
        m.add(box(-0.5, 0.5, 0.1 + k * 0.29, 0.2 + k * 0.29, 0.6, 0.65, 'steel'))
    return m


def sheave_mesh(r0, r1, n=28):
    m = Mesh()
    m.add(annulus(circle(r1, n), circle(r0, n), -0.4, 0.4, 'steel'))
    for k in range(4):
        a = math.pi * k / 4
        c, s = math.cos(a), math.sin(a)
        for sgn in (1, -1):
            pts = [(0, -0.09), (r0, -0.09), (r0, 0.09), (0, 0.09)]
            P = [(sgn * (x * c - y * s), sgn * (x * s + y * c)) for x, y in pts]
            m.add(extrude(P if sgn == 1 else P[::-1], -0.12, 0.12, 'gold'))
    m.add(cylinder(0.3, -0.5, 0.5, 'gold', n=12))
    return m


def gov_mesh(rb):
    m = Mesh()
    m.add(annulus(circle(R_GOV, 20), circle(R_GOV - 0.12, 20), -0.15, 0.15, 'steel'))
    m.add(box(-R_GOV, R_GOV, -0.04, 0.04, -0.1, 0.1, 'gold'))
    for sgn in (1, -1):
        m.add(cylinder(0.13, -0.2, 0.2, 'red', n=8, cx=sgn * rb, cy=0.0))
    m.add(cylinder(0.12, -0.25, 0.25, 'gold', n=8))
    return m


STATIC = [(Part(m, i + 1), n) for i, (m, n) in enumerate(build_static())]
P_CAR = Part(car_mesh(), 20)
P_CW = Part(cw_mesh(), 21)
P_SHEAVE = Part(sheave_mesh(1.3, RS), 22)
P_PIT = Part(sheave_mesh(0.3, 0.6, 14), 23)


def rope(x, y0, y1, z, pid, mat='dsteel'):
    return Part(box(x - 0.04, x + 0.04, min(y0, y1), max(y0, y1), z - 0.04, z + 0.04, mat), pid)


def frame_parts(t, s):
    I3 = np.eye(3); Z = np.zeros(3)
    y, v, tau = car_state(t, s)
    parts = [(p, I3, Z, None) for p, _ in STATIC]
    parts.append((P_CAR, I3, np.array([0, y, 0.0]), None))
    ycw = CW0 + (Y0 - y)
    parts.append((P_CW, I3, np.array([X_CW - 0.0, ycw, 0.0]), None))
    ang = (ycw - CW0) / RS
    parts.append((P_SHEAVE, rotz(ang), np.array([XS, YS, 0.0]), None))
    for k, zz in enumerate((-0.25, 0.25)):                                         # hoist ropes
        parts.append((rope(0.0, y + CAR_H, YS, zz, 30 + k), I3, Z, None))
        parts.append((rope(2 * XS, ycw + CW_H, YS, zz, 32 + k), I3, Z, None))
    # governor: wheel turns with the car (rope), until it trips and clamps the rope
    if tau is None or not tripped(tau):
        gdist = (Y0 - y) if tau is None else (Y_F - y) + (Y0 - Y_F)
    else:
        yt = Y_F - (V0 * TAU_TRIP + 0.5 * A_RUN * TAU_TRIP ** 2)
        gdist = Y0 - yt
    gang = gdist / R_GOV
    rb = 0.25 + 0.2 * min(v / V_TRIP, 1.0) if not tripped(tau) else 0.5
    parts.append((Part(gov_mesh(rb), 40), rotz(-gang), np.array([X_GOV, Y_GOV, 0.0]), None))
    parts.append((P_PIT, rotz(-gang * R_GOV / 0.6), np.array([X_GOV, Y_PIT, 0.0]), None))
    ytop = y + 1.35                                                                 # governor rope (right strand follows the car arm)
    parts.append((rope(X_GOV + R_GOV, ytop, Y_GOV, 0.0, 41), I3, Z, None))
    parts.append((rope(X_GOV - R_GOV, Y_PIT, Y_GOV, 0.0, 42), I3, Z, None))
    parts.append((Part(box(X_GOV + R_GOV - 0.05, X_GOV + R_GOV + 0.05, ytop - 0.05, ytop + 0.05, -0.12, 0.12, 'steel'), 43), I3, Z, None))
    lamp = Part(cylinder(0.22, -0.2, 0.2, 'ledon' if tripped(tau) and t < T_RISE0 else 'ledoff', n=10, cx=X_GOV, cy=Y_GOV + 1.1), 44)
    parts.append((lamp, I3, Z, None))
    # safety gear wedges
    eng = engaged(t, tau)
    for sgn in (-1, 1):
        w = Mesh()
        w.add(box(sgn * 1.12 - 0.07, sgn * 1.12 + 0.07, 0.0, 0.7, -0.35, 0.35, 'hot' if eng else 'red'))
        off = np.array([sgn * 0.075 if eng else 0.0, y + (0.12 if eng else 0.0), 0.0])
        parts.append((Part(w, 50 + (sgn + 1)), I3, off, None))
    return parts


def sparks(t, s, seed):
    y, v, tau = car_state(t, s)
    if tau is None or not (TAU_E <= tau < TAU_S + 0.04) or t >= T_RISE0:
        return None
    r = np.random.default_rng(seed)
    n = 22
    side = r.choice([-1, 1], n)
    P = np.stack([side * (1.3 + r.uniform(0, 0.5, n)), y + 0.2 - r.uniform(0, 0.9, n), r.uniform(-0.3, 0.3, n)], 1)
    return P, r.integers(0, 3, n)


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


_T = T_STEPS


def _tgt(spec, t):
    s = sim_time(t); y = car_state(t, s)[0]
    if spec == 'car':
        return np.array([0.0, y + 1.3, 0.0])
    if spec == 'wedge':
        return np.array([-1.1, y + 0.3, 0.0])
    return np.array(spec, float)


# (t0, t1, targetA, targetB, yaw0, yaw1, pitch0, pitch1, dist0, dist1)
SHOTS = [
    (0.0, T_COLD, (1, 6.3, 0), (1, 6.3, 0), -22, -22, 10, 10, 25, 23),
    (T_COLD, T_TITLE, (1, 6.3, 0), (1, 6.3, 0), -22, -22, 10, 10, 23, 25),
    (T_TITLE, _T[0], (1, 6.3, 0), 'car', -22, -15, 10, 8, 25, 10),
    (_T[0], _T[1], 'car', 'car', -15, 10, 8, 6, 10, 9),                          # brake fails, car speeds up
    (_T[1], _T[2], (-2.9, 10.5, 0), (-2.9, 10.5, 0), 10, 0, 8, 6, 7, 5),         # governor trips
    (_T[2], _T[3], 'wedge', 'wedge', -35, -25, 8, 6, 5.5, 4.5),                  # wedges bite the rail
    (_T[3], _T[4], 'wedge', 'car', -25, 8, 6, 8, 4.5, 10),                       # squeeze, sparks
    (_T[4], _T[5], 'car', 'car', 8, -8, 8, 10, 10, 13),                           # stops
    (_T[5], T_UP + 1e-6, 'car', (1, 6.3, 0), -8, -22, 10, 10, 13, 24),
    (T_UP, CARD[0], (1, 6.3, 0), (1, 6.3, 0), -22, -22, 10, 10, 24, 25),
    (CARD[0], CARD[1], (1, 6.3, 0), (1, 6.3, 0), -22, -22, 10, 10, 25, 25),
    (CARD[1], DUR + 1e-6, (1, 6.3, 0), (1, 6.3, 0), -22, -22, 10, 10, 25, 25),
]
LOG_SHOTS = (2,)


def shot_index(t):
    for i, sh in enumerate(SHOTS):
        if sh[0] <= t < sh[1]:
            return i
    return len(SHOTS) - 1


def camera_at(t):
    i = shot_index(t); t0, t1, A, B, y0, y1, p0, p1, d0, d1 = SHOTS[i]
    x = (t - t0) / (t1 - t0); u = ease(x) * 0.85 + 0.15 * x
    dist = d0 * (d1 / d0) ** u if i in LOG_SHOTS else d0 + (d1 - d0) * u
    a = _tgt(A, t); b = _tgt(B, t)
    tgt = a + (b - a) * u
    yaw = math.radians(y0 + (y1 - y0) * u); pit = math.radians(p0 + (p1 - p0) * u)
    pos = tgt + dist * np.array([math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit)])
    return Camera(pos, tgt, 40.0), yaw
