# DataGrab – Export any list or table to CSV & Google Sheets

Chrome extension (Manifest V3). Kisi bhi website par products, search results, directories, leads ya tables ko ek click mein CSV, Excel ya Google Sheets mein export karta hai.

## Features
| | Free | Pro |
|---|---|---|
| Lists & tables auto-detect (page par highlight) | ✅ | ✅ |
| Columns on/off, preview | ✅ | ✅ |
| Download CSV (Excel-ready, Hindi/₹ supported) | 50 rows, 5/day | Unlimited |
| Copy for Google Sheets / Excel | 50 rows, 5/day | Unlimited |
| JSON export | – | ✅ |
| "Load more rows" (infinite-scroll pages auto-scroll) | – | ✅ |

## Local par chalao (2 minute)
1. Chrome mein `chrome://extensions` kholo → **Developer mode** ON.
2. **Load unpacked** → `datagrab-extension` folder select karo.
3. Koi bhi page kholo (Amazon search, job list, Wikipedia table…) → DataGrab icon click.

## Payment setup (Pro) – Lemon Squeezy
Lemon Squeezy India se bhi kaam karta hai, tax/VAT khud handle karta hai, aur license keys deta hai.
1. https://lemonsqueezy.com par store banao.
2. Product banao: "DataGrab Pro" – subscription (jaise $7/month) – **"Generate license keys" ON** karo.
3. `lib/config.js` mein bharo:
   - `CHECKOUT_URL` = product ka checkout link
   - `PRODUCT_ID` = product ka numeric ID (dusre products ki keys reject karne ke liye)
   - `PRICE_LABEL` = jo price dikhana hai
4. Customer pay karega → email mein license key → extension ke footer mein "Have a license key?" mein paste → Pro on.
   Refund / cancel hone par key har 3 din mein re-check hoti hai aur Pro band ho jaata hai.

## Files
```
manifest.json          permissions: activeTab, scripting, storage (+ license API)
popup/                 UI (popup.html / .css / .js)
content/extractor.js   page se lists/tables dhundhna aur rows/columns banana
lib/export.js          CSV / TSV / JSON (formula-injection safe)
lib/plan.js            Free limits + Lemon Squeezy license
lib/config.js          ← price / checkout / limits yahan edit karo
icons/make_icons.py    icons dobara banane ke liye
test/                  local test pages (ZIP mein mat daalo)
store-assets/          Web Store ke screenshots (1280×800) + promo tile (ZIP mein mat daalo)
CHROMEWEBSTORE.md      store listing copy, permission justifications, checklist
PRIVACY.md             privacy policy (kahin public host karo)
```

## Store par publish
```
cd datagrab-extension
zip -r ../datagrab-1.0.0.zip . -x "test/*" "store-assets/*" "icons/make_icons.py" "*.md"
```
Phir https://chrome.google.com/webstore/devconsole ($5 one-time fee) par upload karo. `CHROMEWEBSTORE.md` se sab text copy-paste karo.

## Website (landing page)
`../datagrab-site/` mein ready hai: `index.html` (landing page), `privacy.html` (Web Store ke liye privacy URL).
1. `datagrab-site/site.js` mein 4 cheezein bharo: Chrome Web Store link, checkout link, support email, price.
2. Free hosting: https://app.netlify.com/drop par `datagrab-site` folder drag-drop karo (ya GitHub Pages / Cloudflare Pages).
3. Milne wala `.../privacy.html` link Web Store form ke "Privacy policy URL" mein daalo.
