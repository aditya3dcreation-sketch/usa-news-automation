# Reel Series Maker 🎬

Hindi motion-graphics reels (bokeh background, pop-in bold text, phone mockups, typing chat box, check/confetti, flow cards)
**JSON script se automatic 1080×1920 MP4** banata hai. Pehli series: **"15 Days of Learning Claude"** (Day 1–15 ready).

## Setup (ek baar)

```bash
# Node 18+ aur ffmpeg chahiye
npm install
npx playwright install chromium
pip install edge-tts        # Hindi neural voiceover (best)
# offline fallback: sudo apt install espeak-ng   ya   pip install piper-tts + Hindi model .voices/ me
```

## Reel banao

```bash
# Ek din ki reel
node src/build.js series/claude-15-days/day01.json

# AI voiceover (Hindi male voice) + background music ke saath
node src/build.js series/claude-15-days/day01.json --tts --music assets/music.mp3

# Poori 15 din ki series ek saath
node src/build.js series/claude-15-days --tts --music assets/music.mp3

# Sirf jaldi se still preview dekhna ho
node src/build.js series/claude-15-days/day03.json --preview
```

Output: `output/claude-15-days/day01.mp4` + `day01.txt` (Instagram caption, hashtags, aur voiceover script timing ke saath).

| Option | Kaam |
|---|---|
| `--tts` | Har scene ka `voice` text bolwata hai. Engine apne aap chuna jata hai: **edge** (Microsoft neural Hindi, internet chahiye, best) → **piper** (offline, `.voices/hi_IN-pratham-medium.onnx` ho toh) → **espeak** (offline, robotic). Female: `--voice hi-IN-SwaraNeural` |
| `--tts-engine edge\|piper\|espeak` | Engine khud fix karo |
| `--music file.mp3` | Background music (loop + voice ke neeche dheema) |
| `--no-sfx` | Pop / whoosh sound effects band |
| `--preview` | Har scene ki ek still image + contact sheet |
| `--fps 30` `--scale 2` | Quality settings (scale 2 = 1080×1920) |

Agar Playwright ka browser na mile toh `CHROME_PATH=/path/to/chrome node src/build.js ...`.

## Reference reel jaisi awaaz

Reference reel mein energetic male awaaz hai, tez aur lagataar bolne wali (pitch ~134 Hz).
Isliye `series.json` mein Edge voice ko `ttsRate: +14%` aur `ttsPitch: +3Hz` par set kiya hai. Aur bhi milana ho toh:

```bash
node src/build.js series/claude-15-days/day01.json --tts --rate +18% --pitch +5Hz
```

**Sabse realistic: ElevenLabs** (free plan bhi hai). elevenlabs.io par Voice Library se energetic Hindi male voice chuno,
ya *apni khud ki awaaz* 1–2 minute record karke clone karo, phir uska Voice ID do:

```bash
export ELEVENLABS_API_KEY=xxxxxxxx     # elevenlabs.io > Profile > API Keys
node src/build.js series/claude-15-days --tts --eleven-voice <VOICE_ID>
```
(ya `series.json` mein `"elevenVoiceId"` bhar do). Key set ho toh ElevenLabs pehle try hota hai, warna Edge → Piper → espeak.

> Kisi doosre creator ki awaaz uski ijaazat ke bina clone mat karo. Ye unki pehchaan hai, aur platforms aisi reels hata bhi dete hain.

## Apni awaaz mein record karna hai?

`day01.txt` mein har scene ki line di hai. Har line alag file mein record karo:

```
voice/claude-15-days/day01/01.mp3
voice/claude-15-days/day01/02.mp3
...
```

Build chalate hi recordings automatically lag jayengi, aur **har scene ki length aapki awaaz ke hisaab se adjust ho jayegi**
(animation timing bhi usi ratio mein stretch hoti hai). Jo scene record nahi kiya, uske liye `--tts` ya fixed `dur` use hota hai.

## Branding

`series/claude-15-days/series.json` mein `handle` (`@yourhandle`) apna Instagram handle daalo. Wahi har reel ke neeche dikhega.

## Script format (nayi reel / nayi series)

Nayi series ke liye `series/<naam>/` folder banao, usme `series.json` (defaults) aur `day01.json`, `day02.json` waghera rakho.
Har scene:

```json
{ "bg": "purple", "voice": "बोलने वाली लाइन", "dur": 3.5, "center": false, "items": [
  { "t": "small", "text": "क्या आप भी", "at": 0 },
  { "t": "big",   "text": "बिना *वीडियो* एडिटिंग", "color": "yellow", "hl": "pink", "at": 0.5 }
]}
```

- `bg`: `purple violet teal brown navy green wine plum dark`
- `at`: scene shuru hone ke kitne second baad element aaye. `out`: kab gayab ho
- `*shabd*`: highlight color mein dikhta hai
- `color`/`hl`: `yellow cyan green pink orange white red blue` ya koi bhi `#hex`

| `t` (element) | Fields |
|---|---|
| `small` `big` `huge` `muted` | `text`, `color`, `hl`, `size`, `type:true` (typing effect) |
| `pill` | `text`, `style` (`white pink yellow green`), `strike` (kaat-ne ka time) |
| `badge` | `text`, `color` |
| `count` | `from`, `to`, `dur` (number gin-ta hua) |
| `dots` | `n` |
| `flow` | `steps:[{icon,text,color}]`, `gap` (boxes arrows ke saath) |
| `list` | `items:[...]`, `gap`, `numbered` |
| `search` | `text` (URL bar typing) |
| `chat` | `title`, `text` (prompt typing), `speed`, `sendAt` |
| `answer` | `text` (jawab typing) |
| `check` | green tick + confetti |
| `emoji` | `e`, `size`, `glow` |
| `clock` | ghoomti ghadi |
| `phones` | `phones:[{img or emoji, caption}]`, `tag`, `timer` (1–3 phone mockups; `img` = apni image ka path) |
| `stat` | `text` (👁 views pill) |
| `space` | `h` |

Day 2–15 `tools/make_series.py` se generate hote hain (content wahan edit karke `python3 tools/make_series.py` chalao).

## Series plan — 15 Days of Learning Claude

1. Claude kholo, pehli kahani likhwao
2. Kahani → scene by scene
3. Character Sheet (har scene mein same kirdaar)
4. Image prompts likhwana
5. AI se images banana
6. Voiceover script (30 sec ≈ 75 shabd)
7. Voiceover record / AI voice
8. Images ko animate karna
9. Mobile par sab jodna
10. Captions / subtitles
11. Music aur sound effects
12. Pehle 3 second ka hook
13. Caption, hashtag, cover
14. 30 din ka content plan + analytics
15. Poora workflow (finale)
