"""Bomb-disposal (EOD) suit wall, cross-section. Layers stack along +x, outside at x<0. Units cm (layers exaggerated)."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, Camera

FPS = 30
V0 = 600.0                                   # example fragment speed (m/s), illustrative
SUIT_KG = 35                                 # heavy EOD suits weigh roughly 30-40 kg
N_ARAMID = 8
COVER = (0.0, 2.0)
ARA = [(2.0 + 1.7 * j, 3.4 + 1.7 * j) for j in range(N_ARAMID)]
PLATE = (15.6, 18.6)
FOAM = (18.6, 22.6)
BODY = (22.6, 27.0)
X_STOP_TIP = 11.5                            # the fragment tip ends inside the 6th aramid layer
HALF = 0.9                                   # hole half-height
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
T_HIT = _T[0] + 1.0                          # fragment reaches the cover
T_STOP = _T[2] + 0.5                         # fragment stops
X_FAR = -40.0
X_END = X_STOP_TIP - 0.8                     # fragment centre when stopped (box half-size 0.8)


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def frag_state(t):
    """(centre x, speed m/s, pierced-progress s) of the fragment"""
    if t < T_TITLE:
        return X_END, 0.0, 1.0
    if t < T1:                                          # rewind: fly back out
        u = _sm((t - T_TITLE) / REWIND)
        return X_END + (X_FAR - X_END) * u, 0.0, 1.0 - u
    if t < T_HIT:
        u = (t - T1) / (T_HIT - T1)
        return X_FAR + (COVER[0] + 0.0 - X_FAR) * u, V0, 0.0
    if t < T_STOP:
        s = (t - T_HIT) / (T_STOP - T_HIT)
        x = 0.0 + (X_END - 0.0) * (1 - (1 - s) ** 2)    # speed falls linearly to zero
        return x, V0 * (1 - s), s
    return X_END, 0.0, 1.0


def pierced_count(t):
    x, v, s = frag_state(t)
    n = 0
    if x - 0.8 > COVER[1] - 0.5 or (x + 0.8) > COVER[1]:
        n = 1 if (x + 0.8) > COVER[1] else 0
    return sum(1 for a in ARA if x + 0.8 > a[1]) + (1 if x + 0.8 > COVER[1] else 0) - (1 if x + 0.8 > COVER[1] else 0)


def layers_pierced(t):
    x, v, s = frag_state(t)
    return sum(1 for a in ARA if x + 0.8 > a[1])


# ------------------------------------------------------------------ blast wave (step 3)
T_WAVE0, T_WAVE1 = _T[3] + 0.1, _T[4] - 0.1


def wave_x(t):
    if not (T_WAVE0 <= t < T_WAVE1):
        return None
    return -30.0 + (FOAM[1] - (-30.0)) * (t - T_WAVE0) / (T_WAVE1 - T_WAVE0)


def pressure_left(t):
    """illustrative % of the blast pressure still left at the wave position"""
    x = wave_x(t)
    if x is None:
        return None
    if x < 0:
        return 100.0
    return max(12.0, 100.0 - 88.0 * min(1.0, x / FOAM[1]))


# ------------------------------------------------------------------ geometry
Y0, Y1, ZB, ZF = -9.0, 9.0, -6.0, 0.0


def slab(x0, x1, mat, pid, hole=False, bulge=0.0, x_front=0.0):
    m = Mesh()
    if not hole:
        m.add(box(x0, x1, Y0, Y1, ZB, ZF, mat))
    else:
        m.add(box(x0, x1, HALF, Y1, ZB, ZF, mat)); m.add(box(x0, x1, Y0, -HALF, ZB, ZF, mat))
        if bulge > 0.0:
            m.add(box(x0 + bulge, x1 + bulge, -HALF, HALF, ZB, ZF, mat))
    return Part(m, pid)


def frame_parts(t):
    I3 = np.eye(3); Z = np.zeros(3)
    x, v, s = frag_state(t)
    tip = x + 0.8
    parts = []
    # cover
    parts.append((slab(COVER[0], COVER[1], 'dsteel', 1, hole=tip > COVER[1] - 0.2), I3, Z, None))
    for j, (a0, a1) in enumerate(ARA):
        mat = 'gold' if j % 2 == 0 else 'brass'
        if tip > a1:
            parts.append((slab(a0, a1, mat, 2 + j, hole=True), I3, Z, None))
        elif tip > a0 + 0.2:
            parts.append((slab(a0, a1, mat, 2 + j, hole=True, bulge=min(0.9, tip - a0 - 0.2)), I3, Z, None))
        else:
            parts.append((slab(a0, a1, mat, 2 + j), I3, Z, None))
    parts.append((slab(PLATE[0], PLATE[1], 'steel', 12), I3, Z, None))
    # foam is squashed while the wave passes
    xw = wave_x(t)
    sq = 0.0
    if xw is not None and xw > PLATE[0]:
        sq = 0.35 * math.sin(math.pi * min(1.0, (xw - PLATE[0]) / (FOAM[1] - PLATE[0] + 4.0)))
    parts.append((Part(box(FOAM[0], FOAM[1] - 4.0 * sq, Y0, Y1, ZB, ZF, 'white'), 13), I3, Z, None))
    parts.append((Part(box(BODY[0], BODY[1], Y0, Y1, ZB, ZF, 'copper'), 14), I3, Z, None))
    # fragment
    if t < T_TITLE or t >= T1 - 0.0 or True:
        if X_FAR < x:
            parts.append((Part(box(x - 0.8, x + 0.8, -0.8, 0.8, -1.0, 1.0, 'red'), 15), I3, Z, None))
    if xw is not None:
        a = pressure_left(t)
        mat = 'hot' if a > 60 else ('red' if a > 30 else 'copper')
        parts.append((Part(box(xw - 1.2, xw + 1.2, Y0 - 1.0, Y1 + 1.0, 0.2, 2.2, mat), 16), I3, Z, None))
    return parts


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


MID = (13.0, 0.0, 0.0)
SHOTS = [
    (0.0, T_COLD, (9.0, 0, 0), (9.0, 0, 0), -16, -16, 4, 4, 52, 48),
    (T_COLD, T_TITLE, (6.0, 0, 0), (6.0, 0, 0), -16, -16, 4, 4, 80, 76),
    (T_TITLE, _T[0], (0, 0, 0), (-8, 0, 0), -16, -10, 4, 4, 76, 55),
    (_T[0], _T[1], (-6, 0, 0), (4, 0, 0), -10, -6, 4, 4, 55, 40),                 # fragment arrives
    (_T[1], _T[2], (6, 0, 0), (9, 0, 0), -6, -10, 4, 4, 40, 36),                  # tearing through layers
    (_T[2], _T[3], (9, 0, 0), (12, 0, 0), -10, -14, 4, 4, 36, 42),                # stopped
    (_T[3], _T[4], (2, 0, 0), (14, 0, 0), -14, -14, 4, 4, 70, 62),                # blast wave and foam
    (_T[4], _T[5], MID, MID, -14, -10, 4, 4, 62, 52),                             # plate
    (_T[5], T_UP + 1e-6, (6, 0, 0), MID, -10, -16, 4, 4, 52, 76),                 # all of it adds up
    (T_UP, CARD[1], (6, 0, 0), (6, 0, 0), -16, -16, 4, 4, 80, 82),
    (CARD[1], DUR + 1e-6, (6, 0, 0), (9, 0, 0), -16, -16, 4, 4, 82, 52),          # back to the cold open (loop)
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
