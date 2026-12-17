"""Bicycle gearing: 50-tooth chainring meshing with a 12-tooth cog on the rear wheel hub. Units cm, face-on in XY."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, extrude, annulus, circle, cylinder, wheel, pinion, Camera, rotz

FPS = 30
N_A, N_B, MOD = 50, 12, 0.4
R_A, R_B = MOD * N_A / 2, MOD * N_B / 2             # pitch radii 10 and 2.4 cm
CTR = R_A + R_B                                     # chainring centre at (CTR, 0), cog/wheel centre at the origin
R_W = 33.4                                          # wheel radius (700c-ish)
CIRC = 2 * math.pi * R_W / 100.0                    # wheel circumference in metres (2.10)
RATIO = N_A / N_B
METERS_PER_TURN = RATIO * CIRC                      # 8.75 m per pedal turn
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
RATE = 6.0 / DUR                                    # pedal turns per second: exactly 6 turns in the clip, so the loop closes


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def pedal_turns(t):
    return RATE * t


def counted(t):
    """(pedal turns, wheel turns, metres) counted since the 'rewind' point T1"""
    p = max(0.0, RATE * (t - T1)); w = p * RATIO
    return p, w, w * CIRC


# ------------------------------------------------------------------ geometry
def _spoke(a, r0, r1, z0, z1, mat):
    c, s = math.cos(a), math.sin(a); hw = 0.22
    pts = [(r0, -hw), (r1, -hw), (r1, hw), (r0, hw)]
    return extrude([(x * c - y * s, x * s + y * c) for x, y in pts], z0, z1, mat)


def wheel_mesh():
    m = Mesh()
    m.add(annulus(circle(R_W, 64), circle(31.4, 64), -2.0, 0.5, 'dsteel'))
    m.add(annulus(circle(31.4, 64), circle(29.8, 64), -1.4, 0.0, 'steel'))
    for k in range(16):
        m.add(_spoke(2 * math.pi * k / 16, 1.0, 29.9, -0.9, -0.4, 'steel'))
    m.add(cylinder(1.6, -1.0, 0.6, 'dsteel', 16))
    m.add(box(29.5, 31.6, -0.8, 0.8, -1.6, 0.6, 'red'))                              # valve: counts wheel turns
    m.add(pinion(N_B, MOD, 1.0, 2.0, 'white'))                                       # 12-tooth cog on the hub
    return m


def chainring_mesh():
    m = Mesh()
    m.add(wheel(N_A, MOD, 1.0, 2.0, 'gold', spokes=5, hub=1.5))
    m.add(box(0.0, 17.5, -0.9, 0.9, 2.0, 2.8, 'steel'))                              # crank arm
    m.add(box(15.5, 19.5, -1.6, 1.6, 2.8, 5.0, 'red'))                               # pedal
    return m


P_WHEEL = Part(wheel_mesh(), 1)
P_RING = Part(chainring_mesh(), 2)
_SP = CIRC * 100.0 / 7.0                                   # tick spacing = circumference / 7 so the pattern repeats every wheel turn


def ground_mesh(off):
    m = Mesh()
    m.add(box(-70, 70, -R_W - 2.6, -R_W - 1.4, -2.0, 2.0, 'dsteel'))
    for k in range(24):
        x = ((k * _SP + off) % (24 * _SP)) - 12 * _SP
        if -66 < x < 66:
            m.add(box(x - 2.5, x + 2.5, -R_W - 1.4, -R_W - 0.6, -2.0, 2.0, 'gold'))
    return m


def frame_parts(t):
    I3 = np.eye(3)
    phi = 2 * math.pi * pedal_turns(t)
    th_a = math.pi - phi                                 # chainring turns clockwise; a tooth points at the cog at phi=0
    th_b = -math.pi / N_B + phi * RATIO                  # cog / wheel: opposite sense, gap faces the chainring tooth
    roll = (phi * RATIO / (2 * math.pi)) * CIRC * 100.0  # cm rolled
    parts = [(Part(ground_mesh(roll % (24 * _SP)), 3), I3, np.zeros(3), None),
             (P_WHEEL, rotz(th_b), np.zeros(3), None),
             (P_RING, rotz(th_a), np.array([CTR, 0.0, 0.0]), None)]
    return parts


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


WIDE = (0.0, -2.0, 0.0)
GEARS = (6.0, 0.0, 0.0)
SHOTS = [
    (0.0, T_COLD, WIDE, WIDE, -12, -12, 5, 5, 185, 180),
    (T_COLD, T_TITLE, WIDE, WIDE, -12, -12, 5, 5, 215, 210),
    (T_TITLE, _T[0], WIDE, WIDE, -12, -10, 5, 5, 210, 200),
    (_T[0], _T[1], (8, 0, 0), (8, 0, 0), -10, 6, 5, 6, 80, 76),                   # one pedal turn: crank + chainring
    (_T[1], _T[2], GEARS, GEARS, 6, 14, 6, 6, 48, 42),                            # teeth meshing: 50 vs 12
    (_T[2], _T[3], GEARS, (2, 0, 0), 14, -6, 6, 6, 42, 60),                       # small gear turns faster
    (_T[3], _T[4], WIDE, WIDE, -6, -12, 5, 5, 160, 190),                          # wheel turns with the cog
    (_T[4], _T[5], (0, -20, 0), (0, -22, 0), -12, 8, 5, 5, 120, 110),             # one wheel turn = 2.1 m of road
    (_T[5], T_UP + 1e-6, (0, -18, 0), WIDE, 8, -12, 5, 5, 110, 200),              # so one pedal turn goes far
    (T_UP, CARD[1], WIDE, WIDE, -12, -12, 5, 5, 210, 212),
    (CARD[1], DUR + 1e-6, WIDE, WIDE, -12, -12, 5, 5, 212, 185),                  # back to the cold open (loop)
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
