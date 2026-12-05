"""Sound for the drill Short. Every mechanical sound is derived from the same sim clock as the picture."""
import math, sys, wave, numpy as np
import scene, ui_drill, world
SR = 48000; N = int(scene.DUR * SR)
rng = np.random.default_rng(4)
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

def thump(f=120, g=1.0, d=0.12):
    return g * P(tone(f, d * 3, d=d, fend=f * 0.4), noise(0.02, 0.0005, 0.006) * 0.5)

def whoosh(dur=0.45, g=0.4):
    n = int(dur * SR); x = np.convolve(rng.uniform(-1, 1, n), np.ones(40) / 40, 'same') * 5
    return g * x * np.sin(np.pi * np.arange(n) / n) ** 2

def lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, 'same')

# sim clock at audio rate
t_a = np.arange(N) / SR
S = np.interp(t_a, scene._TS, scene._CUM)
V = np.interp(t_a, scene._TS, scene._V)
w_fast = np.clip((np.log10(V) + 4) / 4, 0, 1)            # 0 in slow-mo, 1 at real speed

# 1) turbine whine: phase-locked to the rotor (f = 6,667 Hz x speed)
rot_phase = 2 * np.pi * ((scene.REV * S) % 1.0)
f_rot = scene.REV * V
audible = np.clip((f_rot - 60) / 200, 0, 1) * np.clip((14000 - f_rot) / 2000, 0, 1)
whine = (np.sin(rot_phase) + 0.25 * np.sin(2 * rot_phase) + 0.1 * np.sin(3 * rot_phase)) * audible
sfx += 0.32 * lowpass(whine, 1)

# 2) air: bright hiss at real speed, low rumble in slow-mo
wn = rng.uniform(-1, 1, N)
hiss = np.diff(np.concatenate([[0], wn])) * 0.5
rumble = lowpass(lowpass(wn, 60), 60) * 6
sfx += 0.12 * hiss * w_fast + 0.10 * rumble * (1 - w_fast)
# grinding while the bur cuts at speed
grind = lowpass(rng.uniform(-1, 1, N), 6) * (1 + 0.5 * np.sin(rot_phase * 2))
sfx += 0.05 * grind * w_fast

def crossings(rate, offset=0.0):
    c = np.floor(S * rate + offset)
    return np.nonzero(np.diff(c) > 0)[0] + 1

# 3) blade passes the air jet (12 per revolution): a whump each, when slow enough to hear separately
for i in crossings(scene.REV * scene.BLADES):
    if scene.REV * scene.BLADES * V[i] < 25:
        add(sfx, t_a[i], P(thump(130, 0.9, 0.07), noise(0.06, 0.004, 0.025) * 0.35), 0.8)

# 4) bearing balls orbit at 0.39x shaft speed: soft metallic tick per ball passing the jet side
for i in crossings(scene.REV * scene.CAGE * scene.N_BALLS):
    if scene.REV * scene.CAGE * scene.N_BALLS * V[i] < 25:
        g = 0.5 if 14.0 <= t_a[i] < 17.5 else 0.15
        add(sfx, t_a[i], P(tone(3800, 0.12, d=0.03) * 0.4, tone(5600, 0.08, d=0.015) * 0.2), g)

# 5) enamel chips: a crackle each time a chip leaves the bur (same seeds/rates as the particles)
for o in world.CHIP_BASE:   # same phases as the chip particles
    for i in crossings(world.CHIP_RATE, o):
        if world.CHIP_RATE * V[i] < 30:
            g = 0.35 if 17.5 <= t_a[i] < 25.0 else 0.08
            add(sfx, t_a[i], noise(0.012, 0.0002, 0.003, hp=True), g)

# 6) water droplets reaching the tooth
L3 = np.linalg.norm(scene.BUR_TIP + np.array([0.3, 2.0, 0.3]) - np.array(scene.WATER_PATH[-1]))
for o in world.WATER_BASE:   # same phases as the droplets
    for i in crossings(world.V_WATER / L3, o):
        if world.V_WATER / L3 * V[i] < 30 and t_a[i] > 6.5:
            g = 0.35 if 21.0 <= t_a[i] < 25.0 else 0.12
            add(sfx, t_a[i], tone(1200 + 600 * o, 0.09, d=0.03, fend=2600 + 600 * o), g)

# 7) presentation: title stamps, cut whooshes, captions, step chimes, slow-down / spin-up, final hit
for k, tt in enumerate([0.1, 0.22, 0.34]):
    add(sfx, tt, thump(100 - 10 * k, 1.0, 0.1)); add(sfx, tt, noise(0.04, 0.0005, 0.01), 0.5)
add(sfx, 0.72, tone(1320, 0.12, 'sq', d=0.05), 0.25); add(sfx, 0.80, tone(1760, 0.16, 'sq', d=0.07), 0.25)
for sh in scene.SHOTS[1:]:
    add(sfx, sh[0] - 0.2, whoosh(0.4, 0.35))
for t0, t1, cap, st in ui_drill.CAPTIONS:
    n = len(cap.replace('*', ''))
    for c in range(0, n, 2):
        add(sfx, t0 + c / 70.0, tone(1800, 0.02, 'sq', d=0.006), 0.07)
    if st and t0 == min(c[0] for c in ui_drill.CAPTIONS if c[3] == st):
        add(sfx, t0, tone(660, 0.1, 'sq', d=0.04), 0.2); add(sfx, t0 + 0.08, tone(990, 0.15, 'sq', d=0.06), 0.2)
add(sfx, 25.0, whoosh(0.8, 0.6))
add(sfx, 25.8, thump(60, 1.4, 0.3)); add(sfx, 25.8, noise(0.3, 0.001, 0.08), 0.6)
add(sfx, 26.9, tone(1568, 0.6, 'sq', d=0.2), 0.22); add(sfx, 26.98, tone(2093, 0.8, 'sq', d=0.3), 0.22)

# 8) quiet chiptune loop (120 BPM, Am-F-C-G)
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
