"""Four-stroke petrol engine (one cylinder, 11:1 compression). Slider-crank in the XY plane, units cm."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, extrude, annulus, circle, cylinder, Camera, rotz

FPS = 30
R_CR, L_ROD = 4.0, 12.0                    # crank radius (stroke 8 cm) and connecting-rod length
BORE_HALF = 4.0
HEAD_Y = 19.8                              # combustion chamber ceiling; clearance 0.8 cm -> (8+0.8)/0.8 = 11:1
RPM_REAL = 6000.0
SPARKS_PER_S = RPM_REAL / 2 / 60.0         # 4-stroke: one spark per 2 revolutions -> 50 per second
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
SLOW = 180.0 / 1.9                         # deg/s in the explanatory steps: 180 degrees per step
R_COLD = 300.0
SLOWMO = RPM_REAL * 6.0 / SLOW             # real crank speed (deg/s) over the slow-mo speed


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def rate(t):
    """crank speed in deg/s"""
    if t < T_TITLE:
        return R_COLD
    if t < T1:
        return R_COLD + (SLOW - R_COLD) * _sm((t - T_TITLE) / REWIND)
    if t < _T[4]:
        return SLOW
    if t < _T[5]:
        return SLOW + (900.0 - SLOW) * _sm((t - _T[4]) / (_T[5] - _T[4]))
    if t < T_UP:
        return 900.0 + (R_COLD - 900.0) * _sm((t - _T[5]) / (T_UP - _T[5]))
    return R_COLD


_GRID = np.arange(0, DUR + 0.5, 1 / 480.0)
_CUM = np.concatenate([[0.0], np.cumsum([rate(x) / 480.0 for x in _GRID[:-1]])])
_I1 = float(np.interp(T1, _GRID, _CUM))
_START = -_I1                                       # theta = 0 exactly at T1 (start of an intake stroke)
_END = float(np.interp(DUR, _GRID, _CUM)) + _START
_RES = ((_END - _START) + 360.0) % 720.0 - 360.0    # residual so the last frame matches the first (loop)


def theta(t):
    """crank angle in degrees (720 = one full 4-stroke cycle), TDC at multiples of 360 -> but theta=0 is TDC intake"""
    return float(np.interp(t, _GRID, _CUM)) + _START - _RES * _sm((t - T_UP) / (DUR - T_UP))


def phase(t):
    return theta(t) % 720.0


def stroke_name(ph):
    return ('INTAKE', 'COMPRESSION', 'POWER', 'EXHAUST')[int(ph // 180) % 4]


def y_pin(th_deg):
    a = math.radians(th_deg)
    return R_CR * math.cos(a) + math.sqrt(L_ROD ** 2 - (R_CR * math.sin(a)) ** 2)


# ------------------------------------------------------------------ geometry
BLOCK = Mesh()
BLOCK.add(box(-5.8, -4.0, 6.0, 22.0, -3.5, 3.5, 'steel'))
BLOCK.add(box(4.0, 5.8, 6.0, 22.0, -3.5, 3.5, 'steel'))
BLOCK.add(box(-5.8, 5.8, HEAD_Y, 22.0, -3.5, 3.5, 'dsteel'))
BLOCK.add(box(-9.5, -1.0, 20.4, 21.8, -1.5, 1.5, 'blue'))      # intake port (cool air + fuel)
BLOCK.add(box(1.0, 9.5, 20.4, 21.8, -1.5, 1.5, 'red'))         # exhaust port
P_BLOCK = Part(BLOCK, 1)
PLUG = Mesh()
PLUG.add(box(-0.5, 0.5, HEAD_Y - 0.6, 24.0, -0.5, 0.5, 'white'))
P_PLUG = Part(PLUG, 7)
CRANK = Mesh()
CRANK.add(cylinder(5.6, -1.2, 0.2, 'steel', 32))
CRANK.add(cylinder(1.1, 0.2, 1.8, 'gold', 16, 0.0, R_CR))      # crank pin
CRANK.add(extrude([(-3, -1.5), (3, -1.5), (3, -5.0), (-3, -5.0)], -1.2, 0.8, 'dsteel'))   # counterweight
P_CRANK = Part(CRANK, 4)
PISTON = Mesh()
PISTON.add(box(-3.9, 3.9, -2.2, 2.4, -2.8, 2.8, 'white'))
PISTON.add(box(-3.9, 3.9, 2.4, 3.0, -2.8, 2.8, 'steel'))
P_PISTON = Part(PISTON, 2)
VALVE = Mesh()
VALVE.add(box(-1.0, 1.0, -0.5, 0.0, -1.0, 1.0, 'steel'))
VALVE.add(box(-0.25, 0.25, 0.0, 4.5, -0.25, 0.25, 'steel'))
P_VALVE_I = Part(VALVE, 5); P_VALVE_E = Part(VALVE, 6)


def valve_lift(ph, kind):
    """valve opening (cm): intake 0..190 deg, exhaust 530..720 deg"""
    if kind == 'i':
        x = ph / 190.0 if ph < 190 else 0.0
    else:
        x = (ph - 530.0) / 190.0 if ph >= 530 else 0.0
    return 1.3 * math.sin(math.pi * min(max(x, 0.0), 1.0)) ** 0.6 if 0 < x < 1 else 0.0


def gas_mat(ph):
    if ph < 180: return 'air'
    if ph < 355: return 'copper'
    if ph < 395: return 'hot'
    if ph < 540: return 'red'
    return 'dsteel'


def rod_mesh(px, py, qx, qy):
    dx, dy = qx - px, qy - py; L = math.hypot(dx, dy); nx, ny = -dy / L * 0.7, dx / L * 0.7
    return extrude([(px + nx, py + ny), (qx + nx, qy + ny), (qx - nx, qy - ny), (px - nx, py - ny)], -0.6, 0.6, 'brass')


def frame_parts(t):
    I3 = np.eye(3); Z = np.zeros(3)
    th = theta(t); ph = th % 720.0; a = math.radians(th)
    yp = y_pin(th)
    px, py = R_CR * math.sin(a), R_CR * math.cos(a)
    parts = [(P_BLOCK, I3, Z, None), (P_PLUG, I3, Z, None),
             (P_CRANK, rotz(-a), Z, None),
             (P_PISTON, I3, np.array([0.0, yp, 0.0]), None),
             (Part(rod_mesh(px, py, 0.0, yp), 3), I3, Z, None)]
    for P, x, k in ((P_VALVE_I, -2.0, 'i'), (P_VALVE_E, 2.0, 'e')):
        parts.append((P, I3, np.array([x, HEAD_Y - valve_lift(ph, k), 0.0]), None))
    top = yp + 3.0
    if HEAD_Y - top > 0.02:
        parts.append((Part(box(-3.9, 3.9, top, HEAD_Y - 0.5, -2.8, 2.8, gas_mat(ph)), 8), I3, Z, None))
    if 346 <= ph < 366:                                  # spark
        parts.append((Part(box(-0.9, 0.9, HEAD_Y - 1.3, HEAD_Y - 0.4, -1.0, 1.0, 'gold'), 9), I3, Z, None))
    return parts


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


ALL = (0.0, 10.5, 0.0)
HEAD = (0.0, 16.0, 0.0)
SHOTS = [
    (0.0, T_COLD, ALL, ALL, -12, -12, 4, 4, 70, 66),
    (T_COLD, T_TITLE, ALL, ALL, -12, -12, 4, 4, 78, 74),
    (T_TITLE, _T[0], ALL, ALL, -12, -8, 4, 4, 74, 62),
    (_T[0], _T[1], (0, 12, 0), (0, 12, 0), -8, 8, 4, 6, 58, 54),                  # intake
    (_T[1], _T[2], (0, 14, 0), (0, 15, 0), 8, -6, 6, 6, 46, 40),                   # compression
    (_T[2], _T[3], (0, 14, 0), (0, 12, 0), -6, 8, 6, 5, 40, 52),                   # spark + power
    (_T[3], _T[4], (0, 14, 0), (0, 12, 0), 8, -8, 5, 5, 52, 56),                   # exhaust
    (_T[4], _T[5], ALL, ALL, -8, -12, 4, 4, 62, 70),                               # again, faster
    (_T[5], T_UP + 1e-6, ALL, ALL, -12, -12, 4, 4, 70, 72),
    (T_UP, CARD[1], ALL, ALL, -12, -12, 4, 4, 78, 80),
    (CARD[1], DUR + 1e-6, ALL, ALL, -12, -12, 4, 4, 80, 70),                       # back to the cold open (loop)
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
