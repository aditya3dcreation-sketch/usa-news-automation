"""Mechanical keyboard switch (linear, MX style): model, timeline, mechanism state, cameras. Profile in XY (y up), extruded along z. Units mm."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, cylinder, extrude, annulus, circle, Camera

FPS = 30
SLOW = 1 / 50.0
T_COLD, T_TITLE = 1.4, 3.2
RAMP_DN, RAMP_UP = 0.8, 0.6
T1 = T_TITLE + RAMP_DN
STEP_D = [1.9] * 6        # REST, PRESS, CONTACT, BOTTOM, RELEASE, OPEN
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)
T_UP = T_STEPS[-1]
T_CARD0 = T_UP + RAMP_UP + 0.5
DUR = T_UP + RAMP_UP + 6.2
NFRAMES = int(round(DUR * FPS))
ACT, TRAVEL = 2.0, 4.0     # actuation point and total travel (mm)
F_PRESS = 8.0              # fast typing: presses per second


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
    if t < T_UP + RAMP_UP:
        return SLOW ** (1 - _sm((t - T_UP) / RAMP_UP))
    return 1.0


_TS = np.linspace(0, DUR, int(DUR * 6000) + 1)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


S1 = sim_time(T1)
STEP_SIM = STEP_D[0] * SLOW


def _fast(s):
    p = (s * F_PRESS) % 1.0
    if p < 0.35:
        return TRAVEL * _sm(p / 0.35)
    if p < 0.45:
        return TRAVEL
    if p < 0.90:
        return TRAVEL * (1 - _sm((p - 0.45) / 0.45))
    return 0.0


def travel(t, s):
    """key travel in mm"""
    if t < T1:
        a = 1.0 if t < T_TITLE else 1 - _sm((t - T_TITLE) / RAMP_DN)
        return a * _fast(s)
    if t < T_UP:
        u = (s - S1) / STEP_SIM
        if u < 1: return 0.0
        if u < 2: return 1.7 * _sm(u - 1)
        if u < 3: return 1.7 + 0.7 * _sm(u - 2)
        if u < 4: return 2.4 + 1.6 * _sm(u - 3)
        if u < 5: return 4.0 - 3.2 * _sm(u - 4)
        return 0.8 * (1 - _sm(u - 5))
    a = _sm((t - T_UP) / RAMP_UP)
    if t > DUR - 0.5:
        a *= 1 - _sm((t - (DUR - 0.5)) / 0.5)
    return a * _fast(s)


def closed(tr):
    return tr >= ACT - 1e-6


# ------------------------------------------------------------------ geometry
def build_static():
    out = []
    m = Mesh()
    m.add(box(-8, 8, -6.5, -5, -7, 7, 'dsteel'))                                   # floor
    m.add(box(-8, 8, -5, 5, -7, -6, 'case'))                                       # back wall
    m.add(box(-8, -7, -5, 5, -6, 7, 'case')); m.add(box(7, 8, -5, 5, -6, 7, 'case'))   # side walls
    out.append((m, 'housing'))
    pcb = Mesh()
    pcb.add(box(-12, 12, -8, -6.5, -11, 11, 'pcb'))
    pcb.add(box(-3.5, 3.5, -6.5, -5.4, -1, 1, 'gold'))                              # solder pad
    out.append((pcb, 'pcb'))
    lb = Mesh()                                                                    # fixed leaf B (with its contact pad)
    lb.add(extrude([(5.0, -5), (5.4, -5), (5.4, 1.2), (5.0, 1.2)], -1.5, 1.5, 'copper'))
    lb.add(box(4.6, 5.0, 0.6, 1.4, -1.0, 1.0, 'gold'))
    out.append((lb, 'leafB'))
    return out


def stem_mesh():
    m = Mesh()
    m.add(box(-2.2, 2.2, -0.5, 9.5, -2.2, 2.2, 'red'))
    ya = 1.6
    m.add(extrude([(2.2, ya), (3.0, ya), (3.8, ya + 1.6), (3.8, ya + 6.0), (2.2, ya + 6.0)], -1.2, 1.2, 'red'))   # wedge that pushes leaf A
    return m


def cap_mesh():
    m = Mesh()
    m.add(box(-8.5, 8.5, 9.5, 13.5, -8.5, 8.5, 'white'))
    m.add(box(-3, 3, 13.5, 13.8, -3, 3, 'white'))
    return m


def spring_mesh(tr):
    m = Mesh(); y0, y1 = -5.0, -0.5 - tr; n = 8
    for k in range(n):
        y = y0 + 0.15 + (y1 - y0 - 0.7) * k / (n - 1)
        m.add(annulus(circle(3.9, 16), circle(3.0, 16), y, y + 0.4, 'brass'))
    return m


def leafA_mesh(d, hot):
    m = Mesh()
    m.add(extrude([(3.4, -5), (3.8, -5), (3.8 + d, 1.2), (3.4 + d, 1.2)], -1.5, 1.5, 'copper'))
    m.add(box(3.8 + d, 4.2 + d, 0.6, 1.4, -1.0, 1.0, 'hot' if hot else 'gold'))
    return m


STATIC = [(Part(m, i + 1), n) for i, (m, n) in enumerate(build_static())]
P_STEM = Part(stem_mesh(), 20)
P_CAP = Part(cap_mesh(), 21)


def frame_parts(t, s):
    I3 = np.eye(3); Z = np.zeros(3)
    tr = travel(t, s)
    parts = [(p, I3, Z, None) for p, _ in STATIC]
    dy = np.array([0.0, -tr, 0.0])
    parts.append((P_STEM, I3, dy, None))
    parts.append((P_CAP, I3, dy, None))
    parts.append((Part(spring_mesh(tr), 22), I3, Z, None))
    d = min(max(0.5 * tr - 0.6, 0.0), 0.4)
    parts.append((Part(leafA_mesh(d, closed(tr)), 23), I3, Z, None))
    return parts


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


_T = T_STEPS
CARD = (T_UP + RAMP_UP, DUR - 1.6)
W0 = ((0, 3, 0), -25, 20, 62)
# (t0, t1, targetA, targetB, yaw0, yaw1, pitch0, pitch1, dist0, dist1)
SHOTS = [
    (0.0, T_COLD, (0, 3, 0), (0, 3, 0), -25, -25, 20, 20, 62, 56),
    (T_COLD, T_TITLE, (0, 3, 0), (0, 3, 0), -25, -25, 20, 20, 56, 60),
    (T_TITLE, _T[0], (0, 3, 0), (0, -1, 0), -25, -20, 20, 16, 60, 40),
    (_T[0], _T[1], (0, -2.5, 0), (0, -2.5, 0), -20, -10, 14, 12, 34, 28),            # REST: spring
    (_T[1], _T[2], (0, 1, 0), (0, 1, 0), 10, -5, 12, 10, 42, 36),                    # PRESS
    (_T[2], _T[3], (4.2, 0.8, 0), (4.2, 0.8, 0), 6, -4, 6, 4, 15, 11),               # CONTACT: leaves
    (_T[3], _T[4], (0, -2, 0), (0, -2, 0), -15, 8, 10, 12, 38, 34),                  # BOTTOM
    (_T[4], _T[5], (0, -1, 0), (0, -1, 0), 8, -12, 12, 14, 36, 40),                  # RELEASE
    (_T[5], T_UP + 1e-6, (3, 0.5, 0), (0, 3, 0), -12, -25, 8, 20, 22, 50),           # leaves open, pull back
    (T_UP, CARD[0], (0, 3, 0), (0, 3, 0), -25, -25, 20, 20, 50, 56),
    (CARD[0], CARD[1], (0, 3, 0), (0, 3, 0), -25, -25, 20, 20, 56, 60),
    (CARD[1], DUR + 1e-6, (0, 3, 0), (0, 3, 0), -25, -25, 20, 20, 60, 62),
]
LOG_SHOTS = (2, 5, 8)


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
