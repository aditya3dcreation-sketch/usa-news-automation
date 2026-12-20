"""generated score for a film (never copyright-claimed).
python3 tools/score.py vo.wav score.wav [mood=noir] [hits=4.2,24.7] [drops=0:3,22:24.5] [pulse=8:20]
mood: noir (default for this series: sub drone, low strings, glassy notes), dark, mystery, epic.
hits: big moments (riser + impact). drops: stretches where the music falls away under a line. pulse: low ostinato ranges."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import soundfile as sf, numpy as np, audio
vo, out = sys.argv[1], sys.argv[2]
mood = sys.argv[3] if len(sys.argv) > 3 and '=' not in sys.argv[3] else 'noir'
kw = dict(a.split('=', 1) for a in sys.argv[3:] if '=' in a)
mood = kw.get('mood', mood)
info = sf.info(vo); end = info.duration + 2.0; N = int(audio.SR * end)
rng = lambda s: [tuple(float(x) for x in p.split(':')) for p in s.split(',') if p]
cues = dict(hits=[float(x) for x in kw.get('hits', '').split(',') if x], drops=rng(kw.get('drops', '')))
if kw.get('pulse'): cues['pulse'] = rng(kw['pulse'])
m = audio.noir(N, cues, []) if mood == 'noir' else audio.epic(N, cues, []) if mood == 'epic' else audio.score(N, mood, [])
m = m / (np.abs(m).max() + 1e-9) * .8
sf.write(out, m.astype(np.float32), audio.SR); print(out, f'{end:.1f}s', mood)
