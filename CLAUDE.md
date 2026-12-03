# Tiny Wars — rules for every new film

Channel: Tiny Wars (@tinywarsanimated). Animated motivational short films, no voiceover,
English subtitles. Engine docs: README.md. Talk to the owner in Hinglish.

## Lessons from film 1 (Doomscrolling, Dec 2026)
CTR 1.5–2.3%, average view duration 0:40 of 4:00 (~17%). Causes: slow opening,
4-second black title card at 0:24, scene jump at 0:28, pale low-contrast thumbnail.

## HOOK RULES (mandatory)
1. **0:00–0:03: the strongest visual first.** Open on the most dramatic/visual moment of the
   film (villain reveal, shock, conflict) — never on a calm establishing shot. No fade-in from
   black at t=0 (`noFadeIn: true` on the first scene).
2. **First subtitle by 0:01**, short and provocative ("You think you're relaxing. You're not.").
3. **0:03–0:15: open a question** the viewer needs answered (what happens to him / will he win).
   Flashback ("6 hours earlier…") is fine after the hook.
4. **No title card longer than 1 s**, and none before 0:20. Prefer the title burned over moving
   action, never on a black screen.
5. **Something changes every 2–3 s** (cut, camera move, new caption, sound hit). No shot holds
   longer than ~6 s without movement or a new line.
6. **Re-hook every ~30 s**: a new threat, twist, or stakes line so the story never "feels finished".
7. **Length 2:30–3:15.** Cut anything that does not move the story.
8. **No hard scene jump without a bridge** (caption like "Next morning." or a sound/visual link).
9. Sound: a hit (impact/riser/ring) in the first 2 s; music never fully silent longer than ~3 s
   unless a heartbeat/drone carries it.

## Thumbnail rules
- Day One-style layout but our own character: 1–2 word huge white word + full stop
  (`thumbWord` in channel/brand.js), big emotional `bigFace` close-up.
- Warm skin (`skin`/`shade` options), saturated coloured background, strong contrast.
- **Always check at 336×189** (phone "suggested" size) before shipping.
- Title and thumbnail text must not repeat each other.
- Generic app icons only (`appIcon`), never real logos.

## Before rendering a new film
- Check the first 15 s stills (0, 1, 3, 6, 10, 15) against the hook rules above.
- Then the usual: stills across the film → full render → audio band check → commit → send MP4.
