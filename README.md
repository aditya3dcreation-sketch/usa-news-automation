# usa-news-automation

This tool drafts YouTube scripts for a US retirement-money news channel ("Retirement Briefing"). The channel strategy, name ideas and the first 30 video topics are in [docs/CHANNEL_PLAN.md](docs/CHANNEL_PLAN.md).

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...   # from console.anthropic.com
```

## Usage

```bash
# Scan official feeds (feeds.txt) and draft a script for up to 3 new relevant announcements
python pipeline.py news --limit 3

# Draft an evergreen explainer on any topic
python pipeline.py topic "Claiming Social Security at 62 vs 67 vs 70"
```

Drafts are saved in `output/`. Each draft includes title options, thumbnail text, the timed script, Shorts ideas, a description with sources, and a **fact-check list**.

## Before you publish

- Check every `[VERIFY: ...]` placeholder and every item on the fact-check list against SSA.gov, Medicare.gov, CMS.gov or IRS.gov.
- Rewrite parts in your own voice and add your own examples. YouTube demonetizes mass-produced, template-style content.
- Each script costs roughly US$0.10–0.30 in API usage at high effort.
