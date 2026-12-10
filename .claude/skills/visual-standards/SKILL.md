---
name: visual-standards
description: Untold Ledger visual identity for history documentaries - simple hand-drawn flat-color 2D illustrations, animated historical maps, captioned historical paintings, timelines and educational compositions; one consistent style per documentary; originality rules; image licensing; prompt structure and prohibitions; thumbnail rules. Use when storyboarding, writing illustration or map prompts, or designing thumbnails.
---

# Visual Standards: the illustrated history look

## Channel look
- **Illustration style:** simple hand-drawn 2D, clean outlines of consistent weight, **flat
  colors** with minimal shading (at most one flat shadow tone), simplified faces and figures,
  clear silhouettes, uncluttered backgrounds. Not photorealistic, not 3D, not anime, not comic-book.
- **Channel palette:** ink `#1F1B16`, parchment `#EFE6D2`, aged paper `#D9C9A3`, terracotta
  `#B5563A`, deep blue `#2F4A6B`, olive `#6B7A3A`, muted gold `#C49A3A`. Each documentary adds
  2–4 period accent colors in its style bible.
- **Texture:** subtle paper grain over everything, for one cohesive hand-made feel.
- **Typography:** one serif for titles, chapter cards and quotes; one clean sans for map labels,
  dates and captions. Never more than two typefaces.
- **Motion:** slow pushes, gentle pans across illustrations, parallax layers, maps that draw
  borders and routes progressively. No flashy transitions.
- **Consistency:** the same character designs, palette, line weight and map style from the first
  minute to the last. Recurring figures follow the documentary's character sheet.

## Originality
- Inspired by the quality of premium illustrated history documentaries, but **original**:
  do not copy any channel's art style, character designs, map design, title cards, intros,
  layouts or sound branding.
- Never name another channel, studio or living artist as a style reference in prompts or briefs.

## Visual types (storyboard labels)
| Label | Meaning | Requirement |
|---|---|---|
| `ILLUSTRATION` | Original 2D flat-color scene | Follows style bible; depicts the narration's framing (legend shown as legend) |
| `MAP` | Animated historical map | Region, year, borders, labels and movements from a named scholarly atlas; uncertain borders shown as approximate |
| `PAINTING` | Historical painting (public domain or licensed) | Captioned with artist and year; later works flagged as later interpretations |
| `ARTIFACT` | Photo of a real object, coin, inscription or manuscript | Licence status (e.g. museum open access, CC, PD-Art); captioned |
| `TIMELINE` | Timeline / "you are here" graphic | Dates from the claims ledger |
| `DIAGRAM` | Family trees, power structures, battle formations, trade flows | Data from the claims ledger |
| `TITLE CARD` | Chapter cards | Chapter title + years |

## Historical figures
- Deceased historical figures may be illustrated. Base their look on contemporary depictions
  (coins, statues, portraits) where they exist; otherwise use period-appropriate generic design.
  The likeness is always an artistic interpretation.
- Never illustrate living people.

## Accuracy in pictures
- Clothing, armor, weapons, architecture, ships and objects match the period and region in the dossier.
- Illustrations never add events, objects or people the narration doesn't support.
- No fake artifacts, manuscripts, inscriptions or "photographs" that could pass as genuine evidence.
- Violence: shown with restraint (silhouettes, aftermath, symbolic imagery); no gore.

## Licensing
- Paintings: public domain only if the artist died long enough ago **and** the reproduction
  source permits use (e.g. museum open-access programs, Wikimedia Commons PD-Art); record it.
- Map bases, fonts and music: licence recorded. Nothing is assumed cleared.

## Prompt structure (illustrations)
`[Subject + action], [setting with period details], [composition/shot], simple hand-drawn 2D
illustration, flat colors, clean consistent outlines, minimal shading, subtle paper texture,
[palette from style bible], [mood], 16:9`
+ Negative: photorealistic, 3D render, CGI, anime, comic style, gradients, lens flare,
anachronisms, modern objects, text artifacts, watermarks, logos, gore.

## Thumbnail rules
- Illustrated in the documentary's style: one focal subject (a ruler, a map at its peak, a
  decisive moment), readable at 168×94 px, high contrast, one accent color.
- Text overlay ≤ 4 words, never identical to the title.
- No photorealism, living people, logos, gore, or imagery the documentary doesn't show.
- Three variants testing different hypotheses; judge by CTR with average view duration as a guardrail.
