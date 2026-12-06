# usa-news-automation

Pipeline for a finance explainer YouTube channel: news in, researched video out.
The format it follows is written up in
[`docs/channel-breakdown-hedge-fund-explained.md`](docs/channel-breakdown-hedge-fund-explained.md).

| Step | Status |
|---|---|
| 1. Topic scout | **done** (`scout/`) |
| 2. Research pack | **done** (`research/`) |
| 2b. Read filings (late-filing reason, press release) | next |
| 3. DCF engine | **done** (`python -m research.dcf NVDA`, scenarios in `research/assumptions/`) |
| 4. Script + number fact check | **done** (`films/<name>/script.json`, checked by `film.build`) |
| 5. Voiceover, visuals, thumbnail | **done** (`python -m film.build films/nvda-2026-12`) |
| 6. Upload | next |

## Film builder

```bash
pip install pillow numpy num2words kokoro-onnx soundfile
# voice model (Apache-2.0) from Hugging Face into /home/user/models:
#   https://huggingface.co/fastrtc/kokoro-onnx  ->  kokoro-v1.0.onnx, voices-v1.0.bin
python -m film.build films/nvda-2026-12 --check     # fact check only
python -m film.build films/nvda-2026-12             # full 1080p video
```

A film is a folder with `script.json` (each scene: narration + visual) and its data files. The builder
checks every number in the narration against the fact sheet and DCF, voices each scene with Kokoro (runs
locally), renders charts, SEC form cards, headline cards and tables with Pillow, and writes
`out/video.mp4`, `subtitles.srt`, `thumbnail.png`, `description.txt` (with chapters) and `factcheck.txt`.
Scene types are in `film/engine.py`.

## Research pack

Turns a chosen topic into a fact sheet where every number has a source.

```bash
python -m research NVDA --title "Nvidia Is Down 43% From Its High. Cheap or a Value Trap?"
python -m research NVDA --docs   # also save filing text; needs SCOUT_USER_AGENT with your contact
```

From SEC XBRL it rebuilds 8 quarters of revenue, profit, cash flow, buybacks, receivables, inventory, debt and
investments, adds price history and valuation (market value, P/E, P/S, FCF yield), lists the last 120 days of
filings, and writes **tensions and red flags** automatically (customers paying slower, profit not turning into
cash, gains on investments inside net income, debt jumps, late filings, executive changes).
Output: `data/research/<TICKER>/<title>.md` and `.json`.

## Topic scout

Finds the day's best video topics and ranks them with the channel's topic filter.

```bash
export SCOUT_USER_AGENT="MyChannel research you@example.com"   # SEC asks for a contact
python -m scout                     # last 2 days
python -m scout --days 7 --top 10
python -m scout --google-news       # add Google News (see note below)
```

It writes `output/topics-YYYY-MM-DD.md` (for you) and `.json` (for the next step).
Each topic has a score with reasons, title ideas, thumbnail text, and every piece of evidence with a link.

**What it reads** (Python standard library only, no API keys):

| Source | What it gives | Where |
|---|---|---|
| MarketWatch RSS | headlines | `scout/sources/news.py` |
| SEC EDGAR full-text search | late filings (NT 10-Q/10-K) for any company, important 8-Ks for the watchlist, 13Fs from famous funds | `scout/sources/sec.py` |
| Yahoo Finance chart | % below 52-week high, 1-day and 1-week moves for the watchlist and market indexes | `scout/sources/prices.py` |
| Google News RSS (opt-in) | wider headline coverage | `--google-news` |

**How it scores** (`scout/scoring.py`): household-name stock, number of headlines,
smart-money angle (the format that went viral), famous investor, tension,
fear, a big number, a history parallel, SEC red flags, big drawdowns or moves, and a bonus when
news, filings and prices all point at the same stock.

Edit `scout/config.py` to change the watchlist (add the SEC CIK too), the funds, or the keyword lists.

**Terms of use.** Google News' feed terms allow only personal, non-commercial use, so it is off by default.
Yahoo's chart endpoint is unofficial. Use the scout as a research aid and take facts for scripts
from the primary source (the SEC filing, the company release), not from headlines.

**Runs daily** on weekdays via `.github/workflows/topic-scout.yml` (once it is on the default branch);
the report shows in the run summary and as a downloadable artifact.

```bash
python -m pytest -q tests   # offline tests on real sample data
```
