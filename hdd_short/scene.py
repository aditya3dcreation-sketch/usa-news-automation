"""Hard disk drive (3.5in, 7,200 RPM): model, timeline, mechanism state, cameras. Platter lies in the XY plane. Units ~ mm."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, cylinder, extrude, annulus, circle, Camera, rotz

FPS = 30
RPM = 7200.0
REV_S = RPM / 60.0                 # 120 revolutions per second
SLOW = 1 / 200.0
T_COLD, T_TITLE = 1.4, 3.2
RAMP_DN, RAMP_UP = 0.8, 0.6
T1 = T_TITLE + RAMP_DN
STEP_D = [1.9] * 6                 # SPIN, MAGNETS, ARM, FLY, READ, 1/0
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)
T_UP = T_STEPS[-1]
T_CARD0 = T_UP + RAMP_UP + 0.5
DUR = T_UP + RAMP_UP + 6.2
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
    if t < T_UP + RAMP_UP:
        return SLOW ** (1 - _sm((t - T_UP) / RAMP_UP))
    return 1.0


_TS = np.linspace(0, DUR, int(DUR * 6000) + 1)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


def platter_angle(s):
    return 2 * math.pi * REV_S * s


# ------------------------------------------------------------------ layout
R_OUT, R_IN = 47.5, 12.5
RING_A, RING_B = 22.0, 40.0
N_BITS = 36
PIV = np.array([10.0, -68.0])
L_ARM = 75.0
_D = float(np.linalg.norm(PIV))
_BASE = math.atan2(-PIV[1], -PIV[0])        # direction pivot -> platter centre


def arm_angle(r):
    """arm direction (rad) so that the head tip sits at radius r from the platter centre"""
    c = (_D ** 2 + L_ARM ** 2 - r ** 2) / (2 * _D * L_ARM)
    return _BASE - math.acos(min(1.0, max(-1.0, c)))


_RKF = [(0.0, RING_A), (T_STEPS[2] + 0.1, RING_A), (T_STEPS[2] + 1.5, RING_B), (DUR - 2.4, RING_B), (DUR - 1.0, RING_A), (DUR + 1, RING_A)]


def head_radius(t):
    for (t0, r0), (t1, r1) in zip(_RKF[:-1], _RKF[1:]):
        if t0 <= t < t1:
            return r0 + (r1 - r0) * _sm((t - t0) / (t1 - t0))
    return _RKF[-1][1]


def head_pos(t):
    th = arm_angle(head_radius(t))
    return PIV + L_ARM * np.array([math.cos(th), math.sin(th)])


_rng = np.random.default_rng(12)
BITS = {RING_A: _rng.integers(0, 2, N_BITS), RING_B: _rng.integers(0, 2, N_BITS)}


def head_speed_kmh(t):
    return 2 * math.pi * REV_S * head_radius(t) / 1000.0 * 3.6


def bit_under_head(t, s):
    """(ring radius, bit index, polarity) currently under the head."""
    r = head_radius(t)
    ring = RING_A if abs(r - RING_A) < abs(r - RING_B) else RING_B
    hp = head_pos(t); a = math.atan2(hp[1], hp[0])
    dl = 2 * math.pi / N_BITS
    k = int(math.floor(((a - platter_angle(s)) % (2 * math.pi)) / dl)) % N_BITS
    return ring, k, int(BITS[ring][k])


# ------------------------------------------------------------------ geometry
def _sector(r0, r1, a0, a1, z0, z1, mat, n=3):
    pts = [(r1 * math.cos(a0 + (a1 - a0) * i / n), r1 * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    pts += [(r0 * math.cos(a1 - (a1 - a0) * i / n), r0 * math.sin(a1 - (a1 - a0) * i / n)) for i in range(n + 1)]
    return extrude(pts, z0, z1, mat)


def _bar(x0, y0, x1, y1, w, z0, z1, mat):
    d = np.array([x1 - x0, y1 - y0], float); L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]]) * w / 2
    a = np.array([x0, y0]); b = np.array([x1, y1])
    return extrude([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], z0, z1, mat)


def build_static():
    out = []
    out.append((box(-62, 62, -104, 60, -3.2, -1.4, 'chip'), 'base'))
    pl = Mesh()
    pl.add(annulus(circle(R_OUT, 72), circle(R_IN, 72), 0.0, 0.5, 'steel'))
    out.append((pl, 'platter_dead'))
    low = Mesh()
    low.add(annulus(circle(R_OUT, 72), circle(R_IN, 72), -6.0, -5.5, 'steel'))
    low.add(cylinder(11.0, -6.0, 0.0, 'dsteel', n=24))
    out.append((low, 'platter2'))
    hub = Mesh()
    hub.add(cylinder(10.5, -3.2, 1.6, 'brass', n=24)); hub.add(cylinder(4.5, 1.6, 2.2, 'gold', n=16))
    out.append((hub, 'hub'))
    mag = Mesh()                                 # voice-coil magnets under/over the coil
    mag.add(box(PIV[0] - 16, PIV[0] + 16, PIV[1] - 36, PIV[1] - 12, -2.8, -1.4, 'steel'))
    mag.add(cylinder(2.2, -1.4, 0.8, 'dsteel', n=10, cx=PIV[0], cy=PIV[1]))
    out.append((mag, 'magnet'))
    return out


def arm_mesh():
    m = Mesh()
    m.add(_bar(4, 0, L_ARM - 3, 0, 4.6, 1.3, 1.9, 'case'))
    m.add(_bar(-4, 0, L_ARM - 3, 0, 1.6, 1.9, 2.3, 'case'))
    m.add(_bar(L_ARM - 3, 0, L_ARM + 1.5, 0, 1.8, 1.1, 1.6, 'red'))                 # slider with the read/write head
    m.add(box(L_ARM - 0.2, L_ARM + 1.5, -0.5, 0.5, 1.0, 1.7, 'gold'))
    m.add(cylinder(3.2, 0.2, 2.6, 'gold', n=14))
    coil = Mesh()                                                                  # voice coil behind the pivot
    coil.add(extrude([(-22, -8), (-6, -4), (-6, 4), (-22, 8)], 1.0, 2.0, 'copper'))
    m.add(coil)
    return m


def bits_mesh():
    m = Mesh(); dl = 2 * math.pi / N_BITS
    for rr, bits in BITS.items():
        for k in range(N_BITS):
            m.add(_sector(rr - 2.4, rr + 2.4, k * dl + 0.06, (k + 1) * dl - 0.06, 0.5, 0.75, 'red' if bits[k] else 'blue'))
    return m


def spoke_mesh():
    return _bar(R_IN, 0, R_OUT - 0.5, 0, 1.0, 0.5, 0.8, 'gold')


def hl_mesh():
    return box(-2.4, 2.4, -2.9, 2.9, 0.75, 1.05, 'white')


_T = T_STEPS
STATIC = [(Part(m, i + 1), n) for i, (m, n) in enumerate(build_static())]
P_BITS = Part(bits_mesh(), 50)
P_SPOKE = Part(spoke_mesh(), 51)
P_ARM = Part(arm_mesh(), 52)
P_HL = Part(hl_mesh(), 53)


def frame_parts(t, s, v):
    I3 = np.eye(3); Z = np.zeros(3)
    parts = [(p, I3, Z, None) for p, _ in STATIC]
    ph = platter_angle(s)
    fly = _T[3] <= t < _T[4]
    if v < 0.1:                                     # too fast to see otherwise (4 turns per frame)
        parts.append((P_SPOKE, rotz(ph), Z, None))
        if not fly:                                 # bits hidden in the side view so the air gap stays visible
            parts.append((P_BITS, rotz(ph), Z, None))
            ring, k, pol = bit_under_head(t, s)
            a = ph + (k + 0.5) * 2 * math.pi / N_BITS
            parts.append((P_HL, rotz(a), np.array([ring * math.cos(a), ring * math.sin(a), 0.0]), None))
    th = arm_angle(head_radius(t))
    parts.append((P_ARM, rotz(th), np.array([PIV[0], PIV[1], 0.0]), None))
    return parts


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


def _tgt(spec, t):
    if spec == 'tip':
        h = head_pos(t); return np.array([h[0], h[1], 0.5])
    return np.array(spec, float)


CARD = (T_UP + RAMP_UP, DUR - 1.6)
# (t0, t1, targetA, targetB, yaw0, yaw1, pitch0, pitch1, dist0, dist1)
SHOTS = [
    (0.0, T_COLD, 'tip', 'tip', -25, -25, 38, 38, 95, 85),
    (T_COLD, T_TITLE, (0, -16, 0), (0, -16, 0), -8, -8, 58, 58, 285, 275),
    (T_TITLE, _T[0], (0, -16, 0), (0, -6, 0), -8, -6, 58, 56, 275, 200),
    (_T[0], _T[1], (0, -6, 0), (0, -6, 0), -6, -14, 56, 52, 200, 185),                 # SPIN
    (_T[1], _T[2], 'tip', 'tip', -14, 10, 54, 46, 70, 52),                           # MAGNETS
    (_T[2], _T[3], (0, -14, 0), (0, -14, 0), 8, 14, 58, 56, 270, 255),               # ARM sweeps
    (_T[3], _T[4], 'tip', 'tip', 28, 18, 76, 74, 22, 18),                             # FLY: side view of the gap
    (_T[4], _T[5], 'tip', 'tip', -10, 10, 62, 58, 46, 40),                           # READ
    (_T[5], T_UP + 1e-6, 'tip', 'tip', -30, -20, 38, 34, 34, 28),                    # 1 / 0
    (T_UP, CARD[0], (0, -16, 0), (0, -16, 0), -8, -8, 58, 58, 275, 285),
    (CARD[0], CARD[1], (0, -16, 0), (0, -16, 0), -8, -8, 58, 58, 285, 290),
    (CARD[1], DUR + 1e-6, (0, -16, 0), 'tip', -8, -25, 58, 38, 290, 95),             # back to the cold open (loop)
]
LOG_SHOTS = (1, 2, 3, 11)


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
