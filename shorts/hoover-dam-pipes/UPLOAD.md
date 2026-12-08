# Upload kit: Hoover Dam pipes Short

**Video file:** `hoover-dam-pipes.mp4` (1080x1920, 57s, H.264 + AAC)

## Title (pick one)
1. Why Hoover Dam Has 582 Miles of Pipe Buried Inside It #hooverdam #engineering
2. Why Hoover Dam Would Have Taken 125 Years to Cool Down #hooverdam #concrete
3. How Ice Water Saved Hoover Dam From Cracking Itself Apart #hooverdam

## Description
In 1933, engineers faced a problem: 3 million cubic yards of hardening concrete gives off enormous heat. Poured all at once, Hoover Dam would have needed about 125 years to cool, and it would have cracked as it shrank.
Their fix: build it as hundreds of separate blocks, run 582 miles of steel pipe through them, pump river water and then ice water through the pipes, and finally fill every pipe and gap with grout.

#hooverdam #engineering #history #civilengineering #shorts

## Fact check (verify before posting)
- 582 miles of 1-inch steel cooling pipe, the ~125-year cooling estimate, the 5-ft lifts, and the 1,000 tons/day ice plant all come from the US Bureau of Reclamation's Hoover Dam history pages (usbr.gov/lc/hooverdam). Check them once.
- "3 million+ cubic yards" refers to the dam itself (~3.25M). Including the power plant and other works, the total is ~4.36M.

## Rebuild
```
python music.py <work> 58
python tts.py kokoro-v1.0.onnx voices-v1.0.bin <work>   # Kokoro voice, am_michael
python render.py <work>                                  # writes <work>/short.mp4
```
Narration text lives in `script.py`. Change the lines, re-run, and you get a new Short.
