# Data and Verification Methodology

## Source hierarchy

1. YouTube Data API and direct YouTube channel/video pages.
2. Direct creator pages and public creator disclosures.
3. Reputable analytics services with transparent methodology.
4. Search-engine snippets and social posts as discovery leads only.

Always record the URL, retrieval timestamp, and which field the source supports.

## Key YouTube Data API fields

- `channels.list`: `snippet.publishedAt` is the channel creation timestamp; `statistics.subscriberCount`, `viewCount`, and `videoCount` are public channel statistics when available.
- `videos.list`: `snippet.publishedAt`, `snippet.channelId`, title, description, thumbnails, and `statistics.viewCount` where available.
- Channel uploads playlist: retrieve its playlist items and paginate to inspect public upload history. Do not rely only on search results to infer the oldest upload.
- `search.list`: useful for discovering recent videos and candidate channel IDs, but results can be incomplete or delayed and are not a full channel inventory.

Official references:
- https://developers.google.com/youtube/data/docs/v3
- https://developers.google.com/youtube/v3/docs/channels
- https://developers.google.com/youtube/v3/docs/videos
- https://developers.google.com/youtube/v3/docs/playlistItems
- https://developers.google.com/youtube/v3/docs/search/list

## Date logic

At the beginning of each run, capture one `research_as_of` timestamp in UTC.

- `channel_age = research_as_of - channel_creation_timestamp`
- Eligible channel: `channel_age <= 15 days`
- `first_video_age = research_as_of - earliest_public_video_published_timestamp`
- Eligible first upload: `first_video_age >= 72 hours`

Use exact timestamps, not rounded dates, for gating. Report both the timestamp and a human-readable date. If only a date (not time) is visible, state the precision limitation and do not pretend it is exact.

A channel created recently may have an older-looking public video due to migration, re-upload, or metadata anomalies. Flag anomalies and inspect before accepting.

## Metrics

- `views_per_day = current_public_views / elapsed_days_since_video_publish`
- Avoid dividing by zero; for videos younger than 24 hours, show views and age in hours instead.
- `views_to_subscribers = video_views / current_public_subscriber_count`, only if subscriber count is public and non-zero.
- Channel median views should be calculated over the set of videos actually inspected. Name the sample size.
- Top-video concentration = top video views divided by total views across the inspected set, only when the same scope is used for numerator and denominator.

Metrics change over time. Every view/subscriber figure needs a collection timestamp.

## Subscriber growth

YouTube's public channel statistics generally expose a current subscriber count, which may be rounded or hidden. Historical subscriber growth is not normally available from a single current API response.

Use one of:
- dated snapshots collected by the research system over time;
- reputable third-party historical charts, with source and methodology disclosed;
- creator-provided analytics, if the user supplies them.

Without dated observations, use “subscriber momentum not directly measurable.” You may mention current subscribers as context. Never claim “gained X subscribers” based only on a current total.

## Faceless verification

Inspect actual video content where possible, not just the channel avatar or banner. Sample:
- the top-performing upload;
- the latest upload;
- at least one additional upload, preferably from a different date.

Record what was observed. A voiceover, narrator, avatar, animation, gameplay, screen recording, stock footage, text-only visual, or audiogram can qualify if a visible human host is not the main presentation. If the sample is insufficient, label probable/unclear and keep it out of the verified Top 50.

## RPM and monetization

Actual RPM is creator-specific and usually private. Estimate potential using:
- niche and advertiser demand;
- likely viewer geography (not creator location);
- language;
- video format and duration;
- audience intent;
- affiliate, sponsor, product, and lead-gen fit.

State assumptions and uncertainty. Do not publish an exact RPM as fact unless the source is actual verified creator analytics.

## Coverage limitations

Document:
- whether YouTube Data API was available;
- API quota constraints;
- search queries and language/region coverage;
- pagination depth;
- number of candidate channels and videos inspected;
- inaccessible, deleted, private, age-restricted, or region-restricted videos;
- fields that were hidden or unavailable.

Never claim exhaustive YouTube coverage.
