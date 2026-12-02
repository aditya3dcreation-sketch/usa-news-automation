# Channel setup — TINY WARS

Saari images `channel/assets/` mein hain. Naam badalna ho to `channel/brand.js` mein `BRAND.name`
badlo aur `NODE_PATH=$(npm root -g) node engine/brand.js` chalao — sab dobara ban jaayega.

---

## 1. Channel banao (10 min)
1. YouTube kholo → profile photo → **Create a channel**.
2. **Brand Account** wala option chuno (custom naam). Isse baad mein team/editor add kar sakte ho
   aur channel aapke personal naam se alag rahta hai.
3. Name: **Tiny Wars** · Handle: **@tinywarsanimated** (Dec 2026 mein khaali tha — jaldi le lo).

## 2. Branding (YouTube Studio → Customization → Branding)
| Cheez | File | YouTube ki zarurat |
|---|---|---|
| Picture | `profile.png` | 800×800, circle mein dikhega |
| Banner | `banner.png` | 2560×1440, text 1546×423 safe area ke andar hai (`banner_mobile_preview.png` = phone par kaisa dikhega) |
| (Option) | `profile_poster.png`, `banner_poster.png` | zyada "war poster" wala look |
| Video watermark | `watermark.png` | 150×150, "Entire video" par lagao (subscribe button banta hai) |

## 3. Description (Customization → Basic info) — copy-paste
```
Every night you fight tiny wars — against your phone, your cravings, your laziness,
your own head. Nobody sees them. Most of us lose.

Tiny Wars makes short animated films about those fights: doomscrolling, lust, gaming,
junk food, overthinking — and the small, hard ways to win.

No lectures. No voiceover. Just a short story that hits.

⚔️ New film every week.
```
- **Links:** abhi koi nahi. Baad mein Instagram/TikTok jab ban jaaye.
- **Contact email:** ek alag Gmail banao (jaise tinywarsanimated@...) — personal email mat daalo.

## 4. Settings (Studio → Settings)
**Channel → Basic info**
- Country: jahan aap rehte ho (India) — sach likhna zaroori hai, payment/tax isi se hota hai.
- Keywords:
  `tiny wars, animated short film, animation, self improvement, discipline, motivation, doomscrolling, dopamine, phone addiction, short film, storytime animation`

**Channel → Advanced settings**
- Audience: **"No, set this channel as not made for kids"** ⚠️ ZAROORI.
  Cartoon style dekh kar YouTube "kids" maan sakta hai — tab comments, notifications aur
  achhi ads band ho jaati hain. Hamare topics teens/adults ke liye hain.

**Upload defaults → Basic info** (har video par apne aap lag jaayega)
- Title: (khali chhodo)
- Description:
```
{one line hook}

Tiny Wars — short animated films about the small wars you fight every night.
⚔️ New film every week. Subscribe if you're fighting one too.

#animation #shortfilm #selfimprovement
```
- Tags: `animation, short film, animated short film, self improvement, motivation, discipline`
- Visibility: **Private** (pehle check karo, phir schedule)

**Upload defaults → Advanced settings**
- Category: **Film & Animation**
- Video language + Title/description language: **English**
- License: Standard YouTube License
- Comments: On, "Hold potentially inappropriate comments for review"
- Altered or synthetic content: **No** (yeh cartoon hai, asli insaan/ghatna jaisa nahi dikhta)

## 5. Playlists (Content → Playlists → New)
- **Short Films** — saari lambi films
- **Bad Habits** — doomscrolling, lust, gaming, junk food...
- **Shorts** — 9:16 clips

Home tab (Customization → Layout): **Channel trailer** = sabse achhi film,
Featured section = "Short Films" playlist.

## 6. Har video upload checklist
1. `node engine/render.js films/<name>/<film>.js` → MP4
2. Thumbnail: `channel/brand.js` mein `thumb_<name>` banao → 1280×720 (<2 MB)
3. Title — 2 style test karo:
   - `DOOMSCROLLING | a short film`
   - `Your Thumb Is Lying To You.`
4. End screen (aakhri 10–15 sec): "Subscribe" + "Best for viewer" video.
5. Schedule: hafte mein **1 film** fix din par (US audience ke liye shaam 6–8 PM EST ≈ subah 4:30–6:30 AM IST).
6. Usi film se **2–3 Shorts** (9:16, 30–50 sec, sabse strong moment) — film se 1–2 din pehle/baad.

## 7. Monetization
- Studio → **Earn** tab mein current requirements dikhengi. Aam taur par: 1,000 subscribers +
  12 mahine mein 4,000 public watch hours, ya 90 din mein 10M Shorts views (bilkul taaza
  conditions Studio mein hi check karna).
- AdSense account usi Earn tab se link hota hai.
- **"Reused / mass-produced content"** se bachne ke liye: har film ki kahani alag ho, script/shot
  list har baar nayi likho, sirf template badal kar same video mat banao.

## 8. Pehle 30 din ka plan
| Week | Film | Shorts |
|---|---|---|
| 1 | Doomscrolling (poori film) + channel trailer | 3 clips |
| 2 | Junk Food / Dopamine | 3 clips |
| 3 | Procrastination ("Tomorrow") | 3 clips |
| 4 | Comparison (Instagram lives vs real life) | 3 clips |

Har hafte Studio → Analytics mein dekho: **CTR** (thumbnail kitna click ho raha) aur
**average view duration**. CTR 4% se kam → thumbnail/title badlo. Viewers pehle 20 sec mein
chale jaate hain → opening tez karo.
