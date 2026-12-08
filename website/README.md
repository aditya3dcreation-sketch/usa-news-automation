# MAUSAM — scroll-driven 3D website

A one-page, premium product site for **Mausam**, a fictional brand of small-batch sparkling sodas, one for each Indian season:
Basant (spring), Garmi (summer), Barsaat (monsoon), Sharad (autumn) and Sardi (winter).

The site follows the architecture of the `scroll-3d-website` skill (Kilnhouse playbook): one fixed WebGL canvas, one
"rig" object, and one GSAP timeline scrubbed by scroll. A single can flies through the whole page.

## Sections

1. **Preloader** – a cartoon can logo that fills as the page loads, cracks open, then flies into the nav.
2. **Hero slider** – five flavours: arrows, dots, keyboard, swipe or sideways trackpad. The cans swap and
   brush-painted names slide past. Fruit is blown in, and a fruit character with a face follows the cursor,
   blinks and "breathes" its flavour.
3. **01 Dive in** – the soda rises up the screen (shader), and the can sinks into it with bubbles.
4. **02 Read the can** – a dark room. The can turns around, and its printed back label is read word by word.
5. **03 Flavour** – an ingredient storm around the can. Its wind follows your scroll speed. Tasting-note splats.
6. **04 Served ice cold** – a cold room grows from the centre, condensation forms on the can, and the temperature counts down.
7. **05 The line-up** – the 3D cans land inside the product cards. Tap a card to flip it; "+" flies a can to the cart.
8. **Footer** – newsletter (client only), live open/closed status in IST, interactive wordmark.

Everything 3D is procedural (lathe-built can, painted canvas labels, generated fruit). There are no external model files.

## Stack

Next.js 15 (static export), React 19, three.js via @react-three/fiber and drei, GSAP and ScrollTrigger, Lenis, zustand.

## Run

```bash
npm install
npm run dev        # http://localhost:3000
npm run build      # static site in ./out
npx serve out      # preview the build
```

Deploy the `out/` folder to any static host (Cloudflare Pages, Netlify, Vercel, GitHub Pages).

## Where things live

| Path | What |
|---|---|
| `src/lib/data.ts` | The five flavours: copy, colours, notes, ingredients |
| `src/lib/rig.ts` | Cached viewport, the rig, hero/range state, easing helpers |
| `src/lib/scroll.ts` | Lenis setup, velocity skew, pose sets and the scroll director timeline |
| `src/lib/labels.ts` | Runtime can-label and condensation painters |
| `src/three/*` | Scene, cans, garnish characters, ingredient storm, soda tide shader |
| `src/components/*` | Preloader, nav, hero, story sections, range cards, footer |
