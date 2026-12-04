# Reels generator

Makes vertical 1080x1920 Facebook/Instagram Reels from a JSON spec. Everything
(animation, music, sound effects) is generated locally, so nothing in the output
is copyrighted.

```
python3 -m reels.build reels/specs/quiz_us_geography_01.json
# -> reels/output/quiz_us_geography_01.mp4 + _caption.txt
```

Templates (`"template"` in the spec):

| template | use for | spec keys |
|---|---|---|
| `quiz`  | trivia with A/B/C options, 3s timer, answer reveal | `hook`, `questions[] {q, options, answer, note}`, `outro` |
| `facts` | numbered countdown of facts (movies, history...) | `hook_a`, `hook_b`, `facts[] {title, tag, emoji, text}`, `outro` |
| `story` | kinetic-caption storytelling (mysteries, history) | `stamp`, `hook`, `beats[] {tag, emoji, text, hit}`, `outro` |

Wrap words in `*asterisks*` to highlight them. `outro` is `[headline, pill, footer]`.
Check every fact before publishing.
