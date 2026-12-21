"""TOWN KIT for 'Your Town's Dark Secret' films. Sits on top of the sitcom-toon kit (toon.py) and gives it the
series' own cast, props and night-time small-town look.

  eli(c, x, feet_y, s, t, pose, expr, talk=True, face=1)    Eli Graves, the archivist who follows the letters (guide)
  biscuit(c, x, y, s, t, howl=False, face=1)                Eli's old beagle
  person(c, x, y, s, SPEC['miner'], t, ...)                 new cast: miner, firefighter, townsman, townswoman, kid,
                                                            official, reporter, epa, worker, farmer, ruth (silhouette only)
  main_street(c, t, kind='fog'|'dusk'|'day'|'dead', steeple=True)   a small-town main street set
  wagon(c, x, y, s, t, face=1, lights=True, drive=0.0)      Eli's green 1994 station wagon
  pickup(c, x, y, s, t, face=1)                             the blue pickup that shows up in the background (Ruth)
  town_sign(c, x, y, s, t, 'CENTRALIA', 1017, 5, t0, t1)    welcome sign whose population counts down
  letter_card(c, t, t0, 'text...', sign='- R.')             the typed anonymous letter, typed on as it is read
  smoke_vents(c, t, [(x, y), ...])                          smoke rising out of cracks in the ground
  steeple(c, x, y, s, t)                                    the hidden church steeple (foreshadows Harlow Creek)
  big_number(c, t, t0, t1, 1017, 5, 'PEOPLE')               a giant number that counts, with a label
  case_title(c, t, t0, 'YOUR TOWN\'S DARK SECRET', 'CENTRALIA', 'Pennsylvania')   series title card
  paper_wipe(c, v, cuts)                                    era jump: a spinning newspaper fills the frame (call last)
  fog(c, t, y0, a)                                          drifting flat fog bands

The look: same boiling ink, flat colours and big eyes as toon.py, but at night: blue-grey sets, one warm amber light
source per shot (headlights, a lamp, a flashlight), red used only for warnings. No blood, ever.
"""
import math
from kit import *
import toon
from toon import (INK, WHITE, CREAM, BRASS, SPEC, EXPR, POSES, SKIN, tick, on_twos, _h, darker, ink, flat, spline, ell,
                  rr, poly, _open, shape, line, noodle, dot, person, bands, _at, tag, bubble, LILITA, HAND, _text_path, closeup)
from moves import _clamp, _sm

NIGHT = ('#1E2630', '#26303C', '#2E3A47')      # fog-night sky bands
AMBER = '#E0A24A'; PAPER = '#E8DCC2'; WARN = '#9E2B25'; MIST = '#6B7A86'; SEPIA = '#8A6A45'

# ------------------------------------------------------------------ cast
SPEC.update({
 'eli':        dict(skin=0, hair='#B9B4AC', hstyle='short', beard='trim', hat='flatcap', body='coat', c1='#7A5634', c2='#C9A26A', legs='#3A3430', glasses=True),
 'miner':      dict(skin=0, hair='#3A2A1A', hstyle='short', beard='mustache', hat='hardhat', body='coat', c1='#4A5160', c2='#2B2219', legs='#2F3A5A'),
 'firefighter':dict(skin=1, hair='#2B2219', hstyle='short', beard='none', hat='firehelmet', body='coat', c1='#3A3A2E', c2='#E8D25A', legs='#3A3A2E'),
 'townsman':   dict(skin=0, hair='#6B4A2E', hstyle='short', beard='none', hat='ballcap', body='coat', c1='#5A7A9A', c2=CREAM, legs='#3A4A6A'),
 'townswoman': dict(skin=1, hair='#5A3E26', hstyle='bun', beard='none', hat='none', body='dress', c1='#B86A5A', c2=CREAM, legs='#2B2219'),
 'kid':        dict(skin=0, hair='#9A6A3E', hstyle='bowl', beard='none', hat='ballcap', body='coat', c1='#D8A23A', c2=WHITE, legs='#3A4A6A', size=.72),
 'official':   dict(skin=0, hair='#7A7068', hstyle='short', beard='none', hat='none', body='coat', c1='#3A3F4A', c2='#C0392B', legs='#2B2F38'),
 'reporter':   dict(skin=2, hair='#2B2219', hstyle='curly', beard='none', hat='none', body='coat', c1='#8A7A5A', c2=CREAM, legs='#3A3430'),
 'epa':        dict(skin=1, hair='#3A3028', hstyle='short', beard='none', hat='hardhat', body='coat', c1='#E8E4D8', c2='#3A6A9A', legs='#3A4A6A'),
 'worker':     dict(skin=3, hair='#1C1814', hstyle='short', beard='trim', hat='hardhat', body='coat', c1='#D87A2E', c2='#E8D25A', legs='#2F3A5A'),
 'farmer':     dict(skin=0, hair='#8A7A6A', hstyle='bald', beard='full', hat='straw', body='coat', c1='#4A6A8A', c2='#C9A26A', legs='#4A6A8A'),
 'nora':       dict(skin=2, hair='#1C1814', hstyle='long', beard='none', hat='none', body='coat', c1='#2E7A6A', c2=CREAM, legs='#2B2219'),
 'ruth':       dict(skin=0, hair='#D8D4CC', hstyle='bun', beard='none', hat='none', body='coat', c1='#3A5A8A', c2=CREAM, legs='#2B2219', size=.88),
})

_base_hat = toon._hat
def _hat(c, hat, t):
    """extra hats for the town cast; everything else falls through to the toon kit"""
    if hat == 'flatcap':
        shape(c, spline([(-86, -84), (-80, -124), (-20, -142), (50, -132), (88, -100), (0, -96)]), '#6A5A48')
        shape(c, spline([(40, -104), (128, -96), (118, -80), (40, -86)]), '#5A4A3A', False, 6)
    elif hat == 'hardhat':
        shape(c, spline([(-80, -86), (-74, -140), (0, -164), (74, -140), (80, -86)]), '#E8C23A')
        shape(c, rr(-96, -100, 112, -82, 8), '#E8C23A', False, 6)
        shape(c, rr(56, -146, 92, -116, 8), '#FFF3C0', False, 5)                   # lamp
    elif hat == 'firehelmet':
        shape(c, spline([(-120, -84), (-80, -150), (0, -176), (80, -150), (130, -84), (0, -96)]), '#2E2A26')
        shape(c, poly([(-24, -170), (24, -170), (20, -120), (-20, -120)]), BRASS, False, 5)
    elif hat == 'ballcap':
        shape(c, spline([(-82, -86), (-76, -136), (0, -154), (72, -134), (82, -88)]), '#C0392B')
        shape(c, spline([(50, -96), (140, -90), (128, -78), (50, -82)]), darker('#C0392B'), False, 6)
    elif hat == 'straw':
        shape(c, spline([(-130, -84), (-60, -96), (-56, -150), (0, -162), (56, -150), (60, -96), (130, -84), (0, -74)]), '#D9B97A')
        c.drawRect(skia.Rect(-58, -110, 60, -96), flat('#9E2B25'))
    else:
        _base_hat(c, hat, t)
toon._hat = _hat                                                                 # person() looks _hat up at call time

def eli(c, x, y, s, t, pose='idle', expr='normal', talk=False, face=1, a=1.0, look=(.35, 0), satchel=True, pad=False):
    """ELI GRAVES: 67, grey trim beard, round glasses, flat cap, brown corduroy jacket, leather satchel. Our own design."""
    k = s * SPEC['eli'].get('size', 1.0)
    person(c, x, y, s, SPEC['eli'], t, pose, expr, talk, face, a, look=look)
    if satchel and a > 0:                                                        # strap across the chest, bag on the far hip
        def bag():
            c.scale(face, 1)
            line(c, [(-44, -262), (0, -200), (58, -140)], 10, '#5A341C')
            shape(c, rr(30, -150, 110, -80, 12), '#7A4A2A'); shape(c, rr(30, -150, 110, -124, 10), '#6A3E22', False, 5)
        _at(c, x, y, k, bag, a)
    if pad and a > 0:                                                            # yellow legal pad in the front hand
        hd = POSES.get(pose, POSES['idle'])[1]
        hx = x + face * k * (50 + hd[0]); hy = y + k * (-234 + hd[1])
        c.save(); c.translate(hx, hy); c.scale(k * face, k); c.rotate(-8)
        shape(c, rr(-10, -70, 70, 30, 4), '#F2DC6A', False, 5)
        for j in range(4): c.drawPath(_open([(0, -46 + j * 18), (60, -46 + j * 18)]), ink(c, 2.5, '#6A8AB0'))
        c.restore()

def biscuit(c, x, y, s, t, howl=False, face=1, a=1.0):
    """BISCUIT: Eli's old beagle mix. Sits; howls (head up, mouth open) at abandoned buildings."""
    tick(t); tq = on_twos(t)
    def f():
        c.scale(face, 1)
        for k in (-40, 30): noodle(c, [(k, -50), (k + 2, -10)], 22, '#C08A4A')
        shape(c, ell(0, -70, 70, 44), '#C08A4A'); shape(c, ell(-6, -62, 40, 28), WHITE, False, 0)
        line(c, [(-66, -86), (-100, -120 - 8 * math.sin(tq * 9))], 12, '#C08A4A')               # tail wags
        c.save(); c.translate(56, -118 - (14 if howl else 0)); c.rotate(-30 if howl else 0)
        shape(c, ell(0, 0, 38, 34), '#C08A4A'); shape(c, ell(30, 10, 26, 18), WHITE)
        shape(c, spline([(-18, -20), (-40, 10), (-30, 50), (-10, 20)]), '#6A4426', False, 6)    # ear
        toon.eye(c, 10, -10, 12, 14, .1 if not howl else 0, (.4, 0), 4.5, '#C08A4A', howl)
        dot(c, 52, 6, 7)
        toon.mouth(c, 36, 26, 22, .6 if howl else 0, 1, .2)
        c.restore()
    _at(c, x, y, s, f, a)
    if howl: bubble(c, 'AWOOOO', x + 60 * s * face, y - 200 * s, t, t - 1, (0, 50), 34)

def wagon(c, x, y, s, t, face=1, lights=True, drive=0.0, dog=True):
    """Eli's faded-green 1994 station wagon. drive>0 bounces it; lights throw a flat amber cone ahead."""
    tick(t); tq = on_twos(t); b = 4 * math.sin(tq * 18) * drive
    def f():
        c.scale(face, 1)
        if lights:
            c.drawPath(poly([(250, -70), (900, -160), (900, 60), (250, -30)]), flat(AMBER, 40))
        c.translate(0, b)
        shape(c, spline([(-270, -40), (-262, -120), (-150, -130), (-90, -210), (120, -214), (190, -130), (262, -112), (276, -40)]), '#6E8A62')
        c.drawRect(skia.Rect(-262, -94, 270, -76), flat('#B8A27A'))                                  # wood-panel stripe
        for wx0, wx1 in ((-80, 20), (34, 114), (-180, -96)):
            shape(c, poly([(wx0, -196), (wx1, -196), (wx1 + (40 if wx1 > 100 else 0), -132), (wx0, -132)]), '#9DB4C4', False, 5)
        if dog: c.save(); c.translate(140, -150); c.scale(.55, .55); shape(c, ell(0, 0, 38, 34), '#C08A4A'); toon.eye(c, 10, -8, 12, 14, .1, (.6, 0), 4.5, '#C08A4A'); dot(c, 46, 6, 7); c.restore()
        shape(c, ell(262, -78, 14, 12), '#FFE7A0' if lights else '#C9C2A8', False, 5)
        for wx in (-160, 160): shape(c, ell(wx, -36, 46, 46), '#262226'); shape(c, ell(wx, -36, 18, 18), '#9A948A', False, 4)
    _at(c, x, y, s, f)

def pickup(c, x, y, s, t, face=1, a=1.0):
    """the old blue pickup that is parked somewhere in every episode (Ruth's). Keep it small and in the background."""
    tick(t)
    def f():
        c.scale(face, 1)
        shape(c, spline([(-250, -40), (-250, -120), (40, -120), (60, -200), (200, -200), (250, -120), (262, -40)]), '#3A5A8A')
        shape(c, poly([(80, -188), (186, -188), (220, -128), (80, -128)]), '#24303C', False, 5)
        for wx in (-150, 170): shape(c, ell(wx, -36, 44, 44), '#262226'); shape(c, ell(wx, -36, 16, 16), '#9A948A', False, 4)
    _at(c, x, y, s, f, a)

def steeple(c, x, y, s, t=0, a=1.0, water=False):
    """the white church steeple hidden in every episode. water=True: rising out of a reservoir (the finale)"""
    tick(t)
    def f():
        shape(c, rr(-40, -260, 40, 0, 2), '#E8E4D8'); shape(c, poly([(-52, -260), (0, -420), (52, -260)]), '#5A6470')
        shape(c, rr(-16, -220, 16, -170, 14), '#2A2E36', False, 5)
        line(c, [(0, -420), (0, -480)], 7); line(c, [(-18, -458), (18, -458)], 7)
        if water: c.drawRect(skia.Rect(-400, -60, 400, 40), flat('#3A5A72', 235))
    _at(c, x, y, s, f, a)

def fog(c, t, y0=H * .55, a=1.0, n=4):
    """drifting flat fog bands (no gradients: stacked translucent flats)"""
    for k in range(n):
        yy = y0 + k * 70; off = (t * (10 + k * 6) + k * 300) % 900
        p = spline([(-200 - off, yy + 40), (200 - off, yy - 10), (700 - off, yy + 25), (1200 - off, yy - 15), (1700 - off, yy + 30), (2400 - off, yy), (3000 - off, yy + 30), (3000 - off, yy + 90), (-200 - off, yy + 90)])
        c.drawPath(p, flat('#B8C4CC', int(34 * a)))

def main_street(c, t, kind='fog', steeple_at=(1720, 700), dead=False):
    """a small American main street: storefronts, power poles, a road. kind: fog (night), dusk, day.
    dead=True boards the windows and drops the lights (the town today)."""
    tick(t)
    sky = dict(fog=NIGHT, dusk=('#5A4A6A', '#8A5A5A', '#C88A5A'), day=('#9CC0D8', '#B4D0E2', '#CCE0EC'))[kind]
    hy = H * .64; bands(c, list(sky), 0, hy)
    if kind == 'fog':
        shape(c, ell(1560, 170, 56, 56), '#D8DCD0', False); c.drawCircle(1584, 152, 50, flat(sky[0]))
    if steeple_at: steeple(c, steeple_at[0], steeple_at[1] - 80, .45, t)
    shops = [(40, 300, 'MARKET', '#8A6A5A'), (360, 250, 'DINER', '#6A7A8A'), (630, 340, 'HARDWARE', '#7A6A52'), (1000, 280, 'BANK', '#8A8478'),
             (1300, 300, 'BAR', '#6A5A6A'), (1620, 260, 'P.O.', '#7A6A5A')]
    for x0, w, name, col_ in shops:
        top = hy - 260 - 60 * _h(x0)
        if kind != 'day': col_ = darker(col_, .62)
        shape(c, rr(x0, top, x0 + w - 18, hy + 6, 2), col_)
        shape(c, rr(x0 + 20, top + 20, x0 + w - 38, top + 74, 4), '#2A2630' if dead else CREAM, False, 5)
        if not dead: f_ = font(LILITA, 38); c.drawString(name, x0 + (w - 18) / 2 - f_.measureText(name) / 2, top + 62, f_, flat('#3A2A2A'))
        for wx in range(x0 + 30, x0 + w - 60, 90):
            lit = (not dead) and kind != 'day' and _h(wx) > .45
            shape(c, rr(wx, hy - 160, wx + 60, hy - 60, 3), AMBER if lit else ('#2B3550' if kind != 'day' else '#9DB4C4'), False, 5)
            if dead: line(c, [(wx - 4, hy - 140), (wx + 64, hy - 90)], 10, '#8A6A45'); line(c, [(wx - 4, hy - 90), (wx + 64, hy - 140)], 10, '#7A5A38')
    for px in (300, 960, 1600):
        noodle(c, [(px, hy + 40), (px, hy - 420)], 18, '#4A3A2E'); line(c, [(px - 70, hy - 390), (px + 70, hy - 390)], 9, '#4A3A2E')
    line(c, [(0, hy - 380), (300, hy - 360), (960, hy - 380), (1600, hy - 360), (W, hy - 380)], 3, '#1A1A20')
    road = '#3A3E44' if kind != 'day' else '#6A6E72'
    c.drawRect(skia.Rect(0, hy, W, H), flat(road)); c.drawRect(skia.Rect(0, hy, W, hy + 26), flat(darker(road, 1.25) if False else '#5A5E64'))
    c.drawPath(_open([(0, hy), (W, hy)]), ink(c, 7))
    for k in range(9): c.drawRect(skia.Rect(k * 240 + 40, hy + 200, k * 240 + 160, hy + 214), flat('#C9B25A' if not dead else '#6A6450'))
    if kind == 'fog': fog(c, t, hy - 160)

def smoke_vents(c, t, pts, a=1.0, crack=True):
    """grey smoke curling out of cracks in the ground (Centralia). pts: crack positions on the ground"""
    tick(t); tq = on_twos(t)
    for i, (x, y) in enumerate(pts):
        if crack: c.drawPath(_open([(x - 70, y + 4), (x - 30, y - 6), (x, y + 6), (x + 40, y - 4), (x + 80, y + 6)]), ink(c, 7, '#141216'))
        for k in range(5):
            u = ((tq * .45 + k / 5 + _h(i) ) % 1.0)
            px = x + 40 * math.sin(u * 5 + i + k) * u; py = y - 40 - u * 380; r = 24 + 60 * u
            c.drawPath(spline([(px - r, py), (px - r * .6, py - r * .8), (px + r * .3, py - r), (px + r, py - r * .3), (px + r * .7, py + r * .5), (px - r * .4, py + r * .6)]),
                       flat('#9AA2A8', int(150 * (1 - u) * a)))

def town_sign(c, x, y, s, t, name, pop0, pop1=None, t0=0.0, t1=1.0, state=None):
    """the green WELCOME sign; POP. counts from pop0 to pop1 between t0 and t1 (red when it drops)"""
    tick(t)
    def f():
        for px in (-170, 170): noodle(c, [(px, 0), (px, -260)], 20, '#8A8A8A')
        shape(c, rr(-300, -520, 300, -230, 18), '#2E6A4A'); c.drawPath(rr(-284, -504, 284, -246, 12), ink(c, 5, CREAM))
        f1 = font(LILITA, 40); f2 = font(LILITA, 96 if len(name) < 10 else 70); f3 = font(LILITA, 52)
        c.drawString('WELCOME TO', -f1.measureText('WELCOME TO') / 2, -452, f1, flat(CREAM))
        c.drawString(name, -f2.measureText(name) / 2, -362, f2, flat(CREAM))
        if state: c.drawString(state, -f1.measureText(state) / 2, -318, f1, flat('#CFE0C8'))
        if isinstance(pop0, str): sp = 'POP. ' + pop0; dropping = False                     # e.g. '1,000+' when only an estimate is sourced
        else:
            n = pop0 if pop1 is None else int(round(pop0 + (pop1 - pop0) * _sm(_clamp((t - t0) / max(.01, t1 - t0)))))
            sp = 'POP. {:,}'.format(n); dropping = pop1 is not None and t > t0
        c.drawString(sp, -f3.measureText(sp) / 2, -262, f3, flat('#F2B8A8' if dropping else CREAM))
    _at(c, x, y, s, f)

MONO = skia.Typeface.MakeFromFile(FD + 'IBMPlexMono-Medium.ttf')
def letter_card(c, t, t0, body, sign='- R.', cps=22, x=W / 2, y=H / 2, rot=-2.5, w=None, a=1.0, sz=66):
    """THE LETTER: cream paper, typewriter text typed on at cps characters a second, every 'e' faded, signed '- R.'.
    Always a full-frame insert. Read it out in the voiceover at the same time."""
    tick(t); u = _clamp((t - t0) / .3)
    if u <= 0: return
    lines = body.split('\n'); f = font(MONO, sz); lh = sz * 1.5
    w = w or max(f.measureText(l) for l in lines) + 200; hgt = 120 + len(lines) * lh + 130
    c.save(); c.translate(x, y + 40 * (1 - u)); c.rotate(rot)
    fade = a < 1 or u < 1
    if fade: c.saveLayerAlpha(None, int(255 * a * u))
    shape(c, rr(-w / 2, -hgt / 2, w / 2, hgt / 2, 4), PAPER, '#D6C8A8', 7)
    n = int((t - t0) * cps); shown = 0
    for i, l in enumerate(lines):
        k = max(0, min(len(l), n - shown)); shown += len(l) + 1
        xx = -w / 2 + 100; yy = -hgt / 2 + 120 + sz + i * lh
        for ch in l[:k]:
            c.drawString(ch, xx, yy, f, flat('#2A2420', 150 if ch == 'e' else 240)); xx += f.measureText(ch)
    if n > shown: c.drawString(sign, w / 2 - 80 - f.measureText(sign), hgt / 2 - 60, f, flat('#2A2420'))
    if fade: c.restore()
    c.restore()

def big_number(c, t, t0, t1, n0, n1, label, x=W / 2, y=H * .55, h=CREAM, a=1.0):
    """a giant counting number on the dark wall, e.g. 1,017 -> 5 PEOPLE"""
    tick(t); u = _clamp((t - t0) / .25)
    if u <= 0: return
    n = int(round(n0 + (n1 - n0) * _sm(_clamp((t - t0 - .3) / max(.01, t1 - t0 - .3)))))
    s = '{:,}'.format(n); f = font(LILITA, 300); w = f.measureText(s); p = _text_path(f, s, -w / 2, 0)
    c.save(); c.translate(x, y); k = 1 + .2 * (1 - u); c.scale(k, k)
    c.save(); c.translate(10, 12); c.drawPath(p, flat(WARN)); c.drawPath(p, ink(c, 10)); c.restore()
    c.drawPath(p, flat(h)); c.drawPath(p, ink(c, 10)); c.restore()
    f2 = font(LILITA, 70); c.drawString(label, x - f2.measureText(label) / 2, y + 120, f2, flat(PAPER, int(255 * u * a)))

def case_title(c, t, t0, top, big, sub=None, bg=NIGHT):
    """series title card: night bands, fog, a typed top line, the town name slammed on a red-offset banner, a red underline"""
    tick(t); bands(c, list(bg)); fog(c, t, H * .7, .8)
    u = _clamp((on_twos(t) - t0) / .25)
    if u > 0:
        f1 = font(LILITA, 58); w1 = f1.measureText(top); c.drawString(top, W / 2 - w1 / 2, 330, f1, flat(PAPER, int(255 * u)))
    u2 = _clamp((on_twos(t) - t0 - .35) / .25)
    if u2 > 0:
        f2 = font(LILITA, 230 if len(big) < 9 else 170); w = f2.measureText(big); k = 1 + .35 * (1 - u2) - .08 * math.sin(u2 * math.pi)
        c.save(); c.translate(W / 2, 640); c.rotate(-3); c.scale(k, k)
        pth = _text_path(f2, big, -w / 2, 0)
        c.save(); c.translate(10, 12); c.drawPath(pth, flat(WARN)); c.drawPath(pth, ink(c, 10)); c.restore()
        c.drawPath(pth, flat(PAPER)); c.drawPath(pth, ink(c, 10))
        uu = _clamp((t - t0 - .7) / .3)
        if uu > 0: c.drawPath(_open([(-w / 2, 50), (-w / 2 + w * uu, 44)]), ink(c, 14, WARN))
        c.restore()
    if sub:
        u3 = _clamp((t - t0 - .9) / .3)
        if u3 > 0: f3 = font(LILITA, 52); c.drawString(sub, W / 2 - f3.measureText(sub) / 2, 860, f3, flat(AMBER, int(255 * u3)))

def _newspaper(c, x, y, r, rot, head):
    c.save(); c.translate(x, y); c.rotate(rot)
    w, h = r * 1.5, r
    shape(c, rr(-w / 2, -h / 2, w / 2, h / 2, 4), '#EDE6D2', '#D6CCB2', 8)
    f = font(LILITA, max(8, r * .14)); c.drawString(head, -f.measureText(head) / 2, -h / 2 + r * .2, f, flat('#1E1A1C'))
    c.drawPath(_open([(-w / 2 + r * .05, -h / 2 + r * .26), (w / 2 - r * .05, -h / 2 + r * .26)]), ink(c, max(2, r * .01)))
    for j in range(7):
        for col_ in range(3):
            x0 = -w / 2 + r * .06 + col_ * (w - r * .12) / 3; yy = -h / 2 + r * .36 + j * r * .08
            c.drawRect(skia.Rect(x0, yy, x0 + (w - r * .12) / 3 - r * .05, yy + r * .025), flat('#8A8478'))
    c.restore()

def paper_wipe(c, v, cuts, d=.42, head='EXTRA'):
    """call at the END of every scene: around each cut a spinning front page rushes in to fill the frame, then flies off.
    This is the series' only era-jump device (it replaces the time portal). cuts: [t] or [(t, 'HEADLINE')]"""
    for tc in cuts:
        hd = head
        if isinstance(tc, tuple): tc, hd = tc
        if tc - d <= v < tc: u = (v - (tc - d)) / d; _newspaper(c, W / 2, H / 2, 40 + 1900 * u ** 2.2, 720 * (1 - u), hd)
        elif tc <= v < tc + d: u = 1 - (v - tc) / d; _newspaper(c, W / 2, H / 2, 40 + 1900 * u ** 2.2, -720 * (1 - u), hd)

def night_wall(c, t=0.0):
    """dark backdrop for real photos and letters"""
    toon.wall(c, 'dark', t)

def photo(c, path, rect, t, t0, rot=-1.5, caption=None, credit=None, push=1.06, dur=4.0, focus=(.5, .5)):
    """a REAL photo or document in the toon frame (toon.photo_card). If the file is not downloaded yet, a labelled
    placeholder frame is drawn instead, so previews still render. Never ship a film with a placeholder showing."""
    import os
    if os.path.exists(path):
        from history import img
        if credit is None and os.path.exists(path + '.credit.txt'): credit = open(path + '.credit.txt').readline().strip()   # written by autophotos.py
        toon.photo_card(c, img(path), rect, t, t0, rot, caption, None, push, dur, focus)
        if credit: text(c, credit, 40, H - 22, 17, MED, '#C9C2B4', 235 * _clamp((t - t0) / .3), 'left')   # light (dark walls), bottom left (Eli stands bottom right)
        return
    u = _clamp((t - t0) / .3)
    if u <= 0: return
    x0, y0, x1, y1 = rect
    shape(c, rr(x0 - 22, y0 - 22, x1 + 22, y1 + 22, 10), '#FFF8EA', True, 8); c.drawRect(skia.Rect(x0, y0, x1, y1), flat('#3A3E48'))
    f_ = font(LILITA, 44); s = 'PHOTO NEEDED: ' + os.path.basename(path)
    c.drawString(s, (x0 + x1) / 2 - f_.measureText(s) / 2, (y0 + y1) / 2, f_, flat(PAPER))
    if caption: tag(c, caption, (x0 + x1) / 2, y1 + 56, t, t0 + .2, 36, rot * -.5)


def fit_rect(path, maxw=1480, maxh=740, cx=W / 2, cy=H * .44):
    """a frame with the photo's own aspect, as big as fits (so nothing important is cropped and circles land right)"""
    import os
    a = 16 / 9
    if os.path.exists(path):
        from history import img
        im = img(path); a = im.width() / im.height()
    w, h = (maxw, maxw / a) if maxw / a <= maxh else (maxh * a, maxh)
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

def auto_photos(shotlist='photos.json', media='media/', after=None, eli_point=True):
    """AUTO PHOTO SCENES: every shot in photos.json that has a "cue" becomes its own scene, starting when the narrator
    says the cue and lasting until the next scene. Each one: dark wall, the photo in a frame with its own aspect,
    a slow push, the caption tag, the credit line, an optional red circle ("circle": [x, y, rx, ry] as fractions of
    the photo), an optional counting year card ("year": [1962, 2026]) and Eli pointing from the corner. after(c, v) runs last in every scene (pass the edit's end(), for wipes)."""
    import json, os
    from timeline import S
    shots = json.load(open(shotlist)) if os.path.exists(shotlist) else []
    for k, it in enumerate(shots):
        if not it.get('cue'): continue
        t0 = T(it['cue'], it.get('cue_after', 0.0)) + it.get('shift', 0.0); path = media + it['file']
        def make(it=it, t0=t0, path=path, k=k):
            @S(t0)
            def _(c, v, a, b):
                night_wall(c, v); r = fit_rect(path, 1400, 660, W / 2, H * .47) if it.get('year') else fit_rect(path); rot = (-1.4, 1.2, -.8)[k % 3]
                photo(c, path, r, v, t0, rot, it.get('caption'), None, 1.07, max(2.5, b - a), tuple(it.get('focus', (.5, .5))))
                if it.get('circle') and os.path.exists(path):
                    fx, fy, frx, fry = it['circle']; w, h = r[2] - r[0], r[3] - r[1]
                    toon.scribble_circle(c, r[0] + fx * w, r[1] + fy * h, frx * w, fry * h, v, t0 + .6)
                if it.get('year'):
                    from satmap import year_tag
                    y0, y1 = it['year']; year_tag(c, y0, y1, t0 + .3, max(t0 + .8, b - .4), v)
                if eli_point and it.get('eli', True): eli(c, 1770, 1080, .62, v, 'point', it.get('expr', 'deadpan'), face=-1)
                if after: after(c, v)
        make()
    return shots
