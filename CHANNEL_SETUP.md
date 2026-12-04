# 🏏 Cricket Adda: IPL aur Indian Cricket page/channel setup guide

Is repo me 3 cheezein hain:

| Cheez | Kahan | Kya karti hai |
|---|---|---|
| Website | `docs/index.html` | IPL / Team India news, Hindi filter, search ke saath |
| News bot | `scripts/fetch_news.py` | Google News se IPL aur Indian cricket ki news laata hai |
| Automation | `.github/workflows/update-news.yml` | Har 30 min bot chalata hai, website update karta hai aur Telegram par post karta hai |

---

## 1. Naam aur branding

**Naam ke options** (pehle check karein ki Instagram/YouTube/Telegram par handle khaali hai):
- Cricket Adda
- Pitch Pe Charcha
- Cricket Ki Khabar
- Boundary Line Hindi
- Over By Over

**Bio (sab platforms par same rakhein):**
> 🏏 IPL aur Team India ki har taaza khabar, sabse pehle
> 📊 Match updates • Auction • Analysis • Memes
> 🔔 Join karein aur koi update miss na karein!

**Logo:** Canva me bana sakte hain (green aur orange colours, bat/ball icon).
⚠️ **IPL ya BCCI ka logo, team jersey ke logo, ya official match footage use na karein.** Isse copyright strike lag sakti hai aur page ban ho sakta hai.

---

## 2. Website live karna (free, GitHub Pages)

1. Yeh branch `main` me merge karein.
2. GitHub repo → **Settings → Pages** → Source: *Deploy from a branch* → Branch: `main`, folder: `/docs` → **Save**.
3. 1–2 minute baad website `https://<aapka-username>.github.io/usa-news-automation/` par live ho jayegi.
4. `docs/index.html` me `YOUR_CHANNEL` wale links ko apne asli channel links se badlein.
5. **Actions** tab → *Update cricket news* → **Run workflow** dabakar pehli baar news load karein.

> Tip: repo ka naam badalkar `cricket-adda` kar sakte hain, URL bhi achha lagega.

---

## 3. Telegram channel (auto-posting ke saath)

1. Telegram app → **New Channel** → naam: *Cricket Adda* → Public → link: `t.me/cricketadda_xyz`.
2. **@BotFather** ko message karein → `/newbot` → naam dein → milne wala **token** copy karein.
3. Bot ko apne channel me **Admin** banayein (sirf "Post messages" permission kaafi hai).
4. GitHub repo → **Settings → Secrets and variables → Actions → New repository secret**:
   - `TELEGRAM_BOT_TOKEN` = BotFather wala token
   - `TELEGRAM_CHANNEL_ID` = `@cricketadda_xyz` (aapke channel ka username)
5. Bas! Ab har 30 minute me nayi news (ek run me max 5) channel par khud post hogi.

⚠️ Token kisi ko na bhejein aur code me na likhein, sirf GitHub Secrets me rakhein.

---

## 4. YouTube channel

1. YouTube → profile icon → **Create a channel** → naam: *Cricket Adda*.
2. Channel art (2560×1440) aur logo (800×800) Canva se banayein.
3. Description me bio + website link + Telegram link daalein.

**Content ideas (bina copyright issue ke):**
- 🎙️ Face-cam ya voice-over analysis: "Aaj ke match ke 5 bade moments"
- 📊 Stats videos: "IPL ke top 10 run scorers", "Auction ke sabse mehenge khiladi"
- 🔮 Prediction videos: Playing XI, match prediction
- ⏱️ Shorts: 30–60 second ki quick news ("Breaking: ...")

**Title format:** `RCB vs CSK: Kohli ka record 🔥 | Match Analysis Hindi`
**Rules:** match highlights, TV clips aur commentary audio na daalein, kyunki copyright claim aa jayega. Apni awaaz, graphics aur stats use karein.

---

## 5. Instagram page

1. Naya account → **Settings → Account type → Professional → Creator → Category: Sports**.
2. Bio aur website link daalein.

**Daily plan:**
| Time | Post |
|---|---|
| Subah | News carousel (3–5 slides: "Aaj ki 5 badi khabrein") |
| Match se pehle | Playing XI / prediction poll (Story) |
| Match ke baad | Result graphic + Player of the Match |
| Raat | Meme ya fan-poll Reel |

**Hashtags:** `#IPL #IPL2027 #TeamIndia #Cricket #CricketNews #ViratKohli #RohitSharma #CricketAdda`

---

## 6. WhatsApp Channel

1. WhatsApp → **Updates** tab → **+** → **Create channel** → naam aur logo.
2. Channel link copy karke website, Instagram bio aur YouTube description me daalein.
3. Din me 3–5 updates bhejein, usse zyada nahi (log mute kar dete hain).

**Post format:**
```
🏏 *BREAKING*
<headline>

📌 <1–2 line detail>
🔗 Poori khabar: <link>
```

---

## 7. Facebook page (optional)

Facebook → **Pages → Create new Page** → Category: *Sports & Recreation* → wahi bio aur logo use karein. Instagram ko page se link karein taaki posts dono jagah ek saath jaayein.

---

## 8. Growth checklist

- [ ] Sabhi platforms par same naam, logo aur bio
- [ ] Har platform ke bio me baaki platforms ke links
- [ ] Match days par live updates (IPL season me sabse zyada growth hoti hai)
- [ ] Polls aur questions se followers ko engage karein
- [ ] Har hafte 1 collab (doosre chhote cricket pages ke saath shoutout)
- [ ] Koi copyrighted footage, logo ya fake news nahi

---

## Technical notes

- News sources: Google News RSS (English + Hindi). Feeds `scripts/fetch_news.py` ke `FEEDS` list me badal sakte hain.
- Local test: `python scripts/fetch_news.py --dry-run` (Telegram par kuch post nahi hoga).
- Pehle post ho chuki news ka record `data/posted.json` me rehta hai, isliye duplicate post nahi hoti.
