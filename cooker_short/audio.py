"""Sound for the pressure cooker Short. Every sound is derived from the same sim clock / crank angle as the picture."""
import math, sys, wave, numpy as np
import scene, ui_cook
SR = 48000; N = int(scene.DUR * SR)
rng = np.random.default_rng(6)
sfx = np.zeros(N); mus = np.zeros(N)

def P(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o

def add(buf, t, sig, g=1.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0: return
    j = min(N, i + len(sig)); buf[max(i, 0):j] += g * sig[max(0, -i):j - i]

def env(n, a=0.002, d=0.1):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)

def tone(f, dur, w='sine', a=0.002, d=0.1, fend=None):
    n = int(dur * SR); t = np.arange(n) / SR
    ff = f if fend is None else f * (fend / f) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(np.full(n, ff) if np.isscalar(ff) else ff) / SR
    x = {'sine': np.sin(ph), 'sq': np.sign(np.sin(ph)) * 0.6, 'tri': 2 / np.pi * np.arcsin(np.sin(ph)),
         'saw': 2 * ((ph / 2 / np.pi) % 1) - 1}[w]
    return x * env(n, a, d)

def noise(dur, a=0.001, d=0.05, hp=False):
    n = int(dur * SR); x = rng.uniform(-1, 1, n)
    if hp: x = np.diff(np.concatenate([[0], x]))
    return x * env(n, a, d)

def lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, 'same')

def thump(f=120, g=1.0, d=0.12):
    return g * P(tone(f, d * 3, d=d, fend=f * 0.4), noise(0.02, 0.0005, 0.006) * 0.5)

def whoosh(dur=0.45, g=0.4):
    n = int(dur * SR); x = lowpass(rng.uniform(-1, 1, n), 40) * 5
    return g * x * np.sin(np.pi * np.arange(n) / n) ** 2

# 1) physics sounds from the same pressure/temperature model as the picture
tt = np.arange(N) / SR
pr = np.array([scene.pressure(x) for x in np.arange(0, scene.DUR, 1/200.0)])
pri = np.interp(tt, np.arange(0, scene.DUR, 1/200.0), pr)
bo = np.array([1.0 if scene.boiling(x) else 0.0 for x in np.arange(0, scene.DUR, 1/200.0)])
boi = np.interp(tt, np.arange(0, scene.DUR, 1/200.0), bo)
ve = np.array([1.0 if scene.venting(x) else 0.0 for x in np.arange(0, scene.DUR, 1/200.0)])
vei = np.interp(tt, np.arange(0, scene.DUR, 1/200.0), ve)
# boiling bubbling: filtered noise with a bubbly amplitude flutter
nz = rng.uniform(-1, 1, N)
bub = lowpass(nz, 12) * (0.5 + 0.5 * np.sin(2*np.pi*(9 + 4*pri/15) * tt + 3*lowpass(rng.uniform(-1,1,N), 4000)))
sfx += 0.9 * bub * boi * 0.5
# pressure whistle-tone climbing with pressure
phs = 2 * np.pi * np.cumsum(200.0 + 14.0 * pri) / SR
sfx += 0.05 * np.sin(phs) * np.clip(pri / 15.0, 0, 1) * (1 - vei)
# venting hiss + 6 Hz weight jiggle ticks
hiss = np.diff(np.concatenate([[0], rng.uniform(-1, 1, N)]))
sfx += 0.28 * lowpass(hiss, 3) * vei * (0.8 + 0.2 * np.sin(2*np.pi*6.0*tt))
for x in np.arange(0, scene.DUR, 1/6.0):
    if scene.venting(x):
        add(sfx, x, P(tone(900, 0.02, 'sq', d=0.006), noise(0.015, 0.0002, 0.005, hp=True)), 0.22)
# weight lifts for the first time
add(sfx, scene.T_VENT, P(thump(140, 0.9, 0.06), tone(1400, 0.05, 'sq', d=0.02)), 0.7)

# 2) presentation: title stamps, cut whooshes, captions, step chimes, reveal ding
c0 = scene.T_COLD
for k, tt_ in enumerate([c0 + 0.05, c0 + 0.17, c0 + 0.29]):
    add(sfx, tt_, thump(100 - 10 * k, 1.0, 0.1)); add(sfx, tt_, noise(0.04, 0.0005, 0.01), 0.5)
add(sfx, c0 + 0.6, tone(1320, 0.12, 'sq', d=0.05), 0.25); add(sfx, c0 + 0.68, tone(1760, 0.16, 'sq', d=0.07), 0.25)
for sh_ in scene.SHOTS[1:-1]:
    add(sfx, sh_[0] - 0.2, whoosh(0.4, 0.35))
for t0, t1, cap, st_ in ui_cook.CAPTIONS:
    n = len(cap.replace('*', ''))
    for c in range(0, n, 2):
        add(sfx, t0 + c / 70.0, tone(1800, 0.02, 'sq', d=0.006), 0.07)
    if st_ and t0 == min(c[0] for c in ui_cook.CAPTIONS if c[3] == st_):
        add(sfx, t0, tone(660, 0.1, 'sq', d=0.04), 0.2); add(sfx, t0 + 0.08, tone(990, 0.15, 'sq', d=0.06), 0.2)
_c = ui_cook.T_CARD0
add(sfx, _c, thump(60, 1.0, 0.3), 0.8); add(sfx, _c, noise(0.3, 0.001, 0.08), 0.3)
add(sfx, _c + 0.9, tone(1568, 0.6, 'sq', d=0.2), 0.22); add(sfx, _c + 0.98, tone(2093, 0.8, 'sq', d=0.3), 0.22)

# 5) quiet chiptune loop (120 BPM, Am-F-C-G)
beat = 0.5
prog = [(57, [69, 72, 76]), (53, [65, 69, 72]), (48, [64, 67, 72]), (55, [67, 71, 74])]
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
for bar in range(int(scene.DUR / (4 * beat)) + 1):
    root, ch = prog[bar % 4]; t0 = bar * 4 * beat
    for b in range(4):
        add(mus, t0 + b * beat, tone(mid(root - 12), beat * 0.9, 'tri', d=0.4), 0.5)
        add(mus, t0 + b * beat + beat / 2, noise(0.03, 0.0005, 0.01, hp=True), 0.15)
    for s16 in range(16):
        add(mus, t0 + s16 * beat / 4, tone(mid(ch[s16 % 3] + (12 if s16 % 8 >= 6 else 0)), beat / 4 * 0.9, 'sq', d=0.06), 0.18)
mix = sfx + mus * 0.22
mix /= np.abs(mix).max() / 0.9
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([mix, mix], 1) * 32767).astype('<i2').tobytes())
