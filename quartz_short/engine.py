"""Tiny software renderer: flat-shaded triangles -> palette + ordered dither -> 1px outlines.
Renders at 270x480 so every frame reads as chunky pixel art when scaled 4x."""
import math
import numpy as np

W, H = 270, 480

def hexrgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

# Small palette: every material is a 4-step ramp (dark -> light).
RAMPS = {
    'steel':  ['#262c40', '#46506a', '#7a87a4', '#c4cee2'],
    'dsteel': ['#181c2c', '#2c3348', '#48526c', '#6c7894'],
    'brass':  ['#5a3a12', '#9a6a1e', '#d9a637', '#ffe27a'],
    'gold':   ['#6a4a10', '#b08020', '#e8c040', '#fff0a0'],
    'copper': ['#4a1e10', '#8a3b1a', '#c8642a', '#f0a060'],
    'copper2':['#3a160c', '#6e2c14', '#a84e20', '#d88048'],
    'hot':    ['#c8642a', '#f0a060', '#ffd060', '#fff4c0'],
    'quartz': ['#1f4a5a', '#3f8fa0', '#8fd6e0', '#e8ffff'],
    'chip':   ['#101018', '#1e1e2a', '#323246', '#4c4c66'],
    'ledoff': ['#2a0c14', '#3e1220', '#561a2c', '#6e2238'],
    'ledon':  ['#ff4060', '#ff6a80', '#ff9aa8', '#ffd0d8'],
    'red':    ['#5a0f18', '#a01c2c', '#e0404a', '#ff8a8a'],
    'blue':   ['#10204a', '#1c3a8a', '#3a6ae0', '#8ab0ff'],
    'wood':   ['#2e1c0e', '#4e3018', '#7a4c26', '#a87040'],
    'white':  ['#6a7288', '#a8b0c4', '#dde4f0', '#ffffff'],
    'pcb':    ['#0c2418', '#163e2a', '#22603e', '#3c8c5c'],
    'cut':    ['#4a1010', '#7a1c1c', '#b03028', '#d85040'],
    'case':   ['#30364a', '#555f7a', '#8d99b6', '#d6def0'],
    'tooth':  ['#8a7f6a', '#c8bfa8', '#ece6d6', '#ffffff'],
    'gum':    ['#5a1a2a', '#a03050', '#d86080', '#f4a0b0'],
    'hose':   ['#14161e', '#22252f', '#343846', '#4c5164'],
    'air':    ['#3a6ae0', '#5a8af0', '#8ab0ff', '#d0e0ff'],
    'cash':   ['#2e6a3a', '#4f9a56', '#8fd08a', '#d4f5c4'],
    'cashlt': ['#4a8a52', '#7cc07a', '#b8e8a8', '#f0ffe0'],
}
MAT_NAMES = list(RAMPS.keys())
MAT = {n: i for i, n in enumerate(MAT_NAMES)}
RAMP_RGB = np.array([[hexrgb(c) for c in RAMPS[n]] for n in MAT_NAMES], dtype=np.uint8)
OUTLINE = np.array(hexrgb('#06070f'), dtype=np.uint8)

BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
BAYER = np.tile(BAYER4, (H // 4 + 1, W // 4 + 1))[:H, :W]


class Mesh:
    def __init__(self):
        self.V = []; self.T = []; self.N = []; self.M = []

    def tri(self, a, b, c, n, mat):
        base = len(self.V)
        self.V += [a, b, c]
        self.T.append((base, base + 1, base + 2))
        self.N.append(n); self.M.append(MAT[mat] if isinstance(mat, str) else mat)

    def quad(self, a, b, c, d, n, mat):
        self.tri(a, b, c, n, mat); self.tri(a, c, d, n, mat)

    def add(self, other):
        base = len(self.V)
        self.V += other.V
        self.T += [(a + base, b + base, c + base) for a, b, c in other.T]
        self.N += other.N; self.M += other.M
        return self

    def arrays(self):
        return (np.array(self.V, float), np.array(self.T, int),
                np.array(self.N, float), np.array(self.M, int))


def _norm(v):
    v = np.asarray(v, float); n = np.linalg.norm(v)
    return v / n if n > 0 else v


def extrude(poly, z0, z1, mat, side_mat=None, cap=True):
    """poly: CCW list of (x,y). Fan-capped from centroid (poly must be star-shaped)."""
    m = Mesh(); side_mat = side_mat or mat
    P = np.asarray(poly, float); k = len(P)
    c = P.mean(axis=0)
    for i in range(k):
        a, b = P[i], P[(i + 1) % k]
        d = b - a
        n = _norm([d[1], -d[0], 0])
        m.quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1), n, side_mat)
        if cap:
            m.tri((c[0], c[1], z1), (a[0], a[1], z1), (b[0], b[1], z1), (0, 0, 1), mat)
            m.tri((c[0], c[1], z0), (b[0], b[1], z0), (a[0], a[1], z0), (0, 0, -1), mat)
    return m


def annulus(outer, inner, z0, z1, mat, side_mat=None, inner_mat=None):
    """outer/inner: CCW point lists of equal length (matched by angle)."""
    m = Mesh(); side_mat = side_mat or mat; inner_mat = inner_mat or side_mat
    O = np.asarray(outer, float); I = np.asarray(inner, float); k = len(O)
    for i in range(k):
        a, b = O[i], O[(i + 1) % k]; d = b - a
        m.quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1), _norm([d[1], -d[0], 0]), side_mat)
        p, q = I[i], I[(i + 1) % k]; d = q - p
        m.quad((q[0], q[1], z0), (p[0], p[1], z0), (p[0], p[1], z1), (q[0], q[1], z1), _norm([-d[1], d[0], 0]), inner_mat)
        m.quad((p[0], p[1], z1), (a[0], a[1], z1), (b[0], b[1], z1), (q[0], q[1], z1), (0, 0, 1), mat)
        m.quad((p[0], p[1], z0), (q[0], q[1], z0), (b[0], b[1], z0), (a[0], a[1], z0), (0, 0, -1), mat)
    return m


def box(x0, x1, y0, y1, z0, z1, mat, side_mat=None):
    return extrude([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, side_mat)


def circle(r, n, cx=0, cy=0, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def cylinder(r, z0, z1, mat, n=16, side_mat=None, cx=0, cy=0):
    return extrude(circle(r, n, cx, cy, math.pi / n), z0, z1, mat, side_mat)


def gear_profile(N, module):
    r = module * N / 2.0; ra = r + module * 0.9; rf = r - module * 1.1
    pts = []; p = 2 * math.pi / N
    for i in range(N):
        a = i * p
        pts += [(rf, a - 0.30 * p), (ra, a - 0.14 * p), (ra, a + 0.14 * p), (rf, a + 0.30 * p)]
    return [(rr * math.cos(a), rr * math.sin(a)) for rr, a in pts], [a for _, a in pts], rf


def pinion(N, module, z0, z1, mat='steel'):
    prof, _, _ = gear_profile(N, module)
    return extrude(prof, z0, z1, mat)


def wheel(N, module, z0, z1, mat='brass', spokes=4, hub=0.7):
    prof, angs, rf = gear_profile(N, module)
    rin = rf - 0.55
    inner = [(rin * math.cos(a), rin * math.sin(a)) for a in angs]
    m = annulus(prof, inner, z0, z1, mat)
    for s in range(spokes):
        a = 2 * math.pi * s / spokes + math.pi / 4
        sp = box(hub * 0.6, rin + 0.05, -0.22, 0.22, z0 + 0.02, z1 - 0.02, mat)
        V = np.array(sp.V); c, s_ = math.cos(a), math.sin(a)
        V = np.stack([V[:, 0] * c - V[:, 1] * s_, V[:, 0] * s_ + V[:, 1] * c, V[:, 2]], 1)
        Nn = np.array(sp.N); Nn = np.stack([Nn[:, 0] * c - Nn[:, 1] * s_, Nn[:, 0] * s_ + Nn[:, 1] * c, Nn[:, 2]], 1)
        sp.V = [tuple(v) for v in V]; sp.N = [tuple(v) for v in Nn]
        m.add(sp)
    m.add(cylinder(hub, z0 - 0.05, z1 + 0.05, mat, n=12))
    return m


def bent_bar(y_root, y_tip, x_c, w, z0, z1, disp, mat, rings=6, tip_mat=None):
    """Vertical bar (tine) from y_root down to y_tip, tip displaced in x by disp (cantilever ~t^2)."""
    m = Mesh()
    ys = np.linspace(y_root, y_tip, rings)
    offs = [disp * (i / (rings - 1)) ** 2 for i in range(rings)]
    for i in range(rings - 1):
        ya, yb = ys[i], ys[i + 1]; oa, ob = offs[i], offs[i + 1]
        xa0, xa1 = x_c - w / 2 + oa, x_c + w / 2 + oa
        xb0, xb1 = x_c - w / 2 + ob, x_c + w / 2 + ob
        mt = tip_mat if (tip_mat and i >= rings - 2) else mat
        m.quad((xa0, ya, z1), (xb0, yb, z1), (xb1, yb, z1), (xa1, ya, z1), (0, 0, 1), mt)      # front
        m.quad((xa1, ya, z0), (xb1, yb, z0), (xb0, yb, z0), (xa0, ya, z0), (0, 0, -1), mt)
        m.quad((xa0, ya, z0), (xb0, yb, z0), (xb0, yb, z1), (xa0, ya, z1), (-1, 0, 0), mt)
        m.quad((xa1, ya, z1), (xb1, yb, z1), (xb1, yb, z0), (xa1, ya, z0), (1, 0, 0), mt)
    xb0, xb1 = x_c - w / 2 + offs[-1], x_c + w / 2 + offs[-1]
    m.quad((xb0, y_tip, z0), (xb1, y_tip, z0), (xb1, y_tip, z1), (xb0, y_tip, z1), (0, -1, 0), tip_mat or mat)
    return m


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


class Part:
    def __init__(self, mesh, pid):
        self.V, self.T, self.N, self.M = mesh.arrays()
        self.pid = pid


# ---------------------------------------------------------------- camera
class Camera:
    def __init__(self, pos, target, fov_deg=40.0):
        self.pos = np.asarray(pos, float); self.target = np.asarray(target, float)
        f = _norm(self.target - self.pos)
        r = _norm(np.cross(f, [0, 1, 0])); u = np.cross(r, f)
        self.R = np.stack([r, u, -f])  # world -> cam
        self.f = 1.0 / math.tan(math.radians(fov_deg) / 2)

    def to_cam(self, P):
        return (P - self.pos) @ self.R.T

    def project(self, Pc):
        z = -Pc[..., 2]
        sx = W / 2 + Pc[..., 0] / z * self.f * H / 2
        sy = H / 2 - Pc[..., 1] / z * self.f * H / 2
        return sx, sy, z


LIGHT = _norm([-0.45, 0.75, 0.6])


def shade_vertex(Nw, Pw):
    d = np.clip((Nw * LIGHT).sum(-1), 0, 1)
    spot = np.exp(-((Pw[..., 0] + 6) ** 2 + (Pw[..., 1] - 10) ** 2) / 500.0)
    return np.clip(0.22 + 0.62 * d * (0.7 + 0.45 * spot) + 0.12 * spot, 0, 1)


def render(parts_xf, cam, bg):
    """parts_xf: list of (Part, R, t, mat_override_map or None). Returns rgb, zbuf, idbuf."""
    zbuf = np.full((H, W), np.inf); idb = np.full((H, W), -1, int)
    ibuf = np.zeros((H, W)); mbuf = np.zeros((H, W), int)
    allP = []; allN = []; allM = []; allID = []
    for part, R, t, mmap in parts_xf:
        V = part.V @ R.T + t
        Nw = part.N @ R.T
        P = V[part.T]  # (m,3,3)
        M = part.M
        if mmap:
            M = M.copy()
            for a, b in mmap.items():
                M[part.M == MAT[a]] = MAT[b]
        allP.append(P); allN.append(Nw); allM.append(M); allID.append(np.full(len(M), part.pid))
    P = np.concatenate(allP); Nw = np.concatenate(allN); Mt = np.concatenate(allM); ID = np.concatenate(allID)
    cen = P.mean(1)
    vis = (Nw * (cam.pos - cen)).sum(-1) > 1e-6
    P, Nw, Mt, ID = P[vis], Nw[vis], Mt[vis], ID[vis]
    Inten = shade_vertex(Nw[:, None, :], P)
    Pc = cam.to_cam(P.reshape(-1, 3)).reshape(-1, 3, 3)
    sx, sy, z = cam.project(Pc)
    ok = (z > 0.5).all(1)
    ok &= (sx.max(1) >= 0) & (sx.min(1) < W) & (sy.max(1) >= 0) & (sy.min(1) < H)
    idx = np.nonzero(ok)[0]
    for i in idx:
        x0, x1, x2 = sx[i]; y0, y1, y2 = sy[i]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        bx0 = max(int(math.floor(min(x0, x1, x2))), 0); bx1 = min(int(math.ceil(max(x0, x1, x2))), W)
        by0 = max(int(math.floor(min(y0, y1, y2))), 0); by1 = min(int(math.ceil(max(y0, y1, y2))), H)
        if bx1 <= bx0 or by1 <= by0:
            continue
        px = np.arange(bx0, bx1) + 0.5; py = (np.arange(by0, by1) + 0.5)[:, None]
        w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / area
        w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / area
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        zz = w0 * z[i, 0] + w1 * z[i, 1] + w2 * z[i, 2]
        zs = zbuf[by0:by1, bx0:bx1]
        msk = inside & (zz < zs)
        if not msk.any():
            continue
        zs[msk] = zz[msk]
        ii = w0 * Inten[i, 0] + w1 * Inten[i, 1] + w2 * Inten[i, 2]
        ibuf[by0:by1, bx0:bx1][msk] = ii[msk]
        mbuf[by0:by1, bx0:bx1][msk] = Mt[i]
        idb[by0:by1, bx0:bx1][msk] = ID[i]
    # palette + ordered dither
    lvl = np.clip(np.floor(ibuf * 3 + BAYER), 0, 3).astype(int)
    rgb = bg.copy()
    fg = idb >= 0
    rgb[fg] = RAMP_RGB[mbuf[fg], lvl[fg]]
    return rgb, zbuf, idb


def outline(rgb, zbuf, idb):
    """1px dark outline on the nearer part wherever part ids change."""
    out = np.zeros(idb.shape, bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nid = np.full_like(idb, -1); nz = np.full_like(zbuf, np.inf)
        ys = slice(max(dy, 0), H + min(dy, 0)); yd = slice(max(-dy, 0), H + min(-dy, 0))
        xs = slice(max(dx, 0), W + min(dx, 0)); xd = slice(max(-dx, 0), W + min(-dx, 0))
        nid[yd, xd] = idb[ys, xs]; nz[yd, xd] = zbuf[ys, xs]
        out |= (idb >= 0) & (nid != idb) & ((nid < 0) | (nz > zbuf + 0.08))
    rgb[out] = OUTLINE
    return rgb
