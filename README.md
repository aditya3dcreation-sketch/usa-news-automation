# usa-news-automation

## Claude Code skills

### `faceless-channel-hunter`

Finds, verifies, and ranks very new faceless YouTube channels: channels no more than 15 days old whose first public video is at least 72 hours old. It then turns them into evidence-backed opportunity reports.

- Skill: `.claude/skills/faceless-channel-hunter/SKILL.md` (invoke with `/faceless-channel-hunter`)
- Data tool: `.claude/skills/faceless-channel-hunter/scripts/fch.py` (YouTube Data API v3)

Setup:

```bash
cp .env.example .env          # then set YOUTUBE_API_KEY in .env
python3 .claude/skills/faceless-channel-hunter/scripts/fch.py run --quota-budget 3000
```

Tests (offline, no key needed):

```bash
python3 -m unittest discover -s .claude/skills/faceless-channel-hunter/tests
```
