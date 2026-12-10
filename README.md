# USA Rankings: automated faceless YouTube channel

Ye pipeline official **US Census Bureau** data se "Top 10 States/Cities" jaise ranking videos banati hai aur YouTube par upload karti hai. Roz ek video, GitHub Actions par apne aap.

```
Census API ──> ranking ──> narration script ──> AI voice (edge-tts)
                                   │
          Pillow charts + ffmpeg ──┴──> MP4 + thumbnail + title/description ──> YouTube
```

Har video mein kya hota hai:
- Intro, phir #10 se #1 tak countdown. Har rank par animated bar chart aur national average se comparison.
- Outro mein poori list, saath mein "comment where your city ranks" wala call to action.
- Description mein poori list aur data source ka link. Har number Census data se aata hai, script khud koi fact nahi banati.

## Quick start (local)

```bash
pip install -r requirements.txt        # aur ffmpeg install hona chahiye
python main.py --list                  # saare topics
python main.py --topic highest_rent_cities          # 16:9 video
python main.py --topic oldest_states --short        # 9:16 YouTube Short (top 5)
```

Output `output/` folder mein aata hai: `.mp4`, `_thumb.jpg`, `_meta.json` (title, description, tags) aur `_script.txt`.

Bina internet ke design test karna ho to `--demo --silent-ok` lagao. Isme numbers nakli hote hain aur video par "DEMO DATA" likha aata hai, isliye ye upload nahi hoga.

## Housing Market videos ("Is Austin crashing?")

Data har mahine Zillow Research ki free CSVs se aata hai, aur mortgage rate FRED (Freddie Mac) se.

```bash
python main.py --city "Austin, TX"          # ~2 min deep-dive, 16:9
python main.py --city austin --short        # Short: hook + 1-year change + verdict
python main.py --next-city                  # list ka agla city jo is mahine nahi bana
python main.py --topic home_prices_falling_fastest   # Top 10 metros jahan daam sabse tez gir rahe hain
```

Har city video mein ye hissa hote hain:
1. **Hook:** 10 saal ka price chart, peak aur aaj ki value ke saath ("11.8% below the May 2023 peak").
2. **1 saal ka change:** city vs poora US.
3. **Supply:** bikne ke liye kitne ghar hain, pichle saal se tulna.
4. **Price cuts:** kitni listings ne daam ghataye.
5. **Days to pending:** ghar kitne din mein bik raha hai.
6. **Affordability:** aaj ke mortgage rate par monthly EMI vs 3 saal pehle (20% down, 30-yr fixed).
7. **Rent trend.**
8. **Verdict:** ye seedhe niyamon se nikalta hai, koi andaaza nahi:

| Verdict | Shart |
|---|---|
| SHARP DECLINE | peak se 15%+ neeche |
| CORRECTING | peak se 5%+ neeche aur abhi bhi gir raha hai |
| COOLING | 1 saal mein gira, ya 2+ cooling signals (listings +15%, price cuts +2 pts, 5+ din slow) |
| HOT | 1 saal mein 5%+ upar |
| STABLE | baaki sab |

Cities ki list `config/topics.yaml` mein `housing_cities` ke neeche hai. Har city har mahine naye data ke saath dobara ban sakti hai, isliye content kabhi khatam nahi hota.

**Attribution zaroori hai.** Description mein "Data provided by Zillow Research" apne aap likha jaata hai. Ise hatana mat. Zillow ke data use karne ke terms ek baar khud padh lo: https://www.zillow.com/research/data/

## Naye topics add karna

`config/topics.yaml` mein ek block jodo. Census variable codes yahan milenge:
https://api.census.gov/data/2024/acs/acs1/variables.html

```yaml
  - id: longest_commute_states
    geo: state            # state | city (city = 250k+ population)
    title: "States With the Longest Commutes"
    metric: "share of workers commuting 60+ minutes"
    kind: ratio
    numerator: [B08303_012E, B08303_013E]
    denominator: B08303_001E
    format: percent        # money | percent | years | number
    order: desc            # desc = highest is #1
```

## Roz automatic upload (GitHub Actions)

`.github/workflows/daily-video.yml` roz do baar chalta hai:
- **14:17 UTC:** agla unpublished ranking topic (housing rankings har mahine dobara aate hain).
- **16:47 UTC:** agle city ka housing deep-dive.

Har video **private** upload hota hai aur `state/published.json` update ho jaata hai.

Repo → Settings → Secrets and variables → Actions mein ye secrets daalo:

| Secret | Kahan se milega |
|---|---|
| `CENSUS_API_KEY` | Free key: https://api.census.gov/data/key_signup.html (optional, par recommended) |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | `scripts/get_youtube_token.py` apne computer par chalao (steps file ke andar likhe hain) |

YouTube secrets na hon to video sirf render hoga. Use workflow run ke **Artifacts** se download kar sakte ho.

Kisi topic ka video haath se banana ho: Actions → Daily ranking video → Run workflow (yahan topic id ya Short wala option chun sakte ho).

> Videos **private** upload hote hain. Har video ek baar dekh lo, phir YouTube Studio mein Public ya Scheduled kar do. Channel ki shuruaat mein ye review zaroor karo.

## Channel growth tips

- Hafte mein 1 long video aur 3-5 Shorts daalo. Ek hi topic se dono format ban jaate hain (`--short`).
- YouTube ki "inauthentic / mass-produced content" policy se bachne ke liye har topic ka data alag rakho. Same list dobara upload mat karo.
- `--music` flag se royalty-free background music jod sakte ho (YouTube Audio Library se le sakte ho).
- Custom thumbnail ke liye channel phone se verify karna padta hai.
