# usa-news-automation

Pipeline for a finance explainer YouTube channel: news in, researched video out.
The format it follows is written up in
[`docs/channel-breakdown-hedge-fund-explained.md`](docs/channel-breakdown-hedge-fund-explained.md).

| Step | Status |
|---|---|
| 1. Topic scout | **done** (`scout/`) |
| 2. Research pack | next |
| 3. DCF engine | |
| 4. Script writer + fact checker | |
| 5. Voiceover, visuals, thumbnail, upload | |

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
