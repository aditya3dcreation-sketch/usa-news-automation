"""ATM cash dispenser cutaway (side view, plate in the XY plane): pick roller, separator, thickness sensor,
diverter + reject bin, transport, presenter. Notes are bendable ribbons that follow a path. Units ~ mm (stylised:
note thickness is exaggerated 20x; the real values 0.11 / 0.22 mm are shown on the sensor read-out)."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import (Mesh, Part, box, cylinder, extrude, circle, Camera, MAT, _norm, rotz)

FPS = 30
SLOW = 1.0 / 8.0
T_COLD, T_TITLE = 1.4, 3.2
RAMP_DN, RAMP_UP = 0.8, 0.6
STEP_D = [1.9] * 6                     # PICK, SEPARATE, MEASURE, REJECT, RETRY, PRESENT
T_RAMP = T_TITLE
T1 = T_RAMP + RAMP_DN
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)
T_UP = T_STEPS[-1]
T_CARD0 = T_UP + RAMP_UP + 0.5
DUR = T_UP + RAMP_UP + 6.2
NFRAMES = int(round(DUR * FPS))
STEP_SIM = STEP_D[0] * SLOW            # sim seconds per step while in slow-mo (0.2375 s)


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def speed(t):
    if t < T_RAMP:
        return 1.0
    if t < T1:
        return 10 ** (math.log10(SLOW) * _sm((t - T_RAMP) / RAMP_DN))
    if t < T_UP:
        return SLOW
    if t < T_UP + RAMP_UP:
        return 10 ** (math.log10(SLOW) * (1 - _sm((t - T_UP) / RAMP_UP)))
    return 1.0


_TS = np.linspace(0, DUR, int(DUR * 4000) + 1)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


S_T1 = sim_time(T1)
S_UP = sim_time(T_UP + RAMP_UP)

# ------------------------------------------------------------------ note path
W_NOTE, L_NOTE, TH = 44.0, 100.0, 2.2
Y_TOP = -38.0                           # top of the note stack
Y_P = Y_TOP - TH / 2 + 0.0              # centre line of a note while it slides out of the cassette
XV, YD = 85.0, 60.0                     # vertical run x, diverter y
YTOP = 170.0                            # presenter run y


def _arc(c, r, a0, a1, n=8):
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(1, n + 1)]


def _poly(pts):
    P = np.array(pts, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    return P, np.concatenate([[0], np.cumsum(seg)])


_pre = [(-215.0, Y_P), (XV - 20, Y_P)]
_c1 = _pre + _arc((XV - 20, Y_P + 20), 20, -math.pi / 2, 0)
MAIN_PTS = _c1 + [(XV, YTOP - 20)] + _arc((XV + 20, YTOP - 20), 20, math.pi, math.pi / 2) + [(XV + 250, YTOP)]
_r1 = _pre + _arc((XV - 20, Y_P + 20), 20, -math.pi / 2, 0) + [(XV, YD - 20)] + _arc((XV - 20, YD - 20), 20, 0, math.pi / 2)
REJ_PTS = _r1 + [(-12.0, YD)] + _arc((-12.0, YD - 15), 15, math.pi / 2, math.pi) + [(-27.0, 24.0)]
MAIN_P, MAIN_S = _poly(MAIN_PTS)
REJ_P, REJ_S = _poly(REJ_PTS)
S_OFF = 200.0                           # arclength offset: s=0 is the note flush in the stack (centre x=-15)


def path_point(s, branch):
    P, S = (MAIN_P, MAIN_S) if branch == 'main' else (REJ_P, REJ_S)
    q = s + S_OFF
    q = min(max(q, 0.0), S[-1])
    i = int(np.clip(np.searchsorted(S, q, side='right') - 1, 0, len(S) - 2))
    f = (q - S[i]) / max(S[i + 1] - S[i], 1e-9)
    return P[i] + (P[i + 1] - P[i]) * f


def _station(x, y):
    best = (1e9, 0.0)
    for i in range(len(MAIN_P) - 1):
        p, q = MAIN_P[i], MAIN_P[i + 1]; d = q - p; L2 = float(d @ d)
        f = 0.0 if L2 < 1e-9 else min(max(float((np.array([x, y]) - p) @ d) / L2, 0.0), 1.0)
        c = p + d * f; dist = float(np.hypot(*(c - [x, y])))
        if dist < best[0]:
            best = (dist, float(MAIN_S[i] + f * math.sqrt(L2)))
    return best[1] - S_OFF


S_SEP = _station(62, Y_P)       # separator (centre of a note whose middle is over it)
S_SENS = _station(XV, 0.0)
S_DIV = _station(XV, YD)
S_SLOT = _station(XV + 65, YTOP)
S_REJ_END = float(REJ_S[-1]) - S_OFF - 50.0

# ------------------------------------------------------------------ choreography (keyframes: step units, path s)
D_REL = [(0, 0), (0.6, 10), (1.0, 24), (1.9, 70), (2.0, 80), (2.9, 128), (3.0, 134), (4.0, 250), (5.0, S_REJ_END)]
R_CORE = [(0, 0), (0.5, 24), (0.9, 62), (1.5, 140), (1.9, 240), (2.3, 340)]


def _R_kf(k, hold, leave):
    return [(a + 0.75 * k, b) for a, b in R_CORE] + [(hold, 340), (leave, 430)]


NOTES = []        # dict(tp, kf, branch, n (1 single / 2 double), k bundle member)


def _add_bundle(tp, members=3, hero=False):
    hold, leave = (4.0, 4.4) if members == 3 else (2.8, 3.2)
    for k in range(members):
        NOTES.append(dict(tp=tp, kf=_R_kf(k, hold, leave), branch='main', n=1, k=k, hero=hero))


for j in range(6):
    _add_bundle(S_T1 - 1.45 - 1.2 * j)                       # real-speed bundles, finished before slow-mo
NOTES.append(dict(tp=S_T1, kf=D_REL, branch='rej', n=2, k=0, hero=True))
_add_bundle(S_T1 + 3.2 * STEP_SIM, members=1, hero=True)     # the retry (single note)
for j in range(8):
    _add_bundle(S_UP + 0.35 + 1.2 * j)                       # business as usual afterwards


def note_s(nt, S):
    tau = (S - nt['tp']) / STEP_SIM
    kf = nt['kf']
    if tau < kf[0][0] or tau > kf[-1][0]:
        return None
    xs = [a for a, _ in kf]; ys = [b for _, b in kf]
    return float(np.interp(tau, xs, ys))


def picks_before(S):
    return sum(nt['n'] for nt in NOTES if S >= nt['tp'] and nt['kf'][0][0] <= (S - nt['tp']) / STEP_SIM)


def _inv_time(nt, s_target):
    kf = nt['kf']
    xs = [a for a, _ in kf]; ys = [b for _, b in kf]
    tau = float(np.interp(s_target, ys, xs))
    return nt['tp'] + tau * STEP_SIM


HERO_D = [n for n in NOTES if n['n'] == 2][0]
T_FLAP_ON = _inv_time(HERO_D, 105.0)        # flap swings to the reject position as the double reaches the sensor's far side
T_FLAP_OFF = _inv_time(HERO_D, 250.0)       # ... and back once its tail has passed


def flap_angle(S):
    on = _sm((S - (T_FLAP_ON - 0.05)) / 0.05); off = _sm((S - T_FLAP_OFF) / 0.05)
    return math.radians(48.0) * (on - off)


def sensor_state(S):
    """(thickness_mm or None, verdict) for the note currently between the sensor rollers."""
    for nt in NOTES:
        s = note_s(nt, S)
        if s is not None and S_SENS - 40 <= s <= S_SENS + 45:
            if nt['n'] == 2:
                return 0.22, 'DOUBLE'
            return 0.11, 'OK'
    return None, ''


def shutter_open(S):
    o = 0.0
    for nt in NOTES:
        s = note_s(nt, S)
        if s is not None and nt['branch'] == 'main':
            o = max(o, _sm((s - 290) / 25.0) * (1 - _sm((s - 400) / 25.0)))
    return o


# ------------------------------------------------------------------ geometry
def _ribbon(s, branch, off_n=0.0, mat='cash'):
    ss = np.linspace(s - L_NOTE / 2, s + L_NOTE / 2, 21)
    pts = np.array([path_point(x, branch) for x in ss])
    m = Mesh()
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a; L = np.linalg.norm(d)
        if L < 1e-6:
            continue
        d = d / L; n = np.array([d[1], -d[0]])
        c = n * off_n
        r0, r1 = a + c + n * TH / 2, b + c + n * TH / 2
        l1, l0 = b + c - n * TH / 2, a + c - n * TH / 2
        m.add(extrude([tuple(r0), tuple(r1), tuple(l1), tuple(l0)][::-1][::-1], -W_NOTE / 2, W_NOTE / 2, mat))
    return m


def roller(r, mat_tire='hose', hub='steel', z=20.0, mark=True):
    m = Mesh()
    for zc in (-15.0, 15.0):
        m.add(cylinder(r, zc - 3.5, zc + 3.5, mat_tire, n=18))
        m.add(cylinder(r * 0.45, zc - 4.5, zc + 4.5, hub, n=10))
        if mark:
            m.add(box(0.0, r * 0.95, -0.9, 0.9, zc + 3.4, zc + 4.6, 'red'))
    m.add(cylinder(1.2, -z - 6, z + 6, 'steel', n=8))        # axle
    return m


def build_static():
    out = []
    out.append((box(-95, 200, -120, 200, -40, -30, 'dsteel'), 'backplate'))
    cas = Mesh()
    cas.add(box(-75, -69, -94, 20 - 80 + 40, -26, 26, 'case'))            # left wall
    cas.add(box(40, 46, -94, -44, -26, 26, 'case'))                       # right wall (below the exit slot)
    cas.add(box(-75, 46, -98, -92, -26, 26, 'case'))                      # floor
    cas.add(box(-75, 46, -94, -30, -30, -26, 'dsteel'))                   # back wall
    out.append((cas, 'cassette'))
    bin_ = Mesh()
    bin_.add(box(-52, 2, 16, 21, -26, 26, 'case'))                        # bin floor
    bin_.add(box(-52, -46, 16, 80, -26, 26, 'case'))                      # bin left wall
    bin_.add(box(-6, 0, 16, 48, -26, 26, 'case'))                         # bin right wall (below the entry slot)
    bin_.add(box(-52, 2, 74, 80, -26, 26, 'case'))                        # bin lid
    bin_.add(box(-52, 2, 16, 80, -30, -26, 'dsteel'))
    out.append((bin_, 'bin'))
    pres = Mesh()
    pres.add(box(100, 200, 186, 194, -26, 26, 'case'))                    # presenter housing top
    pres.add(box(100, 200, 146, 154, -26, 26, 'case'))                    # presenter housing bottom
    pres.add(box(100, 200, 146, 194, -30, -26, 'dsteel'))
    out.append((pres, 'presenter'))
    guides = Mesh()                                                       # guide rails along the vertical run
    for yy in (-6, 112):
        guides.add(box(XV - 4, XV - 3, yy, yy + 40, -24, 24, 'dsteel'))
    out.append((guides, 'guides'))
    return out


STATIC = [(Part(m, i), name) for i, (m, name) in enumerate(build_static())]

# rollers: (name, centre, radius, direction (+1 CCW), speed ratio)
R_PICK = (22.0, Y_TOP + 14.0)
ROLLERS = {
    'pick': ((22.0, Y_TOP + 14.0), 14.0, +1),
    'feed': ((62.0, Y_P + TH / 2 + 8.0), 8.0, +1),
    'retard': ((62.0, Y_P - TH / 2 - 8.0), 8.0, +1),
    'sensL': ((XV - TH / 2 - 5.0, 0.0), 5.0, +1),
    'pinL2': ((XV - TH / 2 - 5.0, 105.0), 5.0, +1), 'pinR2': ((XV + TH / 2 + 5.0, 105.0), 5.0, -1),
    'pinT1': ((135.0, YTOP + TH / 2 + 5.0), 5.0, +1), 'pinB1': ((135.0, YTOP - TH / 2 - 5.0), 5.0, -1),
    'rejL': ((20.0, YD + TH / 2 + 5.0), 5.0, +1), 'rejR': ((20.0, YD - TH / 2 - 5.0), 5.0, -1),
}
_ROLL = {k: (Part(roller(r), 100 + i), c, r, d) for i, (k, (c, r, d)) in enumerate(ROLLERS.items())}
_SENS_R = Part(roller(5.0), 140)
_FLAP = Part(box(-1.0, 1.0, 0.0, 26.0, -18, 18, 'gold'), 141)
_SHUT = Part(box(-2.0, 2.0, 0.0, 34.0, -26, 26, 'red'), 142)
_PUSH = Part(box(-0.5, 0.5, 0, 1, -1, 1, 'steel'), 143)       # placeholder (replaced per frame)


def stack_parts(n):
    """the note stack (n notes), pusher plate and spring, top anchored at Y_TOP; alternating tints."""
    parts = []
    m1 = Mesh(); m2 = Mesh()
    for i in range(n):
        y1 = Y_TOP - i * (TH + 0.35); y0 = y1 - TH
        (m1 if i % 2 == 0 else m2).add(box(-65.0, 35.0, y0, y1, -W_NOTE / 2, W_NOTE / 2, 'cash' if i % 2 == 0 else 'cashlt'))
    parts.append((Part(m1, 150), np.eye(3), np.zeros(3), None)); parts.append((Part(m2, 151), np.eye(3), np.zeros(3), None))
    y_bot = Y_TOP - n * (TH + 0.35)
    pm = Mesh(); pm.add(box(-68.0, 38.0, y_bot - 5, y_bot, -W_NOTE / 2 - 2, W_NOTE / 2 + 2, 'steel'))
    n_coil = 7; y_floor = -92.0
    for i in range(n_coil + 1):
        yy = y_floor + (y_bot - 5 - y_floor) * i / n_coil
        pm.add(box(-40.0 + (8 if i % 2 else 0), 10.0 - (8 if i % 2 else 0), yy - 0.8, yy + 0.8, -6, 6, 'steel'))
    parts.append((Part(pm, 152), np.eye(3), np.zeros(3), None))
    return parts


def frame_parts(S):
    I3 = np.eye(3); Z = np.zeros(3)
    parts = [(p, I3, Z, None) for p, _ in STATIC]
    act = []
    for idx, nt in enumerate(NOTES):
        s = note_s(nt, S)
        if s is None:
            continue
        act.append((idx, nt, s))
    n_stack = int(max(8, round(20 - 0.3 * picks_before(S))))
    parts += stack_parts(n_stack)
    for idx, nt, s in act:
        bund_off = 0.0
        if nt['branch'] == 'main':
            bund_off = nt['k'] * 2.6 * _sm((s - 300) / 25.0)
        m = _ribbon(s, nt['branch'], off_n=bund_off, mat='cash')
        parts.append((Part(m, 400 + idx), I3, Z, None))
        if nt['n'] == 2:
            m2 = _ribbon(s, nt['branch'], off_n=TH, mat='cashlt')
            parts.append((Part(m2, 600 + idx), I3, Z, None))
    spin = 420.0 * S
    for k, (p, c, r, d) in _ROLL.items():
        parts.append((p, rotz(d * spin / r), np.array([c[0], c[1], 0.0]), None))
    thick, _ = sensor_state(S)
    g = 0.4 if thick is None else (TH if thick < 0.15 else 2 * TH)
    xr = XV - TH / 2 - 5.0 + 10.0 + g
    parts.append((_SENS_R, rotz(-spin / 5.0), np.array([xr, 0.0, 0.0]), None))
    parts.append((_FLAP, rotz(flap_angle(S)), np.array([XV, YD, 0.0]), None))
    so = shutter_open(S)
    parts.append((_SHUT, I3, np.array([XV + 87.0, YTOP - 17.0 + 36.0 * so + 0.0, 0.0]), None))
    return parts


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


_T = T_STEPS
SHOTS = [
    (0.0, T_COLD, (130.0, 160.0, 0), (140.0, 162.0, 0), -14, -8, 12, 10, 150, 135),                 # cold open: presenter slot, real speed
    (T_COLD, T_TITLE, (35.0, 40.0, 0), (35.0, 40.0, 0), -8, -4, 10, 8, 560, 540),                 # title: whole machine
    (T_TITLE, _T[0], (35.0, 40.0, 0), (-5.0, -32.0, 0), -4, 10, 8, 16, 540, 190),                  # push in to the cassette
    (_T[0], _T[1], (8.0, -34.0, 0), (30.0, -34.0, 0), 16, -10, 20, 14, 190, 150),                    # PICK
    (_T[1], _T[2], (62.0, -34.0, 0), (72.0, -30.0, 0), -14, 12, 14, 18, 150, 120),                   # SEPARATE
    (_T[2], _T[3], (XV, 0.0, 0), (XV, 6.0, 0), 22, -14, 12, 16, 130, 100),                           # MEASURE
    (_T[3], _T[4], (50.0, 48.0, 0), (30.0, 46.0, 0), -16, 16, 14, 12, 190, 150),                     # REJECT
    (_T[4], _T[5], (XV, 4.0, 0), (XV, 30.0, 0), 20, -14, 14, 16, 170, 140),                          # RETRY
    (_T[5], T_UP + 1e-6, (140.0, 160.0, 0), (150.0, 162.0, 0), -18, 14, 12, 14, 170, 130),           # PRESENT
    (T_UP, T_CARD0 + 3.2, (35.0, 40.0, 0), (35.0, 40.0, 0), 8, -6, 10, 8, 300, 540),              # pull back for the card
    (T_CARD0 + 3.2, DUR + 1e-6, (35.0, 40.0, 0), (130.0, 160.0, 0), -6, -14, 8, 12, 540, 150),     # push back to the cold open
]
LOG_SHOTS = (2, 9, 10)


def shot_index(t):
    for i, sh in enumerate(SHOTS):
        if sh[0] <= t < sh[1]:
            return i
    return len(SHOTS) - 1


def camera_at(t):
    i = shot_index(t); t0, t1, A, B, y0, y1, p0, p1, d0, d1 = SHOTS[i]
    x = (t - t0) / (t1 - t0); u = ease(x) * 0.85 + 0.15 * x
    dist = d0 * (d1 / d0) ** u if i in LOG_SHOTS else d0 + (d1 - d0) * u
    tgt = np.array(A, float) + (np.array(B, float) - np.array(A, float)) * u
    yaw = math.radians(y0 + (y1 - y0) * u); pit = math.radians(p0 + (p1 - p0) * u)
    pos = tgt + dist * np.array([math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit)])
    return Camera(pos, tgt, 40.0), yaw
