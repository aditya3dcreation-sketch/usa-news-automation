# Circuit Snap

A neon block puzzle for the web: 9x9 board, three chips per tray, row and column clears, combos, power nodes.
Plain HTML, CSS and JavaScript with no build step and no downloads at run time (except a portal's own SDK).

- **Play locally:** open `index.html`, or run `python3 -m http.server` here.
- **Test the rules:** `node --test test/engine.test.js`

## Files

| File | What it holds |
|---|---|
| `js/config.js` | Game name, ad portal, time between interstitials |
| `js/engine.js` | Rules, fair dealer, scoring, levels, daily seed (no drawing) |
| `js/view.js` | Canvas drawing, drag and drop, keyboard |
| `js/game.js` | Screens, saved progress, round flow |
| `js/portal.js` | CrazyGames, Playgama and test ads behind one interface |
| `js/sound.js`, `js/art.js` | Generated sounds; SVG city |

## Tuning

- Piece weights: `FAMILIES`; difficulty curve: `difficulty()`; level goals: `levelSpec()`, all in `engine.js`.
- After a change, the tests replay all 40 levels and 30 dailies with a simple bot and fail if one cannot be won.

## Publishing

1. Choose a name. **"Circuit Snap" is already used by another game on the App Store.** Change `name` in `js/config.js`, and the title and description in `index.html`.
2. CrazyGames: set `portal: 'crazygames'`.
   Playgama: set `portal: 'playgama'` and put `playgama-bridge.js` (from the npm package `@playgama/bridge`) and your `playgama-bridge-config.json` next to `index.html`.
3. Zip the contents of this folder without `test/`, upload it, and try both ad types in the portal's preview tool.

The portal code follows the published APIs but has not been run against a live portal yet.

The font is Chakra Petch, under the SIL Open Font License (`fonts/OFL.txt`).
