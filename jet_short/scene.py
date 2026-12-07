"""Turbofan jet engine cutaway (axis = world Y, intake on top): model, timeline, mechanism state, cameras."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import (Mesh, Part, box, cylinder, extrude, Camera, MAT, _norm)

FPS = 30
N2 = 12000.0                  # high-pressure shaft rpm
REV2 = N2 / 60.0              # 200 rev/s
LP_RATIO = 1.0 / 3.0          # fan / LP turbine shaft turns once per three HP turns
SLOW = 1.0 / 100.0

# ---- timeline: cold open -> title -> slow-down -> 5 quick steps -> reveal -> slow push-in back to the cold open
T_COLD, T_TITLE = 1.4, 3.2
RAMP_DN, RAMP_UP, RAMP_END = 0.8, 0.6, 0.7
STEP_D = [1.9, 1.9, 1.9, 1.9, 1.9, 2.2]      # SUCK, SQUEEZE, BURN, SPIN, BLAST, COOL
T_RAMP = T_TITLE
T1 = T_RAMP + RAMP_DN
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)
T_UP = T_STEPS[-1]
T_END_RAMP = T_UP + RAMP_UP + 5.0
DUR = T_END_RAMP + 1.9
NFRAMES = int(round(DUR * FPS))


def _sm(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def speed(t):
    if t < T_COLD:
        return SLOW
    if t < T_RAMP:
        return 1.0
    if t < T1:
        return 10 ** (math.log10(SLOW) * _sm((t - T_RAMP) / RAMP_DN))
    if t < T_UP:
        return SLOW
    if t < T_UP + RAMP_UP:
        return 10 ** (math.log10(SLOW) * (1 - _sm((t - T_UP) / RAMP_UP)))
    if t < T_END_RAMP:
        return 1.0
    return 10 ** (math.log10(SLOW) * _sm((t - T_END_RAMP) / RAMP_END))


_TS = np.linspace(0, DUR, int(DUR * 4000) + 1)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


def hp_angle(s):
    return 2 * math.pi * ((REV2 * s) % 1.0)


def lp_angle(s):
    return 2 * math.pi * ((REV2 * LP_RATIO * s) % 1.0)


# ------------------------------------------------------------------ geometry
R_HEAD = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)     # local z -> world y, local -y -> world +z (front)
CUT = (math.radians(-90 - 62), math.radians(-90 + 62))


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def xform(m, R, t=(0, 0, 0)):
    V = np.array(m.V) @ R.T + np.asarray(t); N = np.array(m.N) @ R.T
    m.V = [tuple(v) for v in V]; m.N = [tuple(v) for v in N]
    return m


def ring(r_in, r_out, z0, z1, mat, n=40, cut=CUT, inner_mat=None, cut_mat='cut'):
    m = Mesh(); inner_mat = inner_mat or mat
    angs = np.linspace(0, 2 * math.pi, n + 1) if cut is None else np.linspace(cut[1], cut[0] + 2 * math.pi, n + 1)
    for i in range(n):
        a, b = angs[i], angs[i + 1]; mid = (a + b) / 2
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        oa, ob = (r_out * ca, r_out * sa), (r_out * cb, r_out * sb)
        ia, ib = (r_in * ca, r_in * sa), (r_in * cb, r_in * sb)
        m.quad((*oa, z0), (*ob, z0), (*ob, z1), (*oa, z1), (math.cos(mid), math.sin(mid), 0), mat)
        m.quad((*ib, z0), (*ia, z0), (*ia, z1), (*ib, z1), (-math.cos(mid), -math.sin(mid), 0), inner_mat)
        m.quad((*ia, z1), (*oa, z1), (*ob, z1), (*ib, z1), (0, 0, 1), mat)
        m.quad((*ia, z0), (*ib, z0), (*ob, z0), (*oa, z0), (0, 0, -1), mat)
    if cut is not None:
        for a, sgn in ((angs[0], -1), (angs[-1], 1)):
            ca, sa = math.cos(a), math.sin(a)
            o, i_ = (r_out * ca, r_out * sa), (r_in * ca, r_in * sa)
            nrm = (-sa * sgn, ca * sgn, 0)
            if sgn < 0:
                m.quad((*i_, z0), (*o, z0), (*o, z1), (*i_, z1), nrm, cut_mat)
            else:
                m.quad((*o, z0), (*i_, z0), (*i_, z1), (*o, z1), nrm, cut_mat)
    return m


def blades(n, r0, r1, w0, w1, z0, z1, mat, skew=0.5, phase=0.0):
    m = Mesh()
    poly = [(r0, -w0), (r1, -w1 + skew), (r1, w1 + skew), (r0, w0)]
    for i in range(n):
        a = phase + 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a)
        m.add(extrude([(x * c - y * s, x * s + y * c) for x, y in poly], z0, z1, mat))
    return m


def vanes(n, r0, r1, z0, z1, mat, w=0.35):
    m = Mesh()
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; c, s = math.cos(a), math.sin(a)
        poly = [(r0, -w), (r1, -w), (r1, w), (r0, w)]
        m.add(extrude([(x * c - y * s, x * s + y * c) for x, y in poly], z0, z1, mat))
    return m


# axial stations (local z, intake at top)
COMP_Z = [30.5, 26.5, 22.5, 18.5, 14.5]
COMP_TIP = [4.3, 4.1, 3.9, 3.7, 3.5]
HPT_Z = [-3.0, -6.8]
HPT_TIP = [3.7, 3.9]
LPT_Z = [-11.5, -14.8, -18.1]
LPT_TIP = [4.1, 4.4, 4.7]
CASE_OUT = 5.5


def core_r_in(z):
    """inner radius of the core gas path at axial position z (used for particle placement)."""
    pts = [(36, 4.6), (33, 4.5), (13, 3.7), (12, 4.0), (2.5, 4.0), (1.5, 3.9), (-9.5, 4.1), (-12, 4.3), (-19, 4.9),
           (-20, 4.7), (-27, 3.9), (-40, 3.9)]
    zs = [p[0] for p in reversed(pts)]; rs = [p[1] for p in reversed(pts)]
    return float(np.interp(z, zs, rs))


def build_static():
    out = []
    # nacelle (fan casing + bypass duct outer wall) and intake lip
    out.append((xform(ring(10.5, 11.5, 2.0, 41.5, 'case', inner_mat='steel'), R_HEAD), 'nacelle'))
    out.append((xform(ring(10.0, 12.0, 40.5, 42.5, 'white', n=40), R_HEAD), 'lip'))
    # core casing: stepped inner radius following the blade tips
    core = Mesh()
    core.add(ring(4.5, CASE_OUT, 31.5, 36.0, 'case', inner_mat='dsteel'))
    for i, (z, tip) in enumerate(zip(COMP_Z, COMP_TIP)):
        core.add(ring(tip + 0.2, CASE_OUT, z - 2.0, z + 2.0, 'case', inner_mat='dsteel'))
    core.add(ring(3.55, CASE_OUT, 11.5, 12.5, 'case', inner_mat='dsteel'))          # diffuser wall
    core.add(ring(4.55, 5.1, 1.5, 12.0, 'case', inner_mat='dsteel'))                # combustor outer casing
    core.add(ring(3.95, 4.15, 2.5, 11.5, 'dsteel', inner_mat='hot'))              # outer liner (glows)
    core.add(ring(4.0, CASE_OUT, -9.5, 1.5, 'case', inner_mat='dsteel'))            # HP turbine casing
    for z, tip in zip(LPT_Z, LPT_TIP):
        core.add(ring(tip + 0.2, CASE_OUT + 0.3, z - 1.65, z + 1.65, 'case', inner_mat='dsteel'))
    for k, (zt, rin) in enumerate(((-19.5, 4.7), (-22.0, 4.3), (-24.5, 3.9))):
        core.add(ring(rin, rin + 0.55, zt - 2.5, zt, 'steel' if k else 'case', inner_mat='dsteel'))
    out.append((xform(core, R_HEAD), 'core'))
    # combustor inner liner (full tube round the shaft), injectors
    inner = Mesh(); inner.add(ring(1.6, 1.9, 2.5, 11.5, 'copper', inner_mat='dsteel', cut=None))
    for i in range(8):
        a = 2 * math.pi * i / 8
        inner.add(cylinder(0.32, 11.0, 13.4, 'red', n=8, cx=3.0 * math.cos(a), cy=3.0 * math.sin(a)))
    out.append((xform(inner, R_HEAD), 'liner'))
    # stator vanes: compressor (between rotor discs), turbine nozzle guide vanes, fan outlet guide vanes
    vn = Mesh()
    for z, tip in zip(COMP_Z, COMP_TIP):
        vn.add(vanes(16, 2.1, tip + 0.2, z - 2.1, z - 1.1, 'dsteel'))
    for z, tip in zip((0.5, -4.9, -8.6), (3.9, HPT_TIP[0] + 0.2, HPT_TIP[1] + 0.2)):
        vn.add(vanes(14, 1.9, tip, z - 0.5, z + 0.5, 'brass', w=0.45))
    for z, tip in zip((-9.8, -13.2, -16.4), LPT_TIP):
        vn.add(vanes(14, 2.2, tip + 0.2, z - 0.45, z + 0.45, 'dsteel', w=0.45))
    vn.add(vanes(12, 5.5, 10.5, 33.2, 34.2, 'steel', w=0.4))
    out.append((xform(vn, R_HEAD), 'vanes'))
    # exhaust plug + support stand
    plug = Mesh()
    for k, (r, z0, z1) in enumerate(((2.0, -22.0, -19.5), (1.6, -24.0, -22.0), (1.1, -26.0, -24.0), (0.6, -27.5, -26.0))):
        plug.add(cylinder(r, z0, z1, 'dsteel', n=12))
    out.append((xform(plug, R_HEAD), 'plug'))
    out.append((box(-50, 50, -46, -42, -40, 40, 'wood'), 'bench'))
    out.append((box(-1.2, 1.2, -42, 28, -16.5, -13.0, 'dsteel'), 'pylon'))
    return out


def build_moving():
    mv = {}
    # ---- high-pressure spool: shaft, compressor discs+blades, HP turbine
    hp = Mesh()
    hp.add(cylinder(1.25, -9.0, 33.0, 'steel', n=12))
    hp.add(box(0.9, 1.6, -0.25, 0.25, -8.5, 32.5, 'red'))
    for z, tip in zip(COMP_Z, COMP_TIP):
        hp.add(cylinder(2.0, z - 1.0, z + 1.0, 'dsteel', n=16))
        hp.add(blades(22, 1.9, tip, 0.55, 0.95, z - 0.55, z + 0.55, 'steel', 0.45))
    for z, tip in zip(HPT_Z, HPT_TIP):
        hp.add(cylinder(2.0, z - 0.6, z + 0.6, 'copper', n=16))
        hp.add(blades(18, 1.9, tip, 0.28, 0.42, z - 0.5, z + 0.5, 'hot', 0.25))
        hp.add(blades(18, 2.0, tip + 0.05, 0.12, 0.2, z - 0.62, z + 0.62, 'air', 0.25 + 0.42 + 0.35))   # cooling-air film on the trailing edge
    mv['hp'] = hp
    # ---- low-pressure spool: fan + spinner, LP shaft, LP turbine
    lp = Mesh()
    lp.add(cylinder(0.8, -19.5, 38.0, 'gold', n=10))
    lp.add(cylinder(3.0, 35.4, 38.0, 'white', n=18))
    for r, z0, z1 in ((2.4, 38.0, 39.4), (1.6, 39.4, 40.6), (0.8, 40.6, 41.6)):
        lp.add(cylinder(r, z0, z1, 'white', n=14))
    lp.add(box(2.2, 3.0, -0.3, 0.3, 36.0, 39.0, 'red'))
    lp.add(blades(14, 2.8, 10.3, 0.35, 1.0, 36.0, 36.9, 'steel', 1.2))
    for z, tip in zip(LPT_Z, LPT_TIP):
        lp.add(cylinder(2.0, z - 0.6, z + 0.6, 'dsteel', n=16))
        lp.add(blades(20, 1.9, tip, 0.6, 0.85, z - 0.5, z + 0.5, 'copper', 0.4))
    mv['lp'] = lp
    return mv


STATIC = [(Part(m, i), name) for i, (m, name) in enumerate(build_static())]
MOV = {k: Part(m, 100 + i) for i, (k, m) in enumerate(build_moving().items())}


def frame_parts(s, fast, rng):
    I3 = np.eye(3); Z = np.zeros(3)
    ah = rng.uniform(0, 2 * math.pi) if fast else hp_angle(s)
    al = rng.uniform(0, 2 * math.pi) if fast else lp_angle(s)
    parts = [(p, I3, Z, None) for p, name in STATIC if name not in ('bench', 'pylon')] + \
            [(p, I3, Z, None) for p, name in STATIC if name in ('bench', 'pylon')]
    parts += [(MOV['hp'], R_HEAD @ rotz(ah), Z, None), (MOV['lp'], R_HEAD @ rotz(al), Z, None)]
    return parts, ah, al


# ------------------------------------------------------------------ shots
def ease(x):
    return _sm(x)


_T = T_STEPS
SHOTS = [
    (0.0, T_COLD, (0, 6.5, 0), (0, 6.0, 0), 24, 30, 6, 8, 30, 27),                         # cold open: combustor fire
    (T_COLD, T_TITLE, (0, 6, 0), (0, 6, 0), -18, -8, 8, 6, 104, 98),                       # title: whole engine
    (T_TITLE, _T[0], (0, 18, 0), (0, 34, 0), -8, -14, 8, 22, 100, 56),                      # push in to the fan
    (_T[0], _T[1], (0, 34, 0), (0, 33, 0), -14, 14, 24, 18, 56, 46),                        # SUCK: fan
    (_T[1], _T[2], (0, 22, 0), (0, 20, 0), 16, 34, 20, 14, 40, 32),                         # SQUEEZE: compressor
    (_T[2], _T[3], (0, 7, 0), (0, 6, 0), 30, 16, 12, 14, 34, 27),                           # BURN: combustor
    (_T[3], _T[4], (0, -6, 0), (0, -12, 0), -26, -10, 14, 12, 34, 30),                      # SPIN: turbines
    (_T[4], _T[5], (0, -18, 0), (0, -26, 0), 12, -14, 8, 6, 60, 52),                        # BLAST: nozzle
    (_T[5], T_UP + 1e-6, (0, -4.5, 0), (0, -4.8, 0), 28, 50, 20, 32, 24, 17),             # COOL: close on turbine blades
    (T_UP, T_END_RAMP - 0.2, (0, -4.8, 0), (0, 7, 0), 50, -10, 32, 6, 17, 100),           # pull back
    (T_END_RAMP - 0.2, DUR + 1e-6, (0, 7, 0), (0, 6.5, 0), -10, 24, 6, 6, 100, 30),         # push back into the fire (loop)
]
LOG_SHOTS = (2, 8, 9, 10)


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
