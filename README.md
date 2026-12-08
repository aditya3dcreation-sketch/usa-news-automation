# usa-news-automation

**The Fifty Ledger**: a front page for American news, built with Next.js 16, Tailwind CSS v4, GSAP ScrollTrigger and Lenis smooth scrolling.

## Run

```bash
npm install
npm run dev     # http://localhost:3000
npm run build && npm start
```

## Page sections

- Masthead with a letter-by-letter reveal, sticky section nav and a looping "Live" news ticker
- Lead story with word-by-word headline reveal and parallax cover art
- "By the numbers" counters that animate when scrolled into view
- Top stories grid with staggered scroll reveals
- "Coast to coast": a pinned section that scrolls the regions horizontally (native swipe on mobile)
- Newsletter sign-up footer (demo form, sends nothing)

All motion is turned off when the visitor has `prefers-reduced-motion` set. The cover art is pure CSS, so the page uses no image files.

## Content

Everything in `src/data/news.ts` is **sample content** (`IS_SAMPLE_CONTENT = true`). The automation step should write real, attributed stories into the same shapes (`Story`, `Region`, `Figure`, `tickerItems`) and set the flag to `false`.
