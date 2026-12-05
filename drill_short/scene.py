"""Dentist air-turbine drill cutaway: model (units = mm), timeline, synced mechanism state, cameras."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import (Mesh, Part, box, cylinder, extrude, gear_profile, Camera, MAT, _norm)

FPS = 30
DUR = 30.0
NFRAMES = int(DUR * FPS)
RPM = 400000.0
REV = RPM / 60.0          # 6,666.7 rev/s
BLADES = 12
SLOW = 1e-4               # 1/10,000


def speed(t):
    if t < 4.0:
        return 1.0
    if t < 6.2:
        u = (t - 4.0) / 2.2; u = u * u * (3 - 2 * u)
        return 10 ** (-4 * u)
    if t < 25.0:
        return SLOW
    if t < 25.7:   # spin back up
        u = (t - 25.0) / 0.7; u = u * u * (3 - 2 * u)
        return 10 ** (-4 * (1 - u))
    return 1.0


_TS = np.linspace(0, DUR, 300001)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


def rotor_angle(s):
    return -2 * math.pi * ((REV * s) % 1.0)   # clockwise seen from above


# ------------------------------------------------------------------ geometry helpers
R_HEAD = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # local z -> world y, local -y -> world +z (front)
TH = math.radians(65)
DIR = np.array([math.cos(TH), math.sin(TH), 0.0])
H0 = np.array([5.2, 0.5, 0.0])
R_HANDLE = np.array([[math.sin(TH), 0, math.cos(TH)], [-math.cos(TH), 0, math.sin(TH)], [0, -1, 0]], float)
CUT = (math.radians(-90 - 62), math.radians(-90 + 62))   # front wedge removed (cutaway)


def xform(m, R, t=(0, 0, 0)):
    V = np.array(m.V) @ R.T + np.asarray(t); N = np.array(m.N) @ R.T
    m.V = [tuple(v) for v in V]; m.N = [tuple(v) for v in N]
    return m


def ring(r_in, r_out, z0, z1, mat, n=48, cut=CUT, inner_mat=None, cut_mat='cut'):
    m = Mesh(); inner_mat = inner_mat or mat
    if cut is None:
        angs = np.linspace(0, 2 * math.pi, n + 1)
    else:
        angs = np.linspace(cut[1], cut[0] + 2 * math.pi, n + 1)
    for i in range(n):
        a, b = angs[i], angs[i + 1]; mid = (a + b) / 2
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        oa, ob = (r_out * ca, r_out * sa), (r_out * cb, r_out * sb)
        ia, ib = (r_in * ca, r_in * sa), (r_in * cb, r_in * sb)
        m.quad((*oa, z0), (*ob, z0), (*ob, z1), (*oa, z1), (math.cos(mid), math.sin(mid), 0), mat)
        if r_in > 0:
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


def sphere(r, mat, nlat=4, nlon=8, mat2=None):
    m = Mesh()
    for i in range(nlat):
        t0 = math.pi * i / nlat - math.pi / 2; t1 = math.pi * (i + 1) / nlat - math.pi / 2
        for j in range(nlon):
            p0 = 2 * math.pi * j / nlon; p1 = 2 * math.pi * (j + 1) / nlon
            P = lambda t, p: (r * math.cos(t) * math.cos(p), r * math.cos(t) * math.sin(p), r * math.sin(t))
            a, b, c, d = P(t0, p0), P(t0, p1), P(t1, p1), P(t1, p0)
            tm, pm = (t0 + t1) / 2, (p0 + p1) / 2
            n = (math.cos(tm) * math.cos(pm), math.cos(tm) * math.sin(pm), math.sin(tm))
            mt = mat2 if (mat2 and j % 2) else mat
            m.quad(a, b, c, d, n, mt)
    return m


def basis_for(d):
    d = _norm(d); a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    x = _norm(np.cross(a, d)); y = np.cross(d, x)
    return np.stack([x, y, d], 1)   # columns: local x,y,z -> world


def open_basis(d):
    """local z along d, local -y towards the viewer (+z world) so ring(cut=CUT) opens to the front."""
    d = _norm(d); zw = np.array([0, 0, 1.0])
    f = zw - (zw @ d) * d
    if np.linalg.norm(f) < 0.3:
        return None
    y = -_norm(f); x = np.cross(y, d)
    return np.stack([x, y, d], 1)


def pipe(points, r, mat, n=8, open_front=False):
    m = Mesh()
    P = [np.asarray(p, float) for p in points]
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a)
        B = open_basis(b - a) if open_front else None
        if B is not None:
            m.add(xform(ring(r * 0.65, r, -r * 0.3, L + r * 0.3, mat, n=12, inner_mat='dsteel', cut_mat=mat), B, a))
        else:
            c = cylinder(r, -r * 0.6, L + r * 0.6, mat, n=n)
            m.add(xform(c, basis_for(b - a), a))
    return m


def handle_point(u, off=(0, 0, 0)):
    return H0 + DIR * u + np.asarray(off, float)


SIDE = np.array([-math.sin(TH), math.cos(TH), 0.0])   # in-plane perpendicular to the handle
AIR_PATH = [handle_point(110, SIDE * 1.1 + [0, 0, -0.3]), handle_point(1.0, SIDE * 1.1 + [0, 0, -0.3]), (4.9, 0.0, -2.6), (3.9, 0.0, -0.9)]
WATER_PATH = [handle_point(110, SIDE * -1.1 + [0, 0, 0.2]), handle_point(1.0, SIDE * -1.1 + [0, 0, 0.2]), (5.9, -2.0, 1.6), (4.2, -4.4, 2.6)]
EXHAUST_PATH = [(2.6, 0.4, 1.6), (4.8, 0.6, 0.6), handle_point(4), handle_point(60)]
BUR_TIP = np.array([0.0, -15.5, 0.0])


def build_static():
    out = []
    head = Mesh()
    head.add(ring(4.4, 5.4, -3.4, 3.4, 'case', inner_mat='dsteel'))
    head.add(ring(0.95, 5.4, 3.4, 4.0, 'case'))
    head.add(ring(0.95, 5.4, -4.0, -3.4, 'case'))
    out.append((xform(head, R_HEAD), 'head'))
    for z0, z1 in ((1.6, 2.6), (-2.6, -1.6)):
        br = ring(1.75, 2.25, z0, z1, 'dsteel', n=24)
        for a in (0, 90, 180):
            st = box(2.2, 4.45, -0.25, 0.25, z0 + 0.2, z1 - 0.2, 'dsteel')
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            br.add(xform(st, np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])))
        out.append((xform(br, R_HEAD), f'race{z0}'))
    hd = Mesh()
    CH = (math.radians(-90 - 80), math.radians(-90 + 80))
    hd.add(ring(1.9, 2.4, 0, 16, 'case', n=24, inner_mat='dsteel', cut=CH))
    hd.add(ring(2.9, 3.6, 16, 19.5, 'dsteel', n=24, cut=CH))
    hd.add(ring(4.0, 4.6, 19.5, 72, 'case', n=32, inner_mat='dsteel', cut=CH))
    for k in range(8):
        u = 30 + k * 4
        hd.add(ring(4.55, 4.85, u, u + 1.6, 'dsteel', n=32, cut=CH))
    out.append((xform(hd, R_HANDLE, H0), 'handle'))
    hose = cylinder(3.4, 72, 170, 'hose', n=16)
    out.append((xform(hose, R_HANDLE, H0), 'hose'))
    out.append((pipe(AIR_PATH, 0.6, 'blue'), 'airtube'))
    out.append((pipe(WATER_PATH, 0.32, 'quartz'), 'watertube'))
    # tooth (molar) on gum on the bench
    tooth = Mesh()
    tooth.add(box(-6, 6, -22, -15.4, -5.5, 5.5, 'tooth'))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = sorted((sx * 2.3, sx * 5.8)); z0, z1 = sorted((sz * 1.6, sz * 5.3))
            tooth.add(box(x0, x1, -15.4, -14.3, z0, z1, 'tooth'))
    for x0, x1 in ((-5, -1.6), (1.6, 5)):
        tooth.add(extrude([(x0, -22), (x0 + 0.8, -29.5), (x1 - 0.8, -29.5), (x1, -22)][::-1], -3, 3, 'tooth'))
    out.append((tooth, 'tooth'))
    out.append((box(-1.5, 1.5, -15.42, -15.3, -1.5, 1.5, 'chip'), 'cavity'))
    out.append((box(-10, 10, -30, -23, -8, 8, 'gum'), 'gum'))
    out.append((box(-260, 260, -34, -30, -120, 120, 'wood'), 'bench'))
    return out


def build_moving():
    mv = {}
    rot = Mesh()
    rot.add(cylinder(1.3, -1.0, 1.0, 'steel', n=12))
    rot.add(cylinder(3.75, -1.15, -0.95, 'brass', n=24))
    blade = [(1.2, -0.22), (3.65, 0.35), (3.65, 0.8), (1.2, 0.22)]
    for i in range(BLADES):
        a = 2 * math.pi * i / BLADES; c, s = math.cos(a), math.sin(a)
        poly = [(x * c - y * s, x * s + y * c) for x, y in blade]
        rot.add(extrude(poly, -0.95, 0.9, 'brass'))
    rot.add(cylinder(0.75, -3.9, 3.0, 'steel', n=10))
    rot.add(box(0.5, 0.85, -0.2, 0.2, -3.9, 3.0, 'dsteel'))   # flat on the shaft so its spin is visible
    mv['rotor'] = rot
    bur = Mesh()
    bur.add(cylinder(0.8, -12.0, -3.9, 'steel', n=10))
    bur.add(box(0.55, 0.9, -0.22, 0.22, -11.5, -4.5, 'dsteel'))
    prof, _, _ = gear_profile(6, 0.2)
    bur.add(extrude(prof, -15.2, -12.0, 'gold'))
    bur.add(cylinder(0.4, -15.5, -15.2, 'gold', n=8))
    mv['bur'] = bur
    return mv


STATIC = [(Part(m, i), name) for i, (m, name) in enumerate(build_static())]
MOV = {k: Part(m, 100 + i) for i, (k, m) in enumerate(build_moving().items())}
N_BALLS = 8
CAGE = 0.39   # cage/ball-set orbits at ~0.39x shaft speed (ball diameter / pitch geometry)


def roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def frame_parts(s, fast, rng):
    I3 = np.eye(3); Z = np.zeros(3)
    a = rng.uniform(0, 2 * math.pi) if fast else rotor_angle(s)
    parts = [(p, I3, Z, None) for p, _ in STATIC]
    Rr = roty(a) @ R_HEAD
    parts.append((MOV['rotor'], Rr, Z, None))
    parts.append((MOV['bur'], Rr, Z, None))
    cage = a * CAGE
    for k, y in enumerate((2.1, -2.1)):
        for i in range(N_BALLS):
            th = cage + 2 * math.pi * i / N_BALLS
            pos = np.array([1.35 * math.cos(th), y, -1.35 * math.sin(th)])
            # balls also spin about their own axis (roll on the races); stripes show it
            spin = a * 1.6
            parts.append((_ball_part(k * N_BALLS + i), roty(spin) @ R_HEAD, pos, None))
    return parts, a


_BALLS = {}


def _ball_part(i):
    if i not in _BALLS:
        _BALLS[i] = Part(_ball_mesh(), 200 + i)
    return _BALLS[i]


_BM = None


def _ball_mesh():
    global _BM
    if _BM is None:
        _BM = sphere(0.38, 'steel', mat2='case')
    return _BM


# ------------------------------------------------------------------ shots
def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


SHOTS = [
    (0.0, 3.5, (14, 33, 0), (14, 31, 0), -22, -12, 10, 8, 170, 158),          # A title, real speed
    (3.5, 7.0, (10, 20, 0), (2, -1, 0), -12, 24, 10, 28, 120, 34),            # B push in, slow down
    (7.0, 10.5, (10.5, 12.5, -0.8), (8.6, 8.4, -0.8), -4, 8, 8, 12, 30, 25),  # C air rushes down the neck
    (10.5, 14.0, (0.8, 0.2, 0), (0.6, 0.0, 0), 34, 12, 52, 42, 22, 17),        # D turbine from above
    (14.0, 17.5, (0, 1.2, 0), (0, 0.6, 0), -18, -42, 26, 16, 17, 13.5),        # E ball bearings
    (17.5, 21.0, (0, -13.3, 0), (0, -13.8, 0), 22, 2, 10, 20, 17, 12.5),       # F bur cutting
    (21.0, 25.0, (1.5, -9.5, 1.0), (1.0, -11.0, 1.0), -28, -12, 14, 18, 30, 23),  # G water spray
    (25.0, 30.0, (6, -6, 0), (14, 31, 0), 30, 0, 18, 8, 45, 170),             # H pull back, final fact
]


def shot_index(t):
    for i, sh in enumerate(SHOTS):
        if sh[0] <= t < sh[1]:
            return i
    return len(SHOTS) - 1


def camera_at(t):
    i = shot_index(t); t0, t1, A, B, y0, y1, p0, p1, d0, d1 = SHOTS[i]
    x = (t - t0) / (t1 - t0)
    u = ease(x) * 0.85 + 0.15 * x
    if i == 1 or i == 7:   # big push/pull: move distance on a log curve so it feels even
        dist = d0 * (d1 / d0) ** u
    else:
        dist = d0 + (d1 - d0) * u
    tgt = np.array(A, float) + (np.array(B, float) - np.array(A, float)) * u
    yaw = math.radians(y0 + (y1 - y0) * u); pit = math.radians(p0 + (p1 - p0) * u)
    pos = tgt + dist * np.array([math.sin(yaw) * math.cos(pit), math.sin(pit), math.cos(yaw) * math.cos(pit)])
    return Camera(pos, tgt, 40.0), yaw
