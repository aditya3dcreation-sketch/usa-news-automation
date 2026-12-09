# Dhandha Decoded — Hindi 2D Business Case Study Video Generator

Faceless, Hinglish **business case study** videos in a flat 2D animated documentary style
(₹-hook titles, cartoon character, money counters, cost-breakdown bars, "dark truth" lists,
burned-in Hindi captions, chapters). One JSON script → finished 1080p MP4 + thumbnail + upload text.

Sab kuch **offline aur free** hai: Piper (Hindi TTS), Chromium (animation), ffmpeg (encode).

## Setup (ek baar)
```bash
./setup.sh
```

## Video banao
```bash
node build.mjs episodes/chai-tapri            # full video  (~3 min video ≈ 2.5 min render)
node build.mjs episodes/chai-tapri --preview  # sirf har scene ka still + thumbnail (fast check)
node build.mjs episodes/chai-tapri --scenes=4-6 --preview   # kuch scenes hi
node build.mjs episodes/chai-tapri --fresh    # narration dobara generate karo
```
Output `episodes/<name>/out/`:
- `<name>.mp4` — 1920×1080, 25fps, voice + soft background music, loudness-normalized
- `thumbnail.jpg` — 1920×1080
- `upload.txt` — title, description, auto chapters (timestamps), tags

## Naya episode
`episodes/chai-tapri` copy karo aur `script.json` edit karo. Har scene = ek `type` + `narration`.

| type | kya dikhata hai | fields |
|---|---|---|
| `hook` | bada ₹ number, girte coins, shocked character | `big`, `sub`, `question`, `character` |
| `title` | "BUSINESS CASE STUDY" title card | `kicker`, `title`, `sub` |
| `character` | character + speech bubble (+ prop) | `character`, `text`, `prop` (stall/office/rain/chai/coin), `mood` (happy/shock/sad/think) |
| `counter` | ginti chalta hua number | `label`, `from`, `to`, `prefix`, `suffix`, `note`, `icon` |
| `math` | `₹15 × 600 = ₹9,000` lines | `title`, `lines` (tokens), `result` |
| `breakdown` | animated cost bars | `title`, `items` [{label,value,decimals}], `total` |
| `list` | points (secrets / `tone: "dark"` for काला सच) | `title`, `items`, `icons` |
| `versus` | do column comparison | `left`/`right` {title, items} |
| `outro` | subscribe CTA | `character`, `next` |

Tips
- **`narration` poora Devanagari mein likho** (बिज़नेस, केस स्टडी) — Hindi voice English spelling theek nahi bolti. On-screen text Hinglish ho sakta hai.
- `chapter` key wale scenes YouTube chapters ban jaate hain.
- Characters `characters` block mein define karo (skin, shirt, hair, moustache, apron, glasses, cap).
- Channel naam / voice speed / music: `channel.json`.
- Numbers ko "अनुमान" bolo aur disclaimer rakho — case studies trust par chalti hain.

## Structure
```
build.mjs            pipeline: TTS → audio mix → frame render → mux → thumbnail/metadata
renderer/            HTML/CSS/SVG animation engine (scenes.js = templates, art.js = character/props)
episodes/*/script.json
channel.json
```
