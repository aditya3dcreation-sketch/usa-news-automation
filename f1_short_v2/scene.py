"""F1 V6 engine cutaway: model, timeline, synced mechanism (crank -> pistons -> valves -> cams), cameras.
Coordinates: x right, y up, z toward viewer. Crankshaft axis = z. Banks at +-45 deg from vertical (90 deg V).
Bank-local coordinates (l, u, w): l = lateral (outward), u = along the cylinder axis, w = world z."""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'quartz_short'))
from engine import Mesh, Part, box, cylinder, extrude, Camera, _norm

FPS = 30
RPM = 15000.0
REV = RPM / 60.0              # 250 rev/s
SLOW = 1.0 / 250.0            # in slow-mo the engine turns exactly once per second
PERIOD = 2.0 / REV            # sim time of one 720-degree engine cycle

# ---- v2 timeline (retention edit): cold open -> title -> short slow-down -> 5 quick steps -> reveal -> loop
T_COLD, T_TITLE = 1.4, 3.2            # cold-open BANG ends / title card ends (real speed from T_COLD)
RAMP_DN, RAMP_UP, RAMP_END = 0.9, 0.7, 0.6
STEP_D = [1.5833, 2.0, 1.9167, 2.0, 2.4]    # AIR, BANG, CRANK, EXHAUST, ORBIT  (chosen so each starts on its stroke)


def _ramp_int(T, down):
    x = np.linspace(0, 1, 20001); u = x * x * (3 - 2 * x)
    v = 10 ** (math.log10(SLOW) * (u if down else 1 - u))
    return float(np.trapezoid(v, x * T)) if hasattr(np, 'trapezoid') else float(np.trapz(v, x * T))


_RD, _RU, _RE = _ramp_int(RAMP_DN, True), _ramp_int(RAMP_UP, False), _ramp_int(RAMP_END, True)
S0 = 255.0 / 360.0 / REV              # t=0: front-left cylinder is 0.5 s from its spark
# (1) AIR shot starts exactly when the front-right cylinder begins its intake stroke
_r0 = 240.0 / 360.0 / REV
_n = round((T_TITLE - T_COLD - (_r0 - T_COLD * SLOW - _RD)) / PERIOD)
T_RAMP = T_COLD + (_r0 + _n * PERIOD - T_COLD * SLOW - _RD)
T1 = T_RAMP + RAMP_DN
_S_T1 = T_COLD * SLOW + (T_RAMP - T_COLD) + _RD
T_UP = T1 + sum(STEP_D)
# (2) the loop closes exactly: the video ends with the engine at the same crank angle it started with
_X = _S_T1 + SLOW * (T_UP - T1) + _RU + _RE
_m = round((21.4 - (T_UP + RAMP_UP) + _X) / PERIOD)
T_END_RAMP = T_UP + RAMP_UP + (_m * PERIOD - _X)
DUR = T_END_RAMP + RAMP_END
NFRAMES = int(round(DUR * FPS))
T_STEPS = [T1]
for _d in STEP_D:
    T_STEPS.append(T_STEPS[-1] + _d)      # T_STEPS[i] = start of step i; last = T_UP


def speed(t):
    if t < T_COLD:
        return SLOW
    if t < T_RAMP:
        return 1.0
    if t < T1:
        u = (t - T_RAMP) / RAMP_DN; u = u * u * (3 - 2 * u)
        return 10 ** (math.log10(SLOW) * u)
    if t < T_UP:
        return SLOW
    if t < T_UP + RAMP_UP:
        u = (t - T_UP) / RAMP_UP; u = u * u * (3 - 2 * u)
        return 10 ** (math.log10(SLOW) * (1 - u))
    if t < T_END_RAMP:
        return 1.0
    u = min((t - T_END_RAMP) / RAMP_END, 1.0); u = u * u * (3 - 2 * u)
    return 10 ** (math.log10(SLOW) * u)


_TS = np.linspace(0, DUR, int(DUR * 12000) + 1)
_V = np.array([speed(t) for t in _TS])
_CUM = np.concatenate([[0], np.cumsum((_V[1:] + _V[:-1]) / 2 * np.diff(_TS))])


def sim_time(t):
    return float(np.interp(t, _TS, _CUM))


def crank_deg(s):
    return 360.0 * REV * (s + S0)


# ------------------------------------------------------------------ engine dimensions (cm-ish units)
BORE_R = 4.0
CR = 2.65                   # crank radius (stroke 5.3)
ROD = 10.5
SPACING = 10.6
ZK = [(k - 1) * SPACING for k in range(3)]
PIN_DEG = [0, 120, 240]
SEAT_U = 16.5
HEAD_TOP = 28.0
CAM_U = 25.5
CAM_RB, CAM_H, CAM_HALF = 1.5, 1.0, 48.0
VALVE_L = 1.9
S45 = math.sqrt(0.5)
# (bank sign, pin index) -> cycle position at which the cylinder fires (crank degrees mod 720)
FIRE = {(1, 0): 45, (1, 2): 165, (1, 1): 285, (-1, 2): 435, (-1, 1): 555, (-1, 0): 675}
CYLS = [(sg, k) for sg in (1, -1) for k in (2, 1, 0)]       # front cylinders first


def bank_vecs(sg):
    d = np.array([sg * S45, S45, 0.0])
    m = np.array([sg * S45, -S45, 0.0])                      # outward lateral
    return d, m


def B_pl(sg):
    d, m = bank_vecs(sg)
    return np.stack([m, d, np.array([0, 0, 1.0])], 1)       # local (l,u,w) -> world


def bank_pt(sg, l, u, z=0.0):
    d, m = bank_vecs(sg)
    return l * m + u * d + np.array([0, 0, z])


def basis(z, xhint):
    z = _norm(z); y = _norm(np.cross(z, xhint)); x = np.cross(y, z)
    return np.stack([x, y, z], 1)


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def xform(m, R, t=(0, 0, 0)):
    V = np.array(m.V) @ np.asarray(R).T + np.asarray(t); N = np.array(m.N) @ np.asarray(R).T
    m.V = [tuple(v) for v in V]; m.N = [tuple(v) for v in N]
    return m


def swap_to_u(m):
    """mesh built with its axis along z -> axis along local u (y); (x,y,z) -> (l,u,w) = (x,z,y)."""
    V = np.array(m.V)[:, [0, 2, 1]]; N = np.array(m.N)[:, [0, 2, 1]]
    m.V = [tuple(v) for v in V]; m.N = [tuple(v) for v in N]
    return m


def place(m, sg, zk):
    return xform(m, B_pl(sg), (0, 0, zk))


def ring(r_in, r_out, z0, z1, mat, n=24, cut=None, inner_mat=None, cut_mat='cut'):
    m = Mesh(); inner_mat = inner_mat or mat
    angs = np.linspace(cut[1], cut[0] + 2 * math.pi, n + 1) if cut else np.linspace(0, 2 * math.pi, n + 1)
    for i in range(n):
        a, b = angs[i], angs[i + 1]; mid = (a + b) / 2
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        oa, ob = (r_out * ca, r_out * sa), (r_out * cb, r_out * sb)
        ia, ib = (r_in * ca, r_in * sa), (r_in * cb, r_in * sb)
        m.quad((*oa, z0), (*ob, z0), (*ob, z1), (*oa, z1), (math.cos(mid), math.sin(mid), 0), mat)
        m.quad((*ib, z0), (*ia, z0), (*ia, z1), (*ib, z1), (-math.cos(mid), -math.sin(mid), 0), inner_mat)
        m.quad((*ia, z1), (*oa, z1), (*ob, z1), (*ib, z1), (0, 0, 1), mat)
        m.quad((*ia, z0), (*ib, z0), (*ob, z0), (*oa, z0), (0, 0, -1), mat)
    if cut:
        for a, sgn in ((angs[0], -1), (angs[-1], 1)):
            ca, sa = math.cos(a), math.sin(a)
            o, i_ = (r_out * ca, r_out * sa), (r_in * ca, r_in * sa)
            nrm = (-sa * sgn, ca * sgn, 0)
            if sgn < 0:
                m.quad((*i_, z0), (*o, z0), (*o, z1), (*i_, z1), nrm, cut_mat)
            else:
                m.quad((*o, z0), (*i_, z0), (*i_, z1), (*o, z1), nrm, cut_mat)
    return m


def pipe(points, r, mat, n=8):
    m = Mesh(); P = [np.asarray(p, float) for p in points]
    for a, b in zip(P[:-1], P[1:]):
        L = np.linalg.norm(b - a)
        hint = np.array([0, 0, 1.0]) if abs(_norm(b - a)[2]) < 0.9 else np.array([1.0, 0, 0])
        m.add(xform(cylinder(r, -r * 0.6, L + r * 0.6, mat, n=n), basis(b - a, hint), a))
    return m


# ------------------------------------------------------------------ paths for gas flow / pipes
def exhaust_path(sg, k):
    z = ZK[k]
    pts = [bank_pt(sg, VALVE_L, 17.2, z), bank_pt(sg, VALVE_L, 19.5, z), bank_pt(sg, 7.0, 19.5, z), bank_pt(sg, 9.0, 15.0, z)]
    x = pts[-1][0]
    pts += [np.array([x, -3.0, z]), np.array([x + sg * 9.0, -3.0, z])]
    return pts


def intake_path(sg, k):
    z = ZK[k]
    return [np.array([sg * 8.0, 22.5, z]), bank_pt(sg, -6.5, 20.5, z), bank_pt(sg, -VALVE_L, 20.5, z), bank_pt(sg, -VALVE_L, 17.0, z)]


# ------------------------------------------------------------------ static model
def crank_mesh():
    m = Mesh()
    m.add(cylinder(1.5, -16.0, 16.0, 'steel', n=12))
    for k in range(3):
        psi = math.radians(PIN_DEG[k]); px, py = CR * math.sin(psi), CR * math.cos(psi)
        m.add(cylinder(1.9, ZK[k] - 4.0, ZK[k] + 4.0, 'gold', n=12, cx=px, cy=py))
        for zs in (-3.9, 3.9):
            pts = []
            for i in range(40):
                phi = 2 * math.pi * i / 40            # angle from +y clockwise, like the pin
                rad = 2.3
                # pin tab (circle of radius 2.1 around the pin)
                s_, c_ = math.sin(phi), math.cos(phi)
                A = CR * c_
                disc = 2.1 ** 2 - (CR * s_) ** 2
                if disc > 0 and c_ > 0:
                    rad = max(rad, A + math.sqrt(disc))
                dphi = abs((phi - math.pi + math.pi) % (2 * math.pi) - math.pi)  # distance from the pin direction
                ang_from_opp = abs(((phi - math.pi) + math.pi) % (2 * math.pi) - math.pi)
                if ang_from_opp < math.radians(62):
                    rad = max(rad, 4.5 - 1.2 * (ang_from_opp / math.radians(62)) ** 2)
                pts.append((rad * s_, rad * c_))
            pts = pts[::-1]                                # CCW order for extrude
            m.add(extrude(pts, ZK[k] + zs - 0.55, ZK[k] + zs + 0.55, 'copper'))
    return m


def piston_mesh():
    m = Mesh()
    m.add(swap_to_u(cylinder(3.9, -2.6, 2.4, 'steel', n=16, side_mat='case')))
    for u in (1.3, 0.5):
        m.add(swap_to_u(cylinder(3.97, u, u + 0.25, 'dsteel', n=16)))
    return m


def rod_mesh():
    m = Mesh()
    m.add(box(-1.4, 1.4, -0.85, 0.85, 1.4, ROD - 1.2, 'case'))
    m.add(box(-1.5, 1.5, -2.3, 2.3, -2.0, 1.8, 'case'))
    m.add(box(-1.5, 1.5, -1.3, 1.3, ROD - 1.5, ROD + 0.4, 'case'))
    return m


def valve_mesh(mat):
    m = Mesh()
    m.add(swap_to_u(cylinder(1.5, -0.3, 0.0, mat, n=12)))
    m.add(swap_to_u(cylinder(0.28, 0.0, 7.4, 'steel', n=8)))
    m.add(swap_to_u(cylinder(0.9, 6.9, 7.4, 'dsteel', n=10)))
    return m


def cam_mesh(mat):
    pts = []
    for i in range(40):
        ph = math.radians(-180 + 360 * i / 40)
        pts.append(((CAM_RB + CAM_H * bump(math.degrees(ph))) * math.cos(ph), (CAM_RB + CAM_H * bump(math.degrees(ph))) * math.sin(ph)))
    return extrude(pts, -0.8, 0.8, mat)


def bump(delta_deg):
    d = (delta_deg + 180) % 360 - 180
    if abs(d) >= CAM_HALF:
        return 0.0
    return 0.5 * (1 + math.cos(math.pi * d / CAM_HALF))


def build_static():
    out = []
    out.append((box(-14, 14, -12.5, -5.0, -17.5, 16.5, 'dsteel'), 'sump'))
    sup = Mesh()
    for zz in (-15.9, -5.3, 5.3, 15.9):
        sup.add(box(-2.4, 2.4, -5.0, -0.9, zz - 0.8, zz + 0.8, 'case'))
    out.append((sup, 'mains'))
    out.append((box(-200, 200, -17, -12.5, -90, 90, 'wood'), 'bench'))
    out.append((box(-8, 8, 21.5, 25.0, -16.8, 12.2, 'dsteel'), 'airbox'))
    for sg in (1, -1):
        for k in range(3):
            zk = ZK[k]
            sl = swap_to_u(ring(BORE_R, 5.0, 5.0, SEAT_U, 'case', n=24, cut=(math.radians(20), math.radians(160)), inner_mat='dsteel'))
            hd = Mesh()
            hd.add(box(-5.2, 5.2, SEAT_U, HEAD_TOP, -5.0, -0.45, 'cut', 'dsteel'))
            plug = swap_to_u(cylinder(0.45, SEAT_U - 0.2, 21.0, 'white', n=8))
            plug.add(swap_to_u(cylinder(0.3, SEAT_U - 0.5, SEAT_U - 0.2, 'gold', n=8)))
            for sh in (-VALVE_L, VALVE_L):
                hd.add(box(sh - 0.55, sh + 0.55, CAM_U - 0.6, CAM_U + 0.6, -5.0, -0.45, 'dsteel'))
            out.append((place(sl, sg, zk), f'sleeve{sg}{k}'))
            out.append((place(hd, sg, zk), f'head{sg}{k}'))
            out.append((place(plug, sg, zk), f'plug{sg}{k}'))
            out.append((pipe(exhaust_path(sg, k), 1.05, 'copper'), f'exh{sg}{k}'))
            out.append((pipe(intake_path(sg, k), 0.85, 'air'), f'int{sg}{k}'))
        for sh in (-VALVE_L, VALVE_L):
            out.append((place(cylinder(0.7, -15.5, 15.5, 'steel', n=10, cx=sh, cy=CAM_U), sg, 0.0), f'camshaft{sg}{sh}'))
    return out


def build_moving():
    return dict(crank=crank_mesh(), piston=piston_mesh(), rod=rod_mesh(), vint=valve_mesh('blue'), vexh=valve_mesh('copper'),
                camint=cam_mesh('gold'), camexh=cam_mesh('brass'))


STATIC = [(Part(m, i), name) for i, (m, name) in enumerate(build_static())]
_mv = build_moving()
MOV = {k: Part(m, 100 + i) for i, (k, m) in enumerate(_mv.items())}
PIST = [Part(_mv['piston'], 200 + i) for i in range(6)]
RODS = [Part(_mv['rod'], 220 + i) for i in range(6)]
VINT = [Part(_mv['vint'], 240 + i) for i in range(6)]
VEXH = [Part(_mv['vexh'], 260 + i) for i in range(6)]
CINT = [Part(_mv['camint'], 280 + i) for i in range(6)]
CEXH = [Part(_mv['camexh'], 300 + i) for i in range(6)]


def pin_xy(k, theta_deg):
    psi = math.radians(theta_deg + PIN_DEG[k])
    return np.array([CR * math.sin(psi), CR * math.cos(psi)])


def piston_s(sg, k, theta_deg):
    d, _ = bank_vecs(sg); c = pin_xy(k, theta_deg)
    a = c @ d[:2]; b = c[0] * d[1] - c[1] * d[0]
    return a + math.sqrt(ROD ** 2 - b * b)


def omega(sg, k, theta_deg):
    return (theta_deg - FIRE[(sg, k)] + 360.0) % 720.0


def cam_phase(w, peak):
    return -90.0 + (w - peak) / 2.0


def valve_lifts(w):
    pi_ = CAM_H * bump(-90.0 - cam_phase(w, 90.0))
    pe = CAM_H * bump(-90.0 - cam_phase(w, 630.0))
    return pi_, pe


def frame_parts(theta, fast):
    I3 = np.eye(3); Z = np.zeros(3)
    parts = [(p, I3, Z, None) for p, _ in STATIC]
    parts.append((MOV['crank'], rotz(-math.radians(theta)), Z, None))
    info = []
    for idx, (sg, k) in enumerate(CYLS):
        zk = ZK[k]; d, m = bank_vecs(sg); Bp = B_pl(sg)
        s = piston_s(sg, k, theta); c = pin_xy(k, theta)
        p = s * d[:2]; e = p - c; e = np.array([e[0], e[1], 0.0]) / ROD
        w = omega(sg, k, theta)
        li, le = valve_lifts(w)
        parts.append((PIST[idx], Bp, s * d + np.array([0, 0, zk]), None))
        parts.append((RODS[idx], basis(e, np.array([0, 0, 1.0])), np.array([c[0], c[1], zk + sg * 1.8]), None))
        parts.append((VINT[idx], Bp, Bp @ np.array([-VALVE_L, SEAT_U - li, 0]) + np.array([0, 0, zk]), None))
        parts.append((VEXH[idx], Bp, Bp @ np.array([VALVE_L, SEAT_U - le, 0]) + np.array([0, 0, zk]), None))
        parts.append((CINT[idx], Bp @ rotz(math.radians(cam_phase(w, 90.0))), Bp @ np.array([-VALVE_L, CAM_U, 0]) + np.array([0, 0, zk]), None))
        parts.append((CEXH[idx], Bp @ rotz(math.radians(cam_phase(w, 630.0))), Bp @ np.array([VALVE_L, CAM_U, 0]) + np.array([0, 0, zk]), None))
        info.append((sg, k, s, w))
    return parts, info


# ------------------------------------------------------------------ shots
def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


COLD_CAM = ((-11, 12, 10.6), 14, 12, 44)      # cold-open view == last frame of the video (seamless loop)
_T = T_STEPS
SHOTS = [
    (0.0, T_COLD, (-11, 12, 10.6), (-11, 12.5, 10.6), 14, 20, 12, 14, 44, 40),
    (T_COLD, T_TITLE, (0, 24, 0), (0, 24, 0), -18, -8, 10, 8, 140, 130),
    (T_TITLE, _T[0], (0, 22, 2), (11, 12, 10.6), -8, -10, 8, 10, 130, 50),
    (_T[0], _T[1], (11, 12, 10.6), (12, 13, 10.6), -12, -26, 10, 16, 50, 44),
    (_T[1], _T[2], (-11, 12, 10.6), (-11, 13, 10.6), 14, 28, 12, 18, 50, 44),
    (_T[2], _T[3], (0, 3, 6), (0, 3, 6), -10, 12, 6, 10, 58, 50),
    (_T[3], _T[4], (16, 6, 10.6), (20, 3, 10.6), -20, -5, 14, 10, 52, 44),
    (_T[4], _T[5], (0, 10, 0), (0, 10, 0), 40, -30, 22, 14, 125, 110),
    (_T[5], DUR - 2.2, (0, 24, 0), (0, 24, 0), -30, -10, 14, 10, 110, 135),
    (DUR - 2.2, DUR + 1e-6, (0, 24, 0), (-11, 12, 10.6), -10, 14, 10, 12, 135, 44),
]
LOG_SHOTS = (2, 9)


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
