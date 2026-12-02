"""Quartz watch cutaway: model, timeline (sim time vs video time), synced mechanism state, cameras."""
import math
import numpy as np
from engine import (Mesh, Part, box, cylinder, extrude, annulus, wheel, pinion, bent_bar, circle,
                    rotz, roty, Camera, W, H, hexrgb)

FPS = 30
DUR = 30.0
NFRAMES = int(DUR * FPS)
F_XTAL = 32768.0

# ------------------------------------------------------------------ timeline
SLOW = 1e-4          # 1/10000 for the crystal + counter steps
MOTOR = 1.0 / 30.0   # 1/30 for the stepper motor step


def speed(t):
    """sim-seconds per video-second."""
    if t < 4.0:
        return 1.0
    if t < 6.2:  # exponential ramp 1 -> 1e-4
        u = (t - 4.0) / 2.2
        u = u * u * (3 - 2 * u)
        return 10 ** (-4 * u)
    if t < 17.5:
        return SLOW
    if t < 21.0:
        return MOTOR
    return 1.0


_TS = np.linspace(0, DUR, 300001)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])
PULSE_T = 18.25                      # video time the motor pulse fires (inside the 1/30 shot)
TARGET_SEC = 9 * 3600 + 15 * 60 + 21  # 9:15:21 at that pulse
S0 = TARGET_SEC - np.interp(PULSE_T, _TS, _CUM)


def sim_time(t):
    return S0 + np.interp(t, _TS, _CUM)


# ------------------------------------------------------------------ mechanism
STEP_T = 0.030   # rotor flip duration (sim s)
DRIVE_T = 0.012  # coil drive pulse length (sim s)


def step_progress(u):
    if u < STEP_T:
        x = u / STEP_T
        return x * x * (3 - 2 * x)
    d = u - STEP_T
    return 1 + 0.07 * math.exp(-d / (0.6 * STEP_T)) * math.sin(2 * math.pi * d / (0.9 * STEP_T))


def mech_state(s, rng_seed=0):
    k = math.floor(s); u = s - k
    steps = k + step_progress(u)          # rotor half-turns since midnight
    st = {}
    st['s'] = s; st['k'] = k; st['u'] = u
    st['rotor'] = -math.pi * steps         # rotor turns clockwise
    st['drive'] = u < DRIVE_T
    st['polarity'] = k % 2                 # alternating coil polarity
    ph = (F_XTAL * s) % 1.0
    st['xtal_phase'] = ph
    st['count'] = int(math.floor(F_XTAL * s)) % 32768
    st['cycle'] = int(math.floor(F_XTAL * s))
    st['sec_angle'] = math.pi / 2 - 2 * math.pi * (steps / 60.0)
    mins = s / 60.0
    st['min_angle'] = math.pi / 2 - 2 * math.pi * ((mins % 60) / 60.0)
    st['hour_angle'] = math.pi / 2 - 2 * math.pi * (((s / 3600.0) % 12) / 12.0)
    return st


# ------------------------------------------------------------------ layout
MOD = 0.28
N_ROT, N_IW, N_IP, N_SW = 6, 36, 8, 40   # 6->36 (x6), 8->40 (x5)  => 30:1, rotor half-turn = 6 deg
C_SW = np.array([0.0, 0.0])
C_I = np.array([-4.0, -5.4])
C_R = np.array([1.6, -7.2])
r_sw, r_ip, r_iw, r_rp = MOD * N_SW / 2, MOD * N_IP / 2, MOD * N_IW / 2, MOD * N_ROT / 2
assert abs(np.linalg.norm(C_I - C_SW) - (r_sw + r_ip)) < 0.02, np.linalg.norm(C_I - C_SW)
assert abs(np.linalg.norm(C_R - C_I) - (r_iw + r_rp)) < 0.02, np.linalg.norm(C_R - C_I)
PHI1 = math.atan2(*(C_I - C_R)[::-1])     # rotor -> intermediate
PHI2 = math.atan2(*(C_SW - C_I)[::-1])    # intermediate -> seconds wheel

C_BAT = np.array([-8.5, 3.0]); R_BAT = 3.2
CHIP = (-2.5, 2.5, 8.3, 10.7)
FORK_X = (7.95, 9.05); FORK_ROOT, FORK_TIP = 7.0, 2.6
COIL = (-0.4, 3.6, -10.6)

TRACES = {
    'bat': [(-7.5, 5.6), (-7.5, 9.5), (-2.5, 9.5)],
    'xa': [(2.5, 9.3), (8.5, 9.3), (8.5, 8.5)],
    'xb': [(2.5, 8.7), (7.3, 8.7), (7.3, 7.75), (7.6, 7.75)],
    'mot': [(1.8, 8.3), (5.5, 4.6), (11.0, 0.0), (11.0, -5.0), (6.2, -11.2), (3.0, -11.2)],
}
Z_PLATE = 0.2


def trace_mesh(pts, w=0.22):
    m = Mesh()
    for a, b in zip(pts[:-1], pts[1:]):
        a = np.array(a); b = np.array(b); d = b - a; L = np.linalg.norm(d); d /= L
        n = np.array([-d[1], d[0]]) * w / 2
        a2 = a - d * w / 2; b2 = b + d * w / 2
        poly = [a2 - n, b2 - n, b2 + n, a2 + n]
        e1 = poly[1] - poly[0]; e2 = poly[2] - poly[1]
        if e1[0] * e2[1] - e1[1] * e2[0] < 0:
            poly = poly[::-1]
        m.add(extrude([tuple(p) for p in poly], Z_PLATE, Z_PLATE + 0.06, 'gold'))
    return m


def poly_point(pts, f):
    """point at fraction f (0..1) along polyline."""
    P = np.array(pts, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = seg.sum(); d = (f % 1.0) * L
    for i, sl in enumerate(seg):
        if d <= sl:
            return P[i] + (P[i + 1] - P[i]) * (d / sl)
        d -= sl
    return P[-1]


CUT_A0, CUT_A1 = math.radians(-75), math.radians(-25)


def case_mesh():
    m = Mesh(); n = 72
    angs = np.linspace(CUT_A1, CUT_A0 + 2 * math.pi, n)  # ring with a cut-away wedge
    ro, ri, z0, z1 = 14.5, 13.2, -0.7, 4.0
    for i in range(n - 1):
        a, b = angs[i], angs[i + 1]
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        oa, ob = (ro * ca, ro * sa), (ro * cb, ro * sb); ia, ib = (ri * ca, ri * sa), (ri * cb, ri * sb)
        mid = (a + b) / 2
        m.quad((*oa, z0), (*ob, z0), (*ob, z1), (*oa, z1), (math.cos(mid), math.sin(mid), 0), 'case')
        m.quad((*ib, z0), (*ia, z0), (*ia, z1), (*ib, z1), (-math.cos(mid), -math.sin(mid), 0), 'case')
        m.quad((*ia, z1), (*oa, z1), (*ob, z1), (*ib, z1), (0, 0, 1), 'case')
        m.quad((*ia, z0), (*ib, z0), (*ob, z0), (*oa, z0), (0, 0, -1), 'case')
    for a, sgn in ((angs[0], -1), (angs[-1], 1)):   # red cut faces
        ca, sa = math.cos(a), math.sin(a)
        o, i_ = (ro * ca, ro * sa), (ri * ca, ri * sa)
        nrm = (-sa * sgn, ca * sgn, 0)
        if sgn < 0:
            m.quad((*i_, z0), (*o, z0), (*o, z1), (*i_, z1), nrm, 'cut')
        else:
            m.quad((*o, z0), (*i_, z0), (*i_, z1), (*o, z1), nrm, 'cut')
    return m


def build_static():
    """parts that never move. returns list of (Mesh, name)."""
    out = []
    plate = Mesh()
    plate.add(cylinder(13.25, -0.7, Z_PLATE, 'pcb', n=48))
    out.append((plate, 'plate'))
    out.append((case_mesh(), 'case'))
    mk = Mesh()
    for i in range(12):
        a = math.pi / 2 - i * math.pi / 6
        if CUT_A0 - 0.05 < a - 2 * math.pi * (a > math.pi) < CUT_A1 + 0.05:
            continue
        aa = (a + math.pi) % (2 * math.pi) - math.pi
        if CUT_A0 - 0.08 < aa < CUT_A1 + 0.08:
            continue
        L = 0.9 if i % 3 == 0 else 0.5
        b = box(-0.28 if i % 3 == 0 else -0.18, 0.28 if i % 3 == 0 else 0.18, 13.85 - L / 2, 13.85 + L / 2, 4.0, 4.25, 'white')
        R = rotz(a - math.pi / 2); V = np.array(b.V) @ R.T; Nn = np.array(b.N) @ R.T
        b.V = [tuple(v) for v in V]; b.N = [tuple(v) for v in Nn]; mk.add(b)
    out.append((mk, 'markers'))
    crown = Mesh()
    c = cylinder(0.9, 14.3, 16.0, 'case', n=12)
    V = np.array(c.V); V = V[:, [2, 0, 1]]; V[:, 2] += 1.7; Nn = np.array(c.N)[:, [2, 0, 1]]
    c.V = [tuple(v) for v in V]; c.N = [tuple(v) for v in Nn]; crown.add(c)
    out.append((crown, 'crown'))
    # battery + clip tab
    bat = cylinder(R_BAT, Z_PLATE, 2.2, 'steel', n=28, cx=C_BAT[0], cy=C_BAT[1])
    bat.add(cylinder(2.3, 2.2, 2.35, 'case', n=24, cx=C_BAT[0], cy=C_BAT[1]))
    out.append((bat, 'battery'))
    out.append((box(-8.0, -7.0, 5.7, 6.5, Z_PLATE, 2.5, 'gold'), 'battab'))
    # chip + legs + pads
    chip = box(CHIP[0], CHIP[1], CHIP[2], CHIP[3], Z_PLATE + 0.08, 0.85, 'chip')
    out.append((chip, 'chip'))
    legs = Mesh()
    for i in range(8):
        x = CHIP[0] + 0.45 + i * 0.58
        legs.add(box(x - 0.12, x + 0.12, CHIP[2] - 0.35, CHIP[2] + 0.05, Z_PLATE, 0.45, 'steel'))
        legs.add(box(x - 0.12, x + 0.12, CHIP[3] - 0.05, CHIP[3] + 0.35, Z_PLATE, 0.45, 'steel'))
    out.append((legs, 'legs'))
    tr = Mesh()
    for pts in TRACES.values():
        tr.add(trace_mesh(pts))
    out.append((tr, 'traces'))
    # crystal: base block + open can back wall
    out.append((box(7.4, 9.6, FORK_ROOT, 8.5, Z_PLATE, 1.25, 'quartz'), 'forkbase'))
    out.append((box(7.2, 9.8, 2.0, 8.7, Z_PLATE, 0.32, 'dsteel'), 'can'))
    # stator (U) + core
    st = Mesh()
    cy = COIL[2]
    st.add(box(-1.6, 4.8, cy - 0.38, cy + 0.38, 0.62, 1.38, 'dsteel'))
    out.append((st, 'core'))
    out.append((box(-1.6, -0.6, cy + 0.38, -6.7, 0.5, 1.5, 'dsteel'), 'legL'))
    out.append((box(3.8, 4.8, cy + 0.38, -6.7, 0.5, 1.5, 'dsteel'), 'legR'))
    out.append((box(-0.6, C_R[0] - 1.18, -7.75, -6.65, 0.5, 1.5, 'steel'), 'shoeL'))
    out.append((box(C_R[0] + 1.18, 3.8, -7.75, -6.65, 0.5, 1.5, 'steel'), 'shoeR'))
    out.append((box(-1.0, -0.6, cy - 0.5, cy + 0.5, Z_PLATE, 0.62, 'dsteel'), 'post1'))
    out.append((box(4.0, 4.4, cy - 0.5, cy + 0.5, Z_PLATE, 0.62, 'dsteel'), 'post2'))
    # coil windings (alternating copper bands)
    coil = Mesh(); nb = 10; L = COIL[1] - COIL[0]
    for i in range(nb):
        x0 = COIL[0] + L * i / nb; x1 = COIL[0] + L * (i + 1) / nb
        c = cylinder(0.92, x0, x1, 'copper' if i % 2 == 0 else 'copper2', n=12)
        V = np.array(c.V); V = V[:, [2, 1, 0]]; Nn = np.array(c.N)[:, [2, 1, 0]]
        V[:, 1] += cy; V[:, 2] += 1.0
        c.V = [tuple(v) for v in V]; c.N = [tuple(v) for v in Nn]; coil.add(c)
    out.append((coil, 'coil'))
    # arbors (shafts into the plate)
    out.append((cylinder(0.22, Z_PLATE, 3.0, 'steel', n=8, cx=C_I[0], cy=C_I[1]), 'arbI'))
    out.append((cylinder(0.2, Z_PLATE, 2.2, 'steel', n=8, cx=C_R[0], cy=C_R[1]), 'arbR'))
    out.append((cylinder(0.35, Z_PLATE, 4.6, 'steel', n=10), 'post'))
    return out


def tine_meshes(disp):
    a = bent_bar(FORK_ROOT + 0.05, FORK_TIP, FORK_X[0], 0.5, 0.45, 1.05, -disp, 'quartz', tip_mat='quartz')
    b = bent_bar(FORK_ROOT + 0.05, FORK_TIP, FORK_X[1], 0.5, 0.45, 1.05, +disp, 'quartz', tip_mat='quartz')
    # gold electrodes on the front faces
    ea = bent_bar(FORK_ROOT - 0.2, FORK_TIP + 1.2, FORK_X[0], 0.26, 1.05, 1.1, -disp * 0.75, 'gold')
    eb = bent_bar(FORK_ROOT - 0.2, FORK_TIP + 1.2, FORK_X[1], 0.26, 1.05, 1.1, +disp * 0.75, 'gold')
    return a, b, ea, eb


# moving parts (built once in local coords)
def build_moving():
    mv = {}
    mv['rotor_pin'] = pinion(N_ROT, MOD, 1.55, 2.05, 'steel')
    mag = Mesh()
    half_n = 10
    for side, mat in ((0, 'red'), (1, 'blue')):
        pts = [(0.0, 0.0)] + [(1.0 * math.cos(math.pi / 2 + side * math.pi + math.pi * i / half_n),
                               1.0 * math.sin(math.pi / 2 + side * math.pi + math.pi * i / half_n)) for i in range(half_n + 1)]
        mag.add(extrude(pts, 0.55, 1.45, mat))
    mv['magnet'] = mag   # red half centred on angle pi (left) at rotation 0
    mv['iwheel'] = wheel(N_IW, MOD, 1.6, 2.0, 'brass', spokes=4, hub=0.6)
    mv['ipin'] = pinion(N_IP, MOD, 2.35, 2.85, 'steel')
    mv['swheel'] = wheel(N_SW, MOD, 2.4, 2.8, 'brass', spokes=4, hub=0.6)
    # hands (pointing along +x in local coords)
    h = Mesh(); h.add(box(-1.2, 6.0, -0.32, 0.32, 3.4, 3.6, 'white')); mv['hour'] = h
    mn = Mesh(); mn.add(box(-1.4, 10.0, -0.24, 0.24, 3.7, 3.9, 'white')); mv['minute'] = mn
    sc = Mesh(); sc.add(box(-2.4, 11.0, -0.11, 0.11, 4.0, 4.15, 'red'))
    sc.add(cylinder(0.55, 4.0, 4.3, 'red', n=12)); mv['second'] = sc
    return mv


def mesh_part(m, pid):
    return Part(m, pid)


STATIC = [(Part(m, i), name) for i, (m, name) in enumerate(build_static())]
MOVING = {k: Part(m, 100 + i) for i, (k, m) in enumerate(build_moving().items())}
LED_PID = 300


def frame_parts(st, fast_xtal, rng):
    I3 = np.eye(3); Z = np.zeros(3)
    parts = []
    drive = st['drive']
    for p, name in STATIC:
        mm = None
        if name == 'coil' and drive:
            mm = {'copper': 'hot', 'copper2': 'copper'}
        if name in ('shoeL', 'shoeR') and drive:
            # pole facing the rotor's incoming red (N) half becomes S (blue)
            target_left = (st['k'] % 2 == 0)   # after even steps red points left
            left_col = 'blue' if target_left else 'red'
            col = left_col if name == 'shoeL' else ('red' if left_col == 'blue' else 'blue')
            mm = {'steel': col}
        parts.append((p, I3, Z, mm))
    a = st['rotor']
    tR = np.array([C_R[0], C_R[1], 0])
    parts.append((MOVING['magnet'], rotz(a), tR, None))
    th_rp = PHI1 + a                                   # rotor pinion tooth faces PHI1 at a=0
    parts.append((MOVING['rotor_pin'], rotz(th_rp), tR, None))
    d_iw = -a * N_ROT / N_IW
    th_iw = PHI1 + math.pi - math.pi / N_IW + d_iw
    tI = np.array([C_I[0], C_I[1], 0])
    parts.append((MOVING['iwheel'], rotz(th_iw), tI, None))
    th_ip = PHI2 + d_iw
    parts.append((MOVING['ipin'], rotz(th_ip), tI, None))
    d_sw = -d_iw * N_IP / N_SW
    th_sw = PHI2 + math.pi - math.pi / N_SW + d_sw
    parts.append((MOVING['swheel'], rotz(th_sw), Z, None))
    parts.append((MOVING['hour'], rotz(st['hour_angle']), Z, None))
    parts.append((MOVING['minute'], rotz(st['min_angle']), Z, None))
    # seconds hand rigidly on the seconds-wheel arbor (same rotation)
    parts.append((MOVING['second'], rotz(st['sec_angle']), Z, None))
    # crystal tines
    ph = rng.random() if fast_xtal else st['xtal_phase']
    disp = 0.16 * math.sin(2 * math.pi * ph)
    for j, m in enumerate(tine_meshes(disp)):
        parts.append((Part(m, 200 + j), I3, Z, None))
    # binary counter LEDs on the chip
    count = rng.integers(0, 32768) if fast_xtal else st['count']
    led = Mesh()
    for b in range(15):
        x = CHIP[1] - 0.3 - b * 0.3
        on = (count >> b) & 1
        led.add(box(x - 0.1, x + 0.1, 9.25, 9.75, 0.85, 0.95, 'ledon' if on else 'ledoff'))
    parts.append((Part(led, LED_PID), I3, Z, None))
    return parts, disp


# ------------------------------------------------------------------ shots
def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# (t0, t1, target0, target1, yaw0, yaw1, pitch0, pitch1, dist0, dist1)
SHOTS = [
    (0.0, 3.5, (0, 6.0, 2), (0, 5.5, 2), -14, -6, 10, 8, 96, 90),          # A title, real speed
    (3.5, 7.0, (0, -1, 2), (2, 2, 1.5), -6, 22, 8, 18, 86, 52),            # B push in, slow down
    (7.0, 10.5, (8.5, 4.8, 1.0), (8.5, 4.6, 1.0), 28, 14, 22, 16, 17, 13.5),  # C crystal close-up
    (10.5, 14.0, (5.0, 6.5, 1.0), (6.5, 6.5, 1.0), -32, -18, 26, 20, 26, 22),  # D chip -> crystal wires
    (14.0, 17.5, (0.0, 9.2, 0.8), (0.0, 9.3, 0.8), 12, -4, 16, 12, 17.5, 15.0),   # E chip counter
    (17.5, 21.0, (1.6, -8.4, 1.0), (1.6, -8.0, 1.2), 22, 8, 18, 12, 20, 16),    # F motor 1/30
    (21.0, 25.0, (-1.5, -4.0, 2.5), (-1.0, -3.5, 2.5), -16, -30, 20, 14, 40, 31),  # G gears real speed
    (25.0, 30.0, (0, -2.0, 2), (0, 6.5, 2), 26, 0, 16, 8, 60, 98),            # H pull back, final fact
]


def shot_index(t):
    for i, s in enumerate(SHOTS):
        if s[0] <= t < s[1]:
            return i
    return len(SHOTS) - 1


def camera_at(t):
    i = shot_index(t); t0, t1, A, B, y0, y1, p0, p1, d0, d1 = SHOTS[i]
    u = ease((t - t0) / (t1 - t0)) * 0.85 + 0.15 * ((t - t0) / (t1 - t0))
    tgt = np.array(A) + (np.array(B) - np.array(A)) * u
    yaw = math.radians(y0 + (y1 - y0) * u); pit = math.radians(p0 + (p1 - p0) * u)
    dist = d0 + (d1 - d0) * u
    # camera above/around the watch face (+z is out of the dial)
    pos = tgt + dist * np.array([math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit)])
    return Camera(pos, tgt, 40.0), yaw
