---
name: scroll-3d-website
description: Build a scroll-driven, 3D product website: one fixed WebGL canvas that runs through the whole page, with a GSAP timeline scrubbed by scroll that moves a hero object (a can, bottle, device) through pinned story sections. Stack: Next.js static export, react-three-fiber/drei, GSAP ScrollTrigger, Lenis and zustand. Use for immersive landing pages, product showcases, scrollytelling sites, hero sliders with 3D, "fly-to-cart" shop interactions, or performance tuning of three.js and GSAP pages, phones included. Based on the Kilnhouse tin can playbook.
---

# Scroll-driven 3D website

This skill packages the Kilnhouse "tin can" playbook
(https://github.com/alagappan567/kilnhouse-tin-can-playbook). That playbook describes a one-page brewery site
where one photoreal can flies through every section. Use its architecture, its mechanics and its performance
rules for any product. Swap the brand, the products and the 3D hero object.

## Reference files (read as needed)

| File | Read it when |
|---|---|
| `references/prompt.md` | Planning or building. Has a master brief and 20 build-order steps: data/state, scroll director, 3D scene, painted labels, preloader, nav, hero slider, each story section, product cards, bundle builder, fly-to-cart, footer, the performance pass, the mobile pass, and deploy |
| `references/pseudocode.md` | Implementing a mechanic. Covers the scroll director timeline, per-frame pose damping, velocity skew, preloader, liquid spring, hero slider, particle storm, condensation maps, the pour, card layout, the pack builder, fly-to-cart, shader warm-up, adaptive DPR |
| `references/how-we-made.md` | Making architecture or design-system decisions, and fixing performance. It has a table of measured problems and their fixes |

Screenshots of the finished site are in the source repo's `screenshots/` folder.

## Core architecture (always apply)

1. **One canvas.** A single fixed, transparent, full-screen WebGL canvas with `pointer-events: none` draws all 3D.
   DOM "back" panels (giant type) sit under it and "front" panels (copy, buttons) sit over it. They are sticky
   `100svh` panels inside tall (240–320vh) "stage" sections.
2. **One rig.** A plain mutable object holds the hero object's pose in *viewport units* (x, y, scale, rotations)
   and 0..1 progress values for every effect. Only GSAP writes it. Only the render loop reads it.
3. **One director.** A paused GSAP timeline whose time unit is document pixels, scrubbed directly by one ScrollTrigger
   from 0 to max scroll. Tweens sit at the measured section tops and pin lengths. Rebuild after fonts load and on
   debounced resize, and ignore height-only resizes on touch devices. Keep separate pose sets for desktop, phone
   and short phone.
4. **Damp, don't tween, in the frame loop:** `current += (target - current) * (1 - exp(-7*dt))`.
5. **Theme without re-rendering.** Write accent CSS variables from a store subscription, never by re-rendering the root.

## Build workflow

1. Adapt the master brief in `references/prompt.md` §0 to the user's brand: name, products, colours, fonts and hero object.
   Confirm anything the user hasn't specified only when it changes the build. Otherwise choose sensible defaults.
2. Build in the prompt.md order, one step at a time. After each step, run the site and check it at **1440×900 and
   390×844** (use Playwright screenshots).
3. Do the performance pass (§18) and the mobile pass (§19) before shipping. Measure before and after.

## Performance rules (from the measured fixes)

- Never read layout (`innerWidth`, `scrollY`, `getBoundingClientRect`) inside a frame. Cache it on scroll and resize.
- Animate opacity and transform only. Don't transition inherited custom properties on `:root`. Set per-frame
  variables on small subtrees.
- Bake SVG filters into WebP images, because Safari runs them on the CPU.
- Compile shaders (`compileAsync`) and upload textures behind the preloader, but never hold it more than about 2.5s.
- Mount everything once and toggle visibility, so switching products compiles nothing. Pool kits and prewarm them in idle callbacks.
- On phones use fewer particles, smaller textures, a lower DPR floor and native touch momentum.
- Stop the render loop when the 3D layer is off screen.
- Respect `prefers-reduced-motion`.

## Assets and credits

Use only CC/CC0 models and keep their attribution (list them in the footer credits). Optimize GLBs with
gltf-transform and meshoptimizer, and use WebP textures. Don't reuse the fictional Kilnhouse branding as the user's
brand. Treat it as an example.
