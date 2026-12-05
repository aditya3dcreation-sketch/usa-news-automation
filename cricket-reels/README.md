# Cricket / IPL Explainer Reel Maker 🏏

Ek JSON script likho → **1080×1920 MP4 reel** ban jaati hai: animated stats, player cards, batting-order list aur comparison bars, **Hindi AI voiceover**, whoosh sound effects, aur optional background music.

## Setup (ek baar)

```bash
# Node 18+ chahiye, aur ffmpeg bhi
npm install                      # playwright
npx playwright install chromium
pip install edge-tts             # free Hindi/English voiceover, API key nahi chahiye
```

## Reel banana

```bash
node render.js episodes/impact-player.json              # full HD → out/impact-player.mp4
node render.js episodes/impact-player.json --preview    # half-res, jaldi check karne ke liye
node render.js episodes/impact-player.json --still 12   # 12th second ka PNG (design check)
node render.js episodes/x.json --no-voice               # bina voiceover ke
```

Naya episode: `episodes/` mein koi JSON copy karo, text/numbers badlo, aur render karo.
`episodes/template-team-review.json` = batting-order / team-review style (player cards, purse, bars, auction targets, CTA).

## Episode JSON

```jsonc
{
  "brand": { "logoText": "CRIC EXPLAINED", "logo": "assets/logo.png",   // logo image optional
             "handle": "@YOUR*CHANNEL*", "primary": "#D3202F", "accent": "#F7C325",
             "background": "assets/stadium.jpg" },                      // optional bg photo
  "voice": "hi-IN-MadhurNeural",      // ya hi-IN-SwaraNeural (female), en-IN-PrabhatNeural
  "rate": "+18%",                     // bolne ki speed
  "music": "assets/music.mp3",        // optional, royalty-free track; "musicVolume": 0.14
  "sfx": true,                        // scene change par whoosh
  "captions": false,                  // true = voiceover ke subtitles
  "scenes": [ ... ]
}
```

Text mein `*word*` = accent (yellow) colour, `\n` = nayi line.
Har scene ki length voiceover (`vo`) se apne aap set hoti hai; `"dur": 5` dekar minimum length de sakte ho.
**Tip:** `vo` ko Devanagari mein likho aur English shabd (rule, batter, over) English mein hi rakho, tab pronunciation sabse achha aata hai.

| type | kya dikhata hai | main fields |
|---|---|---|
| `title` | episode opener + ghoomti ball | `kicker, title, badge, sub, image` |
| `bigstat` | bada counting number | `label, value, prefix, suffix, decimals, unit, value2, unit2, chips` |
| `player` | player card + stat | `tag, name, image, bignum, value, unit, sub, chip` |
| `duo` | 2 players aamne-saamne | `title, left{name,image,value,unit,tag}, right{…}, vsText, foot` |
| `bars` | comparison bars | `title, items[{label,value}], chips` |
| `list` | numbered slots (`?` se reveal) | `title, items[{text,sub}], slots` |
| `points` | step-by-step explainer | `title, items[{icon,text,sub}]` |
| `grid` | 2×2 cards + YES/NO stamp | `title, cards[{icon or image,title,stamp,ok}]` |
| `cta` | comment / follow ending | `title, avatars[{name,image}], button, foot` |

Kisi number ko count-up nahi karna (jaise saal "2023"): `"count": false`.

## Player photos
Transparent-background PNG cutouts `assets/` mein rakho aur `"image": "assets/kohli.png"` likho.
Image nahi diya toh placeholder silhouette dikhega. Sirf wahi photos/logos use karo jinka aapke paas haq ho (khud banaye, licensed, ya free-to-use).
Stats daalne se pehle official source (iplt20.com, ESPNcricinfo) se check zaroor karo.

## Notes
- 85 sec ki reel ~6 min mein render hoti hai (4-core machine). `--preview` kaafi tez hai.
- Corporate proxy ke peeche TTS SSL error de toh: `REEL_CA_BUNDLE=/path/to/ca.pem`.
- Fonts: Anton, Oswald, Teko (Devanagari) — SIL Open Font License.
