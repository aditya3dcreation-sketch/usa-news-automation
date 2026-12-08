"""Generate a soft ambient synth pad (original, royalty-free) as music.wav.
usage: python music.py <out_dir> <seconds>"""
import sys
import numpy as np, soundfile as sf
out, secs = sys.argv[1], float(sys.argv[2])
sr = 48000
t = np.arange(int(sr * secs)) / sr
chords = [[110.0, 164.81, 220.0, 261.63], [87.31, 130.81, 174.61, 220.0],
          [98.0, 146.83, 196.0, 246.94], [82.41, 123.47, 164.81, 207.65]]   # Am F G E
bar = 7.0
sig = np.zeros_like(t)
for ci in range(int(secs // bar) + 1):
    ch = chords[ci % 4]
    s0, s1 = ci * bar, ci * bar + bar + 1.5
    m = (t >= s0) & (t < s1)
    tt = t[m] - s0
    env = np.minimum(1, tt / 1.5) * np.minimum(1, np.maximum(0, (s1 - t[m]) / 1.5))
    for f in ch:
        sig[m] += env * (np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*2*f*tt + 0.5) + 0.15*np.sin(2*np.pi*f*1.003*tt))
pulse = 0.5 + 0.5 * np.sin(2*np.pi*(120/60)*t)   # gentle 120bpm swell
sig *= 0.75 + 0.25 * pulse
sig += 0.25 * np.sin(2*np.pi*55*t) * (0.5 + 0.5*np.sin(2*np.pi*t/bar))
sig /= np.abs(sig).max()
fade = np.minimum(1, np.minimum(t / 1.0, (secs - t) / 2.0))
sf.write(f"{out}/music.wav", np.stack([sig*fade, sig*fade], 1) * 0.8, sr)
