# Neon Gridlock

A neon block puzzle for the web: 9x9 board, three chips per tray, row and column clears, combos, power nodes.
Plain HTML, CSS and JavaScript with no build step and no downloads at run time (except a portal's own SDK).

- **Play locally:** run `python3 -m http.server` here. Opening `index.html` directly also works, but without sound.
- **Test the rules:** `node --test test/engine.test.js`

## Files

| File | What it holds |
|---|---|
| `js/config.js` | Game name, ad portal, time between interstitials |
| `js/engine.js` | Rules, fair dealer, scoring, levels, daily seed (no drawing) |
| `js/view.js` | Canvas drawing, drag and drop, keyboard |
| `js/game.js` | Screens, saved progress, tutorial, round flow |
| `js/portal.js` | CrazyGames, Playgama and test ads behind one interface; saves |
| `js/sound.js`, `audio/` | Music and effects (all CC0, see `audio/CREDITS.txt`) |
| `js/art.js` | SVG city |
| `js/perf.js` | Frame-rate summary for the portal's statistics |
| `js/boot.js` | Playgama build only: starts the Bridge before the game loads |

## Tuning

- Piece weights: `FAMILIES`; difficulty curve: `difficulty()`; level goals: `levelSpec()`, all in `engine.js`.
- After a change, the tests replay all 40 levels and 30 dailies with a simple bot and fail if one cannot be won.

## Publishing

1. The name is set in `js/config.js` and in the title of `index.html`. A few small browser games also use "Neon Gridlock"; no App Store, Google Play, Steam, CrazyGames or Playgama listing turned up in a web search (Dec 2026).
2. CrazyGames: set `portal: 'crazygames'`.
   Playgama: unpack the npm package `@playgama/bridge` and run `./build-playgama.sh path/to/package out.zip`. The ZIP is ready to upload, so skip step 3's zipping. Raise `version` in `js/config.js` first.
3. Zip the contents of this folder without `test/`, upload it, and try both ad types in the portal's preview tool.

The portal code follows the published APIs but has not been run against a live portal yet.

The font is Chakra Petch, under the SIL Open Font License (`fonts/OFL.txt`).
