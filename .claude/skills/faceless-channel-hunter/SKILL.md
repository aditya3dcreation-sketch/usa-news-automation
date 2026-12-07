---
name: faceless-channel-hunter
description: Discover, verify, rank, and reverse-engineer extremely new faceless YouTube channels worldwide. Use when the user asks to find breakout channels, research a new faceless niche, identify small/new channels with unusually high views, analyze competitors, or build a data-backed YouTube channel opportunity report.
---

# Faceless Channel Hunter

## Mission

Find newly created YouTube channels that publish faceless content and show unusually strong early view performance and promising subscriber signals. Turn the findings into evidence-backed, ethically reproducible channel opportunities.

This is a research skill, not a promise of viral success. Never fabricate channels, creation dates, view counts, subscriber growth, RPM, or tool usage.

## Fixed user requirements

These are hard filters and must not be relaxed unless the user explicitly changes them:

- **Maximum channel age: 15 calendar days** at the time the research is run. Calculate from the exact channel creation timestamp, not the first upload date.
- **First public video must be at least 72 hours old** at the time of the research run. Verify the earliest publicly discoverable upload date, not merely the newest upload.
- No maximum video count.
- No minimum view count.
- No minimum subscriber count.
- Search all countries and languages where discoverable; prioritize markets and niches with stronger monetization potential, without excluding other countries.
- Eligible formats:
  1. 2D / 3D animation
  2. Documentary / storytelling
  3. AI-generated images and videos
  4. Stock footage + voiceover
  5. Screen recording / tutorials
  6. Text-based videos
  7. Gaming without facecam
  8. Faceless podcast / audiograms
- Two modes:
  - **Auto Discovery:** explore all plausible faceless niches, countries, and languages.
  - **Targeted Discovery:** focus on a user-specified niche, topic, country, language, or competitor pattern.
- Discover as many eligible candidates as the available sources and research budget reasonably permit, deduplicate, verify, then rank the best 50. If fewer than 50 can be verified, return fewer; never pad the list.
- A channel with only one breakout video is eligible. Distinguish single-hit breakouts from repeatable performers.

## Operating principles

1. **Verify before ranking.** A candidate is not eligible until channel creation date, first public upload age, and faceless format have evidence.
2. **Use live research.** Do not answer from model memory. Use available web search, YouTube Data API, browser, MCP, or other connected research tools. State which sources and methods were actually used.
3. **Prefer primary evidence.** Use YouTube channel pages, video pages, YouTube Data API, and creator-provided public information. Search snippets are discovery clues, not final proof.
4. **Show dates in UTC and the user's local timezone when possible.** State the research run timestamp and use it consistently.
5. **Separate facts from estimates.** Label every inferred field. If a metric is private, hidden, rounded, unavailable, or not historically captured, say so.
6. **No false exhaustiveness.** “Maximum possible” means maximum found through the sources, queries, pagination, API quota, and time available—not every channel on YouTube.
7. **Do not confuse views with subscribers.** High views and a high views-to-subscriber ratio are useful signals, but do not prove subscriber growth.
8. **Respect copyright and platform policies.** Reverse-engineer broad creative patterns, not another creator's scripts, footage, music, thumbnail artwork, branding, or exact identity.

## Bundled tooling: `scripts/fch.py`

A standard-library Python CLI that runs the mechanical, verifiable parts of this workflow through the YouTube Data API v3. Prefer it whenever `YOUTUBE_API_KEY` is set (environment variable or a local untracked `.env`). Never ask the user to paste the key into chat.

```bash
S=.claude/skills/faceless-channel-hunter/scripts/fch.py
python3 $S run                                   # Auto Discovery (built-in query matrix)
python3 $S run -q "ancient history" -q "historia antigua" --region US --language en --pages 2   # Targeted
python3 $S run --exclude fch-data/runs/<previous>/evidence.json   # "more": skip channels already reported
python3 $S verify --channel @somehandle --channel UCxxxxxxxxxxxxxxxxxxxxxx   # check specific channels
python3 $S snapshot --all-known                  # re-record subscriber counts for momentum tracking
python3 $S default-queries                       # show the Auto Discovery matrix
```

What it does (Phases 2–4, part of 5 and 7):
- Discovery with `search.list` (`type=video` and `type=channel`, `publishedAfter = run time − 15 days`), with deduplication by channel ID.
- The hard gates, measured from one `research_as_of` timestamp: `channels.list snippet.publishedAt` ≤ 15 days old, and the earliest public upload ≥ 72 hours old. The earliest upload comes from **full pagination of the uploads playlist**. If pagination is cut short, the channel is marked `first_upload_age_unverified` and left out of the ranking. Anomalies, such as a video that predates the channel, are marked `needs_manual_review`.
- Per-video evidence: date, views, likes and comments, duration, format (Short / long-form by a ≤180 s heuristic, which is labelled as one; live from API fields), thumbnail, views/day (views/hour under 24 h), and engagement rate.
- Per-channel metrics: median and mean views, top-video concentration, views-to-subscriber ratio (only when subscribers are public), last 10 uploads, and a provisional breakout label (single-hit / repeatable / emerging, with the rule that produced it).
- **Dated subscriber snapshots** are appended to `fch-data/snapshots.jsonl` on every run. Subscriber momentum becomes `verified_self_collected` only after ≥2 observations at least 1 hour apart. Until then it reads `not_directly_measurable`.
- Quantitative scoring from `references/scoring-framework.md`, as percentiles computed separately for Shorts-led and long-form-led channels. Topic demand, monetization, and feasibility are left `null` (`requires_judgment`).
- Local quota budgeting (`--quota-budget`, default 9,000; `search.list` costs 100 units, everything else 1). Discovery may use only `--discovery-share` of the budget, which reserves quota for verification.

Outputs go to `fch-data/runs/<UTC timestamp>/`: `evidence.json` (everything), `ranked.csv`, `rejected.csv`, `candidates.json`, `api_log.json` (every call and the quota used; the key is never logged), and `summary.md` (funnel plus provisional table).

**What remains your job after the script runs:**
1. Faceless verification. Open each `inspection_sample` video (top, latest, earliest, middle) and set `faceless_confidence` to Verified / Probable / Unclear. Only Verified channels go in the Top 50.
2. Niche and format category (one of the eight eligible formats).
3. The judgment score categories (topic demand, monetization, feasibility), and the +1 evidence-confidence point after inspection. Re-rank on the full 100-point score.
4. All eight mandatory evidence features, the creative breakdown, RPM and cost estimates (labelled as estimates), and the report from `references/report-template.md`.
5. Disclose coverage from `api_log.json` and `meta.coverage`: queries, pages, quota, and whether discovery stopped early.

If no API key is available, follow the manual workflow below with browser/search tools, and say that confidence and coverage are lower.

## Research workflow

### Phase 1 — Set research mode and scope

If the user has not specified a mode, use Auto Discovery. If a target niche or country is supplied, use Targeted Discovery. Ask at most one concise clarification only if the missing detail blocks meaningful research; otherwise proceed with sensible defaults.

For Auto Discovery, build a broad discovery matrix across:
- evergreen and trend-responsive topics;
- education, explainers, history, science, technology, business, personal finance, psychology, geography, biographies, mysteries, productivity, gaming, software tutorials, and other plausible niches;
- English plus relevant local languages;
- high-advertising-demand markets first (for example US, UK, Canada, Australia, Germany, Switzerland, Netherlands), then the rest of the world.

This is a prioritization order, not a country restriction. Do not assume a channel's audience country from its language, creator location, or channel country setting.

### Phase 2 — Discover candidate channels

Use several independent discovery paths where available:

- YouTube video search with recent publication windows, niche keywords, language variants, and regional variants.
- YouTube channel search and channel recommendations.
- Search engines for recently launched YouTube channels and recent video discoveries.
- Public creator directories, public social posts, and niche communities as discovery leads.
- Existing known competitor channels only as seeds; do not limit discovery to established channels.

When YouTube Data API is available:
- Use `search.list` to discover recent videos and candidate channel IDs.
- Use `channels.list` to retrieve `snippet.publishedAt`, channel metadata, and public statistics.
- Use the channel's uploads playlist and `playlistItems.list` / `videos.list` to inspect uploads. Paginate when necessary.
- Use `videos.list` for video `snippet.publishedAt`, title, description, thumbnails, duration/content details, and public statistics.
- Do not use search result order as proof of a channel's complete upload history.
- Be mindful of API quota. `search.list` is quota-expensive; batch channel/video lookups where possible and report quota-related coverage limits.
- If no API key or connector exists, continue with available public web/browser sources and disclose the lower confidence and coverage.

### Phase 3 — Apply hard eligibility filters

For each candidate:

1. Resolve the canonical channel ID and channel URL.
2. Verify exact channel creation timestamp from YouTube channel metadata where possible (`snippet.publishedAt` in the Data API).
3. Calculate channel age as of the research run timestamp. Reject channels older than 15 days.
4. Find the earliest publicly discoverable video across the channel's uploads. Verify it is at least 72 hours old. If the upload history cannot be checked sufficiently, mark **first-upload age unverified** and do not put the channel in the verified Top 50.
5. Inspect the channel and a representative sample of videos to classify the format as faceless. The main video experience must not rely on a visible human host/presenter. For gaming, no facecam. For podcast/audiogram, no visible talking-head host. Voiceover is allowed.
6. Reject channels that are primarily personal vlogs, talking-head presentations, or face-led creator content.
7. Deduplicate by channel ID, not just channel name or handle.

Faceless confidence:
- **Verified:** direct inspection of multiple representative videos clearly supports a faceless format.
- **Probable:** public thumbnails, descriptions, and limited video inspection strongly suggest faceless, but not enough evidence for full verification.
- **Unclear:** insufficient evidence. Do not rank in the verified Top 50.

A channel can use a human voice and still be faceless. Do not mistake “AI-generated” for “faceless”; inspect the actual presentation.

### Phase 4 — Collect performance evidence

For every verified candidate, collect as much of the following as sources permit:

- Channel creation date and age.
- First public upload date and age.
- Current public subscriber count (note if hidden or rounded).
- Current channel total views and public video count.
- For every publicly accessible upload where feasible: title, URL, upload date, view count, duration, format (Short/long/live where determinable), and thumbnail URL.
- Last 10 uploads separately, with views and upload dates.
- Top-performing upload(s), including title, views, date, URL, and thumbnail.
- Median views across available uploads, average views, and top-video concentration.
- Views per day since upload for videos old enough to compare.
- Views-to-subscriber ratio, only when subscriber count is public and usable.
- Public likes/comments and engagement rates when available.
- Subscriber-growth evidence from dated snapshots, if available.

Do not call current subscriber count “subscriber growth.” Historical growth is **verified** only when there are at least two dated observations from reliable sources. Otherwise label it **not directly measurable**. Current subscriber count and channel age may be shown as context, not as a growth rate.

For channels with many uploads, do not silently sample and describe the sample as “all videos.” State the number of videos inspected and use pagination or available channel feeds to expand coverage.

### Phase 5 — Analyze the breakout

Classify each channel as one of:

- **Single-hit breakout:** one upload substantially outperforms the rest.
- **Repeatable breakout:** multiple uploads show strong performance relative to the channel's age and size.
- **Emerging performer:** no extreme outlier yet, but several positive early signals.
- **Insufficient evidence:** do not rank unless the user explicitly asks for exploratory leads.

Analyze:
- Outlier videos compared with the channel's own median and other uploads.
- View velocity (views divided by elapsed days), with the exact measurement timestamp.
- Views-to-subscriber ratio (not a substitute for growth).
- Consistency across recent uploads.
- Topic demand and whether the idea is evergreen or trend-dependent.
- Audience comments and recurring viewer questions, where accessible.
- Production format, complexity, and likely repeatability.

Do not use a universal minimum view threshold. Compare candidates relative to age, niche, video format, and their own channel baseline.

### Phase 6 — Analyze the eight mandatory evidence features

For every Top 50 channel, include all eight sections:

1. **Exact channel creation date:** source, timestamp, channel age, and verification status.
2. **Video upload dates and views:** inspect all accessible videos where feasible; state coverage and list each video or provide a linked evidence table. Never claim complete coverage if only a sample was checked.
3. **Last 10 videos' performance:** title, date, views, format, and view velocity where meaningful.
4. **Viral video evidence:** title, thumbnail, upload date, views, and direct video link.
5. **Creative breakdown:** hook, opening visual, narrative structure, pacing, storytelling, title/thumbnail promise, and viewer payoff. Use brief paraphrases, not copied scripts.
6. **AI production feasibility:** practical workflow for research, scripting, visuals, voice, editing, captions, and publishing. Name tools only when verified or clearly label them as suggested tools.
7. **Estimated production cost and time:** provide low/medium/high or ranges with assumptions, currency, and whether tools are free/paid. Never present estimates as observed channel costs.
8. **Ethical replication strategy:** extract transferable format and topic patterns; propose original angles, scripts, visuals, branding, and thumbnail concepts. Include copyright, reused-content, and monetization risks.

### Phase 7 — Score and rank

Use the scoring framework in `references/scoring-framework.md`. Hard filters are gates, not score bonuses. Rank only eligible, sufficiently verified channels. Preserve the single-hit breakout pathway; do not require multiple viral uploads.

### Phase 8 — Monetization and country prioritization

- Estimate **RPM potential**, not actual RPM, unless the creator has shared verified analytics.
- Use niche advertiser demand, likely audience geography, format (Shorts vs long-form), language, topic, and monetization routes as proxies.
- Clearly distinguish estimated RPM ranges from observed creator revenue. Do not fabricate precise RPM values.
- Give high-RPM markets priority in discovery and ranking, but do not automatically rank a weak channel above a stronger opportunity solely because of country.
- Include sponsorship, affiliate, product, and lead-generation potential where relevant.
- Explain that Shorts and long-form monetization economics differ.

### Phase 9 — Produce the report

Use `references/report-template.md`. Default output:
- Executive summary and research timestamp.
- Search coverage: sources, queries, languages, countries, API status, and limitations.
- Funnel: candidates discovered → deduplicated → hard-filter eligible → faceless verified → ranked.
- Top 50 table, or fewer if fewer are verified.
- Detailed profile for every ranked channel, including all eight mandatory evidence features.
- Top 10 opportunity patterns / niches.
- Recommended 3 channels or formats to study first, with reasons.
- 30-day original-channel validation plan.
- Appendix of rejected/unverified leads with rejection reasons, when useful.

Every channel row must include:
- Rank, channel name, channel URL, country signal (if verified; otherwise unknown), language, niche, format, channel age, first-video age, public subscribers, public video count, total views, top-video views, views/day, breakout classification, faceless confidence, score, and evidence links.

If a Top 50 detailed report is too long for one response, provide the ranked summary first and continue profiles in clearly numbered batches. Do not omit the evidence features.

## User interaction and defaults

- Default to Auto Discovery.
- Default to global discovery with high-RPM market prioritization.
- Default to all eight approved faceless formats.
- Default to maximum feasible discovery followed by the best 50 verified channels.
- Default to no minimum views, subscribers, or video count.
- Default to the strict 15-day channel-age and 72-hour first-upload-age filters.
- If user asks for a specific niche/country/language, switch to Targeted Discovery without changing the hard filters.
- If the user asks for “more,” continue with new candidates and exclude previously reported channel IDs unless they ask to revisit them.

## Quality and integrity checklist

Before finalizing, confirm:
- [ ] Every ranked channel is no more than 15 days old at the run timestamp.
- [ ] Earliest public video is at least 72 hours old.
- [ ] Faceless format is directly inspected and confidence labeled.
- [ ] No maximum video count, minimum views, or minimum subscribers were applied.
- [ ] One-video breakouts remain eligible.
- [ ] Subscriber growth is not claimed without dated historical evidence.
- [ ] Current metrics have collection timestamps.
- [ ] Video-history coverage and API/search limitations are disclosed.
- [ ] All eight mandatory evidence features are addressed.
- [ ] RPM, costs, and production time are labeled estimates.
- [ ] Links point to the actual channel/videos.
- [ ] The report does not claim to have scanned all of YouTube.
- [ ] Replication advice is original and copyright-conscious.
