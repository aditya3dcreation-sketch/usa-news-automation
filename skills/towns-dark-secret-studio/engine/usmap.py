"""CASE MAP: Eli's map of the United States, drawn in the toon look. It's an old paper road map pinned to a dark wall, with
every state outlined in boiling ink. The state being visited turns red, and a red string runs from town to town in the
order Eli visited them, with a push pin at each one. It needs no download (state outlines ship in assets/us_states.json),
so it is the default map for this series. Use satmap.SatMap for real satellite shots when setup.sh fetched the imagery.

  cam = MapCam([(t, lon, lat, zoom)])          zoom = screen pixels per degree (US-wide ~ 32, a state ~ 160, a county ~ 600)
  case_map(c, t, cam, states=[dict(name='Pennsylvania', t0=1.0)],
           pins=[dict(lon=-76.34, lat=40.80, label='Centralia', t0=1.6)],
           string=[(-80.0, 40.44), (-76.34, 40.80)], string_t=(2.0, 1.4),
           label=('Columbia County, Pennsylvania', 2.2), year=(1962, 2025, 2.0, 4.0))
"""
import os, json, math
from kit import *
from moves import MapCam, _clamp, _sm
import toon
from toon import ink, flat, shape, spline, ell, rr, _open, tick, INK, CREAM
from satmap import caption_card, year_tag

HERE = os.path.dirname(os.path.abspath(__file__))
_ST = None
PAPER = '#E8DCC2'; WATER = '#9DB8C8'; LAND = ('#D9CDA8', '#CFC39A', '#E2D6B2', '#D4C8A0')

def _states():
    global _ST
    if _ST is None:
        _ST = {}
        for f in json.load(open(os.path.join(HERE, '..', 'assets', 'us_states.json'))):
            p = skia.Path()
            for ring in f['rings']:
                for i, (lo, la) in enumerate(ring): (p.moveTo if i == 0 else p.lineTo)(lo, -la)
                p.close()
            _ST[f['name']] = p
    return _ST

def state_path(name): return _states()[name]

def _m(cam):
    lo, la, z = cam; kx = math.cos(math.radians(38))
    M = skia.Matrix(); M.setTranslate(W / 2, H / 2); M.preScale(z * kx, z); M.preTranslate(-lo, la); return M

def case_map(c, t, cam, states=(), pins=(), string=None, string_t=(0.0, 1.5), label=None, year=None, dim=0.0):
    tick(t); lo, la, z = cam.at(t) if hasattr(cam, 'at') else cam; M = _m((lo, la, z))
    c.drawRect(skia.Rect(0, 0, W, H), flat(WATER))
    for k in range(-40, 60, 4):                                               # faint grid lines on the old map
        (ax, ay), (bx, by) = M.mapXY(-130, -k), M.mapXY(-60, -k); c.drawLine(ax, ay, bx, by, flat('#8AA6B6', 90))
    c.save(); c.concat(M)
    for i, (n, p) in enumerate(sorted(_states().items())):
        if n in ('Alaska', 'Hawaii', 'Puerto Rico'): continue
        c.drawPath(p, flat(LAND[i % 4]))
    for f in states:                                                          # the state(s) in the story turn red
        u = _sm(_clamp((t - f.get('t0', -1e9)) / .6))
        if u > 0: c.drawPath(state_path(f['name']), flat(f.get('h', '#B8453A'), int(230 * u)))
    c.restore()
    for n, p in _states().items():                                            # ink outlines in screen space: same width at any zoom
        if n in ('Alaska', 'Hawaii', 'Puerto Rico'): continue
        q = skia.Path(); p.transform(M, q); c.drawPath(q, ink(c, 3.5 if z < 120 else 5))
    for f in states:
        u = _clamp((t - f.get('t0', -1e9)) / .6)
        if u > 0: q = skia.Path(); state_path(f['name']).transform(M, q); c.drawPath(q, ink(c, 8))
    if string:                                                                # red string between the pins, drawn on
        u = _clamp((t - string_t[0]) / string_t[1])
        if u > 0:
            pts = [tuple(M.mapXY(a, -b)) for a, b in string]; path = skia.Path(); path.moveTo(*pts[0])
            for k in range(1, len(pts)):
                (x0, y0), (x1, y1) = pts[k - 1], pts[k]; path.quadTo((x0 + x1) / 2, (y0 + y1) / 2 + .12 * math.hypot(x1 - x0, y1 - y0), x1, y1)
            for wd, hc in ((13, INK), (7, '#E8433A')):
                pa = ink(c, wd, hc, 255, 0)
                if u < .999: pa.setPathEffect(skia.TrimPathEffect.Make(0, max(.002, _sm(u))))
                c.drawPath(path, pa)
    for pn in pins:                                                           # push pins with paper labels
        u = _clamp((t - pn['t0']) / .3)
        if u <= 0: continue
        x, y = M.mapXY(pn['lon'], -pn['lat']); y -= 40 * (1 - u)
        c.drawLine(x, y, x + 8, y - 34, flat('#8A8A8A')); shape(c, ell(x + 10, y - 44, 16, 16), pn.get('h', '#C0302A'), True, 5)
        if pn.get('label'):
            s = pn['label']; f_ = font(toon.LILITA, 40); w = f_.measureText(s) + 36; dx = pn.get('dx', 34)
            r = skia.Rect(x + dx, y - 98, x + dx + w, y - 48) if dx > 0 else skia.Rect(x + dx - w, y - 98, x + dx, y - 48)
            shape(c, toon.rr(r.left(), r.top(), r.right(), r.bottom(), 6), PAPER, False, 5)
            c.drawString(s, r.left() + 18, r.bottom() - 13, f_, flat('#2B2219'))
    v = skia.Paint(); v.setShader(skia.GradientShader.MakeRadial((W / 2, H * .5), 1250, [col('#000000', 0), col('#000000', 140)], [.6, 1])); c.drawRect(skia.Rect(0, 0, W, H), v)
    if dim: c.drawRect(skia.Rect(0, 0, W, H), flat('#000000', int(255 * dim)))
    if label:
        s, t0 = label; u = _clamp((t - t0) / .45)
        if u > 0: caption_card(c, s, W / 2, H - 80 + 30 * (1 - u), u)
    if year: year_tag(c, *year, t)
