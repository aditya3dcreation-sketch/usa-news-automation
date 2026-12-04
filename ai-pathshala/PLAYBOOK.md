# AI Pathshala: Instagram Growth + Selling Playbook

**Series idea:** "AI Pathshala": roz ek chhota AI skill, 60 second me, Hinglish me.
AI wala niche abhi India me bahut tezi se badh raha hai. Har kisi ko aata hai ki AI zaroori hai, par use kaise karein, ye kam log jaante hain. Isi wajah se is niche me **seekhna + follow + lead + sale** wala funnel aasaani se banta hai.

## Funnel (kaise paisa aayega)

```
Reel (free value) → Follow + comment "KEYWORD" → Auto-DM me FREE PDF
      → PDF ke last page par paid product ka link → Sale
      → Har reel ke baad follower base badhta hai → next launch bada
```

| Stage | Kya dena hai | Price |
|---|---|---|
| Free lead magnet (har reel ke saath) | PDF / template / prompt list | ₹0 |
| Tripwire | "500+ Prompt Mega Pack" + Notion library | ₹99–₹199 |
| Core product | "AI se Kaam 10x Fast" video course (10 lessons) | ₹499–₹999 |
| Premium (baad me) | 1:1 / group cohort / done-for-you | ₹2,999+ |

> Selling ke liye Topmate, Gumroad, Cosmofeed ya Instamojo use kar sakte ho. In platforms par payment aur file delivery dono apne aap ho jaate hain.

## Day 01 posting kit

**File:** `day01/reel.mp4` (1080×1920, ~63 sec, Hindi voiceover, music aur SFX ke saath)
**Free file (jo DM me jayegi):** `day01/50-ChatGPT-Prompts-FREE.pdf`. Ise Google Drive par upload karo, sharing "Anyone with the link" par rakho, aur link copy kar lo. PDF ke last page par `[YOUR LINK HERE]` hai, wahan apna paid product link daal ke PDF dobara generate karo.

**Caption:**
```
ChatGPT ko "write a post" bolte ho? Toh tum uski sirf 10% power use kar rahe ho 😳

Aaj seekho RTCF formula 👇
R – Role: usse batao woh kaun hai
T – Task: saaf batao karna kya hai
C – Context: apni situation batao
F – Format: jawab kis shape me chahiye

🎁 Maine 50 ready-to-use prompts ki FREE PDF banayi hai.
👉 FOLLOW karo + comment me likho "PROMPT"
Link seedha tumhare DM me aa jayega 📩

AI Pathshala – Day 1/30. Kal Day 2 me milte hain!
```

**Hashtags (3–5 hi rakho, 2025+ algorithm):** `#chatgpt #aitools #chatgptprompts #aiinhindi #learnai`

**Cover text:** "ChatGPT 10x Better 🔥 RTCF Formula" (reel ke 4.5 sec wala frame cover ke liye achha rahega)

## Comment → DM automation (ManyChat, free plan)

1. manychat.com par Instagram **Professional (Creator/Business)** account connect karo.
2. Automation → **"Comments"** template choose karo → specific post = Day 01 reel.
3. Keyword: `PROMPT` (aur `prompt`, `Prompt` bhi add karo).
4. Public reply (auto): "Check your DM 📩🔥" (2–3 variations daal do, taaki spam na lage).
5. DM message:
   ```
   Hey! 👋 Ye raha tumhara FREE "50 ChatGPT Prompts" PDF 👇
   [Google Drive link]
   Kal AI Pathshala Day 2 aa raha hai, follow ON rakhna 🔔
   ```
6. **Follow-gate (optional):** ManyChat me "Is follower?" condition laga do. Follow nahi kiya hai toh pehle "Follow karke 'DONE' likho" bhejo.
7. 24 ghante baad follow-up DM: "PDF kaisi lagi? Agar 500+ prompts chahiye → [paid link]".

> Note: Instagram ke rules ke hisaab se automation sirf official Meta partners (ManyChat, Zorcal, LinkDM wagerah) se hi karo. Third-party "auto-follow" tools se bacho, warna account ban ho sakta hai.

## 30-day content plan (har reel = 1 skill + 1 free file + 1 keyword)

| Day | Topic | Free file | Keyword |
|---|---|---|---|
| 1 | RTCF prompt formula | 50 prompts PDF | PROMPT |
| 2 | ChatGPT se 1 min me resume | Resume prompt + template | RESUME |
| 3 | AI se 30 din ka content calendar | Calendar sheet | CALENDAR |
| 4 | Free AI tool se photo → professional headshot | Tool list | PHOTO |
| 5 | Excel formula AI se likhwao | Formula cheat sheet | EXCEL |
| 6 | YouTube video ka 10 sec me summary | Prompt pack | SUMMARY |
| 7 | Recap + "Top 5 AI tools" | Tool list PDF | TOOLS |
| 8–14 | AI for students (notes, quiz, English) | Study prompts | STUDY |
| 15–21 | AI for business (captions, ads, WhatsApp) | Business pack | BUSINESS |
| 22–28 | AI images/video (thumbnails, reels) | Image prompts | IMAGE |
| 29–30 | Course launch teaser | Waitlist form | COURSE |

**Day 30 par:** paid course/mega-pack launch karo. Tab tak tumhare paas 30 din ki DM list ready hogi, jinhe directly offer bhej sakte ho.

## Growth tips

- **Pehle 2 second:** hook text + pattern break (har reel me "Ruko!" / "Galti mat karna" type opening).
- **Roz same time par post karo.** India ke liye shaam 7–9 baje achha slot hai.
- Har reel ke end me **"Day X/30"** likho. Series format se log follow karte hain taaki agla part miss na ho.
- Comment ka reply 1 ghante ke andar karo (ManyChat ye kaam auto kar dega). Isse reach boost hoti hai.
- Top-performing reel ko **Story + Highlight "FREE FILES"** me pin karo.
- Week me 1 baar **face-cam** reel daalo (trust badhta hai), baaki motion graphics wali.

## Naya episode kaise banayein (same pipeline)

```bash
# 1) day02/script.json likho (day01 wala copy karke text badlo)
# 2) Voiceover + music + timeline
python3 tools/make_audio.py day02 <piper-hindi-voice-dir> 1.2
# 3) Video render
node tools/render.js day02
```
Voice model: Piper `hi_IN-pratham-medium` (male). `rohan` / `priyamvada` (female) bhi try kar sakte ho.
**Apni awaaz me voiceover (recommended, isse trust zyada banta hai):** `day01/build/voiceover_only.wav` sun lo aur usi pace me script khud record karo. Fir CapCut me `reel.mp4` ki audio mute karke apni recording daal do. Animations har segment ke timing par chalte hain, isliye jahan zaroorat ho wahan clip thoda trim ya stretch kar lena.
