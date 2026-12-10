---
name: visual-standards
description: Untold Ledger visual standards - the channel's cinematic look, source-type labels (archival, document, map, motion graphic, reconstruction), reconstruction disclosure rules, AI prompt structure and prohibitions, and thumbnail design rules. Use when storyboarding, writing AI image/video prompts or designing thumbnails.
---

# Visual Standards

## Channel look
- **Palette:** ink black `#0E0E10`, ledger paper `#EDE6D6`, archival sepia `#A8875A`,
  signal red `#B3261E` (accent, sparingly), cold steel blue `#3E5C76`.
- **Feel:** restrained, cinematic, documentary realism. Shallow depth of field, motivated
  practical lighting, subtle film grain, slow deliberate camera moves.
- **Typography (on-screen):** a serif for titles/quotes (e.g. a Garamond- or Caslon-style face),
  a clean grotesk for data and labels. Never more than two typefaces.
- **Signature motif:** ledger lines, typewritten document reveals, redaction bars, stamped dates.

## Source-type labels (storyboard)
| Label | Meaning | Disclosure |
|---|---|---|
| `ARCHIVAL` | Real historical photo/footage/audio; licence status recorded | Credit in description |
| `DOCUMENT` | Real document scan (court filing, report, letter) | Credit; cite claim ID |
| `MAP` | Map or location graphic | Credit base map |
| `MOTION GRAPHIC` / `DATA VIZ` | Built graphics from verified data | Claim ID on the data |
| `STOCK` | Licensed generic stock footage | Licence record |
| `RECONSTRUCTION` | AI-generated or dramatized imagery | Must be visually distinct; disclosed |

## Reconstruction rules
1. Reconstruction illustrates **verified** facts only; it never invents events.
2. Make it visibly distinct: consistent stylized grade (e.g. desaturated, heavier grain,
   soft vignette) and/or a small on-screen tag "Reconstruction" on first use per sequence.
3. Never pair reconstruction with narration that implies it is real footage
   ("this is the moment…"), unless it is archival.
4. Never generate: identifiable real people, real logos/trademarks, realistic fake documents,
   fake newspaper pages, fake signatures, or fake photos styled as evidence.
5. The YouTube description includes a reconstruction disclosure; YouTube Studio's
   altered/synthetic content setting is enabled where realistic AI visuals are used.

## AI prompt structure
`[Subject], [action], [setting with period details], [composition/shot type], [lens & camera],
[lighting], [mood], [palette], [style tokens], [aspect ratio]`
+ Negative prompt: anachronisms (modern cars, phones, LED lights, modern signage), text artifacts,
watermarks, logos, distorted hands/faces, celebrity likeness.
Prompts are tool-agnostic; add tool-specific parameters in a separate line.

## Thumbnail rules
- One focal subject, readable at 168×94 px. High contrast; a single accent color.
- Text overlay ≤ 4 words, never identical to the title.
- No real faces/likenesses, logos, gore, fake evidence, or imagery the video doesn't show.
- Three variants testing different hypotheses; start with the strongest; judge by CTR with
  average view duration as a guardrail.
