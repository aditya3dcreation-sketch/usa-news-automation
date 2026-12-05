"""Sound for the F1 Short. Every sound is derived from the same sim clock / crank angle as the picture."""
import math, sys, wave, numpy as np
import scene, ui_f1v2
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

t_a = np.arange(N) / SR
S = np.interp(t_a, scene._TS, scene._CUM) + scene.S0
V = np.interp(t_a, scene._TS, scene._V)
theta = 360.0 * scene.REV * S                        # unwrapped crank angle (deg), same as the picture
w_fast = np.clip((np.log10(V) + 2.4) / 2.4, 0, 1)    # 0 in slow-mo, 1 at real speed

# 1) engine scream: 6 cylinders x 4-stroke -> 3 firings per crank turn; phase-locked to the crank
ph = 2 * np.pi * theta / 120.0
f_fire = scene.REV * 3 * V
aud = np.clip((f_fire - 60) / 250, 0, 1)
scream = sum(np.sin(h * ph) / h ** 0.9 for h in range(1, 9)) * aud
scream += 0.25 * np.sin(0.5 * ph) * aud                       # cylinder-to-cylinder rasp
sfx += 0.28 * scream
# exhaust crackle, rises with revs
sfx += 0.07 * np.diff(np.concatenate([[0], rng.uniform(-1, 1, N)])) * aud * (0.6 + 0.4 * np.sin(ph * 0.5))
# intake roar (low-passed noise) at real speed
sfx += 0.10 * lowpass(rng.uniform(-1, 1, N), 8) * w_fast

def events(offset_deg):
    c = np.floor((theta - offset_deg) / 720.0)
    return np.nonzero(np.diff(c) > 0)[0] + 1

# 2) slow-mo events, per cylinder, locked to each cylinder's own cycle position
for (sg, k), fire in scene.FIRE.items():
    for i in events(fire):                                     # spark + bang at omega = 360
        if V[i] < 0.02:
            t = t_a[i]; g = 1.0 if scene.T_STEPS[1] <= t < scene.T_STEPS[3] else 0.55
            add(sfx, t, P(thump(75, 1.1, 0.16), noise(0.12, 0.001, 0.04) * 0.6, tone(180, 0.2, 'saw', d=0.06) * 0.4), g)
            for j in range(10):
                add(sfx, t + rng.uniform(0, 0.05), noise(0.01, 0.0002, 0.003, hp=True), 0.5 * g)
    for i in events(fire - 360 + 714):                         # intake valve opens (omega ~ 714)
        if V[i] < 0.02:
            g = 0.7 if scene.T_STEPS[0] <= t_a[i] < scene.T_STEPS[1] else 0.25
            add(sfx, t_a[i], P(tone(2600, 0.05, d=0.012) * 0.5, noise(0.03, 0.0005, 0.01, hp=True) * 0.4), g)
            add(sfx, t_a[i] + 0.02, whoosh(0.4, 0.22 * g))
    for i in events(fire - 360 + 534):                         # exhaust valve opens (omega ~ 534)
        if V[i] < 0.02:
            g = 0.7 if scene.T_STEPS[3] <= t_a[i] < scene.T_STEPS[4] else 0.25
            add(sfx, t_a[i], P(tone(1900, 0.05, d=0.012) * 0.5, noise(0.03, 0.0005, 0.01, hp=True) * 0.4), g)
            add(sfx, t_a[i] + 0.01, lowpass(noise(0.35, 0.002, 0.12), 12) * 2.2, 0.5 * g)
    for i in events(fire + 0.0):                               # piston reaches TDC each turn: soft thunk
        pass

# 3) crank thunks twice per turn in slow-mo while the crank shot is on screen
for i in events(0.0):
    pass
cnt = np.floor(theta / 180.0)
for i in np.nonzero(np.diff(cnt) > 0)[0] + 1:
    if V[i] < 0.02 and scene.T_STEPS[2] <= t_a[i] < scene.T_STEPS[3]:
        add(sfx, t_a[i], thump(95, 0.5, 0.07), 0.8)

# 4) presentation: title stamps, cut whooshes, captions, step chimes, spin-up, final hit
for k, tt in enumerate([scene.T_COLD + 0.05, scene.T_COLD + 0.17, scene.T_COLD + 0.29]):
    add(sfx, tt, thump(100 - 10 * k, 1.0, 0.1)); add(sfx, tt, noise(0.04, 0.0005, 0.01), 0.5)
add(sfx, scene.T_COLD + 0.6, tone(1320, 0.12, 'sq', d=0.05), 0.25); add(sfx, scene.T_COLD + 0.68, tone(1760, 0.16, 'sq', d=0.07), 0.25)
for sh in scene.SHOTS[1:]:
    add(sfx, sh[0] - 0.2, whoosh(0.4, 0.35))
for t0, t1, cap, st in ui_f1v2.CAPTIONS:
    n = len(cap.replace('*', ''))
    for c in range(0, n, 2):
        add(sfx, t0 + c / 70.0, tone(1800, 0.02, 'sq', d=0.006), 0.07)
    if st and t0 == min(c[0] for c in ui_f1v2.CAPTIONS if c[3] == st):
        add(sfx, t0, tone(660, 0.1, 'sq', d=0.04), 0.2); add(sfx, t0 + 0.08, tone(990, 0.15, 'sq', d=0.06), 0.2)
_c = ui_f1v2.T_CARD0
add(sfx, _c, thump(60, 1.4, 0.3)); add(sfx, _c, noise(0.3, 0.001, 0.08), 0.6)
add(sfx, _c + 1.1, tone(1568, 0.6, 'sq', d=0.2), 0.22); add(sfx, _c + 1.18, tone(2093, 0.8, 'sq', d=0.3), 0.22)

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
