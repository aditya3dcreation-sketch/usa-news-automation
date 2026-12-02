import math, sys, wave, numpy as np
import scene, ui
SR = 48000; N = int(scene.DUR * SR)
rng = np.random.default_rng(3)
sfx = np.zeros(N); mus = np.zeros(N)

def add(buf, t, sig, g=1.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0: return
    j = min(N, i + len(sig)); buf[max(i,0):j] += g * sig[max(0,-i):j - i]

def env(n, a=0.002, d=0.1):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)

def tone(f, dur, wave_='sine', a=0.002, d=0.1, fend=None):
    n = int(dur * SR); t = np.arange(n) / SR
    ff = f if fend is None else f * (fend / f) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(ff) / SR
    if wave_ == 'sine': w = np.sin(ph)
    elif wave_ == 'sq': w = np.sign(np.sin(ph)) * 0.6
    elif wave_ == 'tri': w = 2 / np.pi * np.arcsin(np.sin(ph))
    else: w = 2 * ((ph / 2 / np.pi) % 1) - 1
    return w * env(n, a, d)

def noise(dur, a=0.001, d=0.05, hp=False):
    n = int(dur * SR); w = rng.uniform(-1, 1, n)
    if hp: w = np.diff(np.concatenate([[0], w]))
    return w * env(n, a, d)

class Sig(np.ndarray):
    pass

def P(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n)
    for x in xs: o[:len(x)] += x
    return o

def click(g=1.0):   # punchy watch tick: transient + metallic ring + low body
    return g * P(noise(0.03, 0.0003, 0.004, hp=True) * 1.2, tone(3200, 0.06, d=0.012) * 0.5,
                 tone(1450, 0.08, d=0.02) * 0.4, tone(160, 0.08, d=0.03, fend=90) * 0.9)

def thump(f=120, g=1.0, d=0.12):
    return g * P(tone(f, d * 3, d=d, fend=f * 0.4), noise(0.02, 0.0005, 0.006) * 0.5)

def whoosh(dur=0.45, g=0.4):
    n = int(dur * SR); w = rng.uniform(-1, 1, n)
    k = np.ones(40) / 40; w = np.convolve(w, k, 'same') * 5
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return g * w * e

ts = np.arange(0, scene.DUR, 1 / 4000.0)
S = scene.sim_time(ts); V = np.array([scene.speed(t) for t in ts])
# --- watch ticks: every integer second of sim time
k = np.floor(S)
for i in np.nonzero(np.diff(k) > 0)[0]:
    t = ts[i + 1]; v = V[i]
    if v > 0.5:
        add(sfx, t, click(), 1.0)
        add(sfx, t + 0.012, tone(900, 0.05, d=0.01), 0.15)
    else:   # slow-mo motor step (1/30): zap while coil driven, whoosh of rotor, clunk on landing
        dz = scene.DRIVE_T / v; fl = scene.STEP_T / v
        zap = P(tone(110, dz, 'saw', a=0.005, d=10) * 0.6, tone(220, dz, 'sq', a=0.005, d=10) * 0.25, noise(dz, 0.002, 10) * 0.35)
        zap *= np.minimum(1, (dz - np.arange(len(zap)) / SR) / 0.03).clip(0, 1)
        add(sfx, t, zap, 0.9)
        add(sfx, t, thump(70, 1.0, 0.2), 1.0)
        add(sfx, t + 0.02, whoosh(fl, 0.6))
        add(sfx, t + fl, click(1.3)); add(sfx, t + fl, thump(90, 1.0, 0.18), 1.0)
        add(sfx, t + fl + 0.25, click(0.45)); add(sfx, t + fl + 0.5, click(0.2))
        for j in range(18):   # spark crackle
            add(sfx, t + rng.uniform(0, dz * 1.6), noise(0.012, 0.0002, 0.003, hp=True), 0.5)
# --- crystal: each vibration cycle while on-screen frequency is slow enough to see
cyc = np.floor(S * scene.F_XTAL)
for i in np.nonzero(np.diff(cyc) > 0)[0]:
    t = ts[i + 1]; hz = scene.F_XTAL * V[i]
    if hz < 8:
        add(sfx, t, P(tone(2600, 0.25, d=0.06) * 0.35, tone(5200, 0.1, d=0.02) * 0.15, thump(150, 0.6, 0.06)), 0.9)
        add(sfx, t + 0.03, tone(1400 + 200 * (int(cyc[i + 1]) % 4), 0.05, 'sq', d=0.02), 0.12)  # counter bleep
# crystal hum while at 1/30 (32768/30 = 1092 Hz) and during ramp when audible
seg = np.arange(N) / SR
hzs = scene.F_XTAL * np.interp(seg, ts, V)
amp = np.where((hzs > 40) & (hzs < 3000), 0.05, 0.0)
amp = np.convolve(amp, np.ones(2400) / 2400, 'same')
sfx += amp * np.sin(2 * np.pi * np.cumsum(np.minimum(hzs, 3000)) / SR)
# --- slow-down tape sweep, shot whooshes, title stamps, captions, final card
add(sfx, 4.0, tone(900, 2.2, 'saw', a=0.05, d=3, fend=60), 0.18)
for s in scene.SHOTS[1:]:
    add(sfx, s[0] - 0.2, whoosh(0.4, 0.35))
for i, t in enumerate([0.1, 0.22, 0.34]):
    add(sfx, t, thump(100 - 10 * i, 1.0, 0.1)); add(sfx, t, noise(0.04, 0.0005, 0.01), 0.5)
add(sfx, 0.72, tone(1320, 0.12, 'sq', d=0.05), 0.25); add(sfx, 0.80, tone(1760, 0.16, 'sq', d=0.07), 0.25)
for t0, t1, cap, st in ui.CAPTIONS:
    n = len(cap.replace('*', ''))
    for c in range(0, n, 2):
        add(sfx, t0 + c / 70.0, tone(1800, 0.02, 'sq', d=0.006), 0.07)
    if st and t0 == min(c[0] for c in ui.CAPTIONS if c[3] == st):
        add(sfx, t0, tone(660, 0.1, 'sq', d=0.04), 0.2); add(sfx, t0 + 0.08, tone(990, 0.15, 'sq', d=0.06), 0.2)
add(sfx, 25.6, thump(60, 1.4, 0.3)); add(sfx, 25.6, noise(0.3, 0.001, 0.08), 0.6)
add(sfx, 26.7, tone(1568, 0.6, 'sq', d=0.2), 0.22); add(sfx, 26.78, tone(2093, 0.8, 'sq', d=0.3), 0.22)
# --- quiet chiptune loop: 120 BPM, Am-F-C-G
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
mus *= 0.22   # keep music well under the SFX
mix = sfx + mus
mix /= np.abs(mix).max() / 0.9
st = np.stack([mix, mix], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
