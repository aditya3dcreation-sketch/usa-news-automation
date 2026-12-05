# Cost-Breakdown Explainer Video Generator (Reels / Shorts, 9:16)

Ek JSON script do → poora vertical explainer video ban jaata hai:
paper background, hero item upar, har item ke saath bada red **"APPROX ₹X / $X"** stamp,
running total, final bill/receipt, aur **COMMENT** call-to-action + AI voiceover + sound effects.

Do ready-made examples:

| Audience | Script | Voice | Currency |
|---|---|---|---|
| 🇮🇳 India (Hindi/Hinglish) | `scripts/india_ladakh_bike_trip.json` | Hindi (`hm_omega`) | ₹, Indian commas (1,50,000) |
| 🇺🇸 USA / UK / CA / AU | `scripts/usa_dog_first_year_cost.json` | US English (`am_michael`) | $, US commas |

## Setup (ek baar)

```bash
pip install -r requirements.txt          # ffmpeg bhi install hona chahiye
mkdir -p models
curl -L -o models/kokoro.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -L -o models/voices.bin  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```
Color emoji font chahiye (Linux: `fonts-noto-color-emoji`; Mac/Windows ka built-in chalega),
ya har item ke liye apni `image` (PNG, transparent background best) do.

## Video banana

```bash
python make_video.py scripts/india_ladakh_bike_trip.json
python make_video.py scripts/usa_dog_first_year_cost.json
python make_video.py scripts/xyz.json --tts edge   # Microsoft neural voice (zyada natural)
python make_video.py scripts/xyz.json --tts none   # bina awaaz, jaldi preview
```
Output `output/` folder mein: `.mp4` (1080x1920, 30fps), `.srt` subtitles, `_upload.txt` (title, description, hashtags).

## Naya video — JSON fields

```jsonc
{
  "brand": "PAISA BREAKDOWN",          // top par channel/series naam
  "hero": "🏍️",  "hero_image": "assets/images/bike.png",   // emoji ya apni image
  "currency": "₹", "number_style": "IN",  // "IN" = 1,50,000   "US" = 150,000
  "voice": { "engine": "kokoro", "voice": "hm_omega", "lang": "hi", "speed": 1.05 },
  "intro":  { "title_lines": ["LINE 1", "LINE 2"], "subtitle": "...", "say": "voiceover" },
  "items": [ { "name": "Petrol", "icon": "⛽", "image": "optional.png", "price": 7000,
               "note": "chhoti line (optional)", "bill_name": "bill mein chhota naam", "say": "..." } ],
  "total":  { "label": "bill ka heading", "say": "..." },
  "outro":  { "cta": "COMMENT", "text": "line 1\nline 2", "say": "..." },
  "music": "assets/music.mp3", "music_volume": 0.12,   // optional background music
  "upload": { "title": "...", "description": "...", "hashtags": ["#shorts"] }
}
```

### Voice options
- **Kokoro (offline, free):** Hindi `hm_omega`, `hm_psi` (male), `hf_alpha`, `hf_beta` (female) with `"lang": "hi"`;
  US English `am_michael`, `am_adam`, `af_heart`, `af_bella` with `"lang": "en-us"`.
  Hindi `say` text Devanagari mein likho aur numbers shabdon mein ("सोलह हज़ार") — pronunciation sahi aati hai.
- **Edge TTS (internet, free, best Hindi):** `{"engine": "edge", "voice": "hi-IN-MadhurNeural", "rate": "+8%"}`
  ya `en-US-GuyNeural`, `en-US-AriaNeural`, `en-GB-RyanNeural`.

## Tips — India vs USA/Tier-1
- **India:** Hinglish on-screen text, relatable topics (bike trip, shaadi kharcha, iPhone EMI, PG rent, Goa trip), ₹ in Indian commas, CTA "Comment LADAKH".
- **USA/UK/CA/AU:** high-CPM finance/lifestyle topics (cost of owning a dog/car/Tesla, wedding, moving to NYC, home gym), fast pace, CTA to comment a keyword for "part 2".
- Prices hamesha "APPROX" rakho aur description mein likho ki estimates hain.
