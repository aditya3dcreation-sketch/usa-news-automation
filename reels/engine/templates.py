"""Reel templates: quiz, facts (countdown list) and story (kinetic captions)."""
import math

from PIL import Image, ImageDraw

from .core import (W, H, El, paste, Scene, Background, card_sprite, emoji_sprite, font, pill_sprite,
                   text_sprite, us_flag_sprite, ease_out_back, ease_out_cubic, clamp, render)

YELLOW = (255, 204, 0)
GREEN = (34, 197, 94)
WHITE = (255, 255, 255)
DARK = (12, 16, 32)


def _filmstrip(color=(255, 255, 255, 28)):
    def draw(img, t):
        d = ImageDraw.Draw(img)
        off = (t * 120) % 90
        for x0 in (18, W - 62):
            d.rectangle([x0, 0, x0 + 44, H], fill=(0, 0, 0, 60))
            y = -90 + off
            while y < H:
                d.rounded_rectangle([x0 + 9, y, x0 + 35, y + 44], radius=6, fill=color)
                y += 90
    return El(None, 0, 0, draw=draw)


def _outro(lines, theme_hl, emoji="👇"):
    head, pill, foot = lines
    sprites = [text_sprite(head, 104, hl=theme_hl, max_w=900), pill_sprite(pill, 52, bg=theme_hl, fg=DARK),
               emoji_sprite(emoji, 150),
               text_sprite(foot, 52, fnt="bold", color=(220, 225, 240), hl=theme_hl, max_w=860)]
    gaps = [10, 30, 10]
    total = sum(sp.height for sp in sprites) + sum(gaps)
    y = 900 - total / 2
    ys = []
    for k, sp in enumerate(sprites):
        ys.append(y + sp.height / 2)
        y += sp.height + (gaps[k] if k < len(gaps) else 0)
    els = [
        El(sprites[0], W / 2, ys[0], 0.05, anim="slam", dur=0.35),
        El(sprites[1], W / 2, ys[1], 0.55, anim="pop"),
        El(sprites[2], W / 2, ys[2], 0.75, anim="pop", float_amp=18),
        El(sprites[3], W / 2, ys[3], 1.0, anim="up"),
    ]
    return Scene(3.4, els, sfx=[(0.05, "impact", 0.6), (0.55, "pop", 0.7), (0.75, "pop", 0.5)],
                 punch=[(0.05, 0.08)], transition="zoom")


# ======================================================================= QUIZ
def quiz(spec, out):
    theme_hl = YELLOW
    bg = Background((14, 22, 60), (70, 20, 90), [(255, 204, 0), (80, 140, 255), (255, 80, 140)], seed=7)
    scenes = []
    n_q = len(spec["questions"])

    # ---- hook
    hook = Scene(2.8, transition="cut")
    hook.els += [
        El(emoji_sprite(spec.get("hook_emoji", "🧠"), 210), W / 2, 560, 0.0, anim="pop", float_amp=12),
        El(text_sprite(spec["hook"], 128, hl=theme_hl, max_w=940, upper=True), W / 2, 900, 0.18, anim="slam", dur=0.3),
        El(us_flag_sprite(200), W / 2, 1200, 0.75, anim="pop"),
        El(pill_sprite(spec.get("hook_pill", "USA EDITION"), 44, bg=WHITE, fg=DARK), W / 2, 1335, 0.85, anim="pop"),
        El(text_sprite(spec.get("hook_sub", "Answer before the timer hits zero"), 46, fnt="semi",
                       color=(215, 220, 240), max_w=860), W / 2, 1460, 1.2, anim="up"),
    ]
    hook.sfx += [(0.0, "pop", 0.5), (0.18, "impact", 0.9), (0.75, "pop", 0.6), (0.85, "pop", 0.5)]
    hook.punch.append((0.18, 0.14))
    hook.shake.append((0.18, 0.45, 16))
    hook.flash.append(0.18)
    scenes.append(hook)

    # ---- questions
    for qi, q in enumerate(spec["questions"]):
        sc = Scene(q.get("seconds", 6.6))
        t_opts, t_timer, timer_len = 0.75, 1.6, 3.0
        t_reveal = t_timer + timer_len
        sc.els.append(El(pill_sprite(f"QUESTION {qi + 1}/{n_q}", 42, bg=theme_hl, fg=DARK), W / 2, 420, 0.05, anim="pop"))
        sc.els.append(El(text_sprite(q["q"], 74, hl=theme_hl, max_w=920), W / 2, 620, 0.2, anim="up"))
        sc.sfx.append((0.05, "pop", 0.5))
        letters = "ABCD"
        cw, chh = 880, 132
        for k, opt in enumerate(q["options"]):
            y = 880 + k * 170
            correct = k == q["answer"]

            def base(fill, txt_col, letter_bg, letter_fg, mark=None, opt=opt, k=k):
                c = card_sprite(cw, chh, fill, glow=(34, 197, 94, 160) if mark else None)
                d = ImageDraw.Draw(c)
                cx, cy = 40 + 70, 40 + chh / 2
                d.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], fill=letter_bg)
                d.text((cx, cy), letters[k], font=font("black", 46), fill=letter_fg, anchor="mm")
                d.text((40 + 140, cy), opt, font=font("xbold", 54), fill=txt_col, anchor="lm")
                if mark:
                    e = emoji_sprite(mark, 72)
                    c.alpha_composite(e, (40 + cw - e.width - 30, int(cy - e.height / 2)))
                return c

            normal = base((255, 255, 255, 240), DARK, (30, 40, 90), WHITE)
            el = El(normal, W / 2, y, t_opts + 0.12 * k, anim="left" if k % 2 == 0 else "right", dur=0.5)
            if not correct:
                el.opacity = (lambda t, tr=t_reveal: 1 - 0.65 * ease_out_cubic((t - tr) / 0.3) if t > tr else 1)
            sc.els.append(el)
            sc.sfx.append((t_opts + 0.12 * k, "pop", 0.35))
            if correct:
                sc.els.append(El(base(GREEN, WHITE, WHITE, GREEN, mark="✅"), W / 2, y, t_reveal, anim="pop", dur=0.4))

        def timer(img, t, t0=t_timer, L=timer_len):
            if t < t0 - 0.2 or t > t0 + L + 0.3:
                return
            a = clamp((t - (t0 - 0.2)) / 0.2) * (1 - clamp((t - t0 - L) / 0.3))
            rem = clamp(1 - (t - t0) / L)
            cx, cy, r = W / 2, 1500, 78
            d = ImageDraw.Draw(img)
            al = int(255 * a)
            d.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=(0, 0, 0, int(140 * a)))
            d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(255, 255, 255, int(60 * a)), width=14)
            col = YELLOW if rem > 0.34 else (255, 70, 70)
            if rem > 0:
                d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * rem, fill=col + (al,), width=14)
            num = max(1, math.ceil(rem * 3)) if rem > 0 else 0
            frac = (t - t0) % 1
            s = 1 + 0.25 * (1 - ease_out_cubic(frac / 0.3)) if rem > 0 else 1
            d.text((cx, cy), str(num), font=font("black", int(78 * s)), fill=(255, 255, 255, al), anchor="mm")
        sc.els.append(El(None, 0, 0, draw=timer))
        for k in range(3):
            sc.sfx.append((t_timer + k, "tick", 0.8))
        sc.sfx += [(t_reveal, "success", 0.7)]
        sc.punch.append((t_reveal, 0.05))
        if q.get("note"):
            sc.els.append(El(text_sprite(q["note"], 44, fnt="semi", color=(230, 235, 250), hl=theme_hl, max_w=880),
                             W / 2, 1500, t_reveal + 0.35, anim="up"))
        scenes.append(sc)

    scenes.append(_outro(spec["outro"], theme_hl))
    return render(scenes, bg, out, music_style="upbeat", brand=spec.get("brand"))


# ======================================================================= FACTS
def facts(spec, out):
    theme_hl = (255, 196, 0)
    bg = Background((8, 8, 14), (60, 10, 20), [(255, 196, 0), (220, 40, 60), (255, 120, 40)], seed=11)
    scenes = []
    strip = _filmstrip()

    hook = Scene(3.2, transition="cut")
    hook.els += [
        strip,
        El(emoji_sprite(spec.get("hook_emoji", "🎬"), 190), W / 2, 560, 0.0, anim="pop", float_amp=10),
        El(text_sprite(spec["hook_a"], 82, hl=theme_hl, max_w=900), W / 2, 860, 0.1, t1=1.35, anim="up", out="up"),
        El(text_sprite(spec["hook_b"], 132, hl=theme_hl, max_w=940, upper=True), W / 2, 960, 1.45, anim="slam", dur=0.3),
        El(pill_sprite(spec.get("hook_pill", "5 FACTS"), 46, bg=theme_hl, fg=DARK), W / 2, 1290, 1.9, anim="pop"),
    ]
    hook.sfx += [(0.0, "pop", 0.4), (0.4, "riser", 0.5), (1.45, "impact", 1.0), (1.9, "pop", 0.5)]
    hook.punch.append((1.45, 0.15))
    hook.shake.append((1.45, 0.5, 18))
    hook.flash.append(1.45)
    scenes.append(hook)

    nf = len(spec["facts"])
    for i, f in enumerate(spec["facts"]):
        words = len(f["text"].split())
        dur = f.get("seconds", max(5.2, 2.2 + words * 0.21))
        sc = Scene(dur)
        num = nf - i if spec.get("countdown", True) else i + 1
        sc.els += [
            strip,
            El(text_sprite(f"#{num}", 560, color=WHITE, fnt="black", shadow=False), W / 2, 680, 0.0, anim="zoom",
               dur=0.8, opacity=lambda t: 0.07),
            El(pill_sprite(f"FACT #{num}", 40, bg=theme_hl, fg=DARK), W / 2, 400, 0.05, anim="pop"),
            El(emoji_sprite(f["emoji"], 150), W / 2, 570, 0.15, anim="pop", float_amp=10),
            El(text_sprite(f["title"], 78, color=theme_hl, fnt="black", max_w=920, upper=True), W / 2, 760, 0.3, anim="slam", dur=0.28),
            El(pill_sprite(f["tag"], 36, bg=(255, 255, 255, 40), fg=WHITE, fnt="xbold"), W / 2, 870, 0.55, anim="fade"),
        ]
        body = text_sprite(f["text"], 62, hl=theme_hl, fnt="xbold", max_w=900, line_gap=1.18)
        sc.els.append(El(body, W / 2, 920 + body.height / 2, 0.7, anim="up", dur=0.55))
        sc.sfx += [(0.3, "impact", 0.35), (0.7, "pop", 0.3)]
        sc.punch.append((0.3, 0.05))
        scenes.append(sc)

    out_sc = _outro(spec["outro"], theme_hl)
    out_sc.els.insert(0, strip)
    scenes.append(out_sc)
    return render(scenes, bg, out, music_style="cinematic", brand=spec.get("brand"))


# ======================================================================= STORY
def story(spec, out):
    red = (235, 60, 60)
    bg = Background((6, 6, 8), (34, 18, 14), [], seed=5, particles="dust", n=60)
    scenes = []

    hook = Scene(3.4, transition="cut")
    hook.els += [
        El(pill_sprite(spec["stamp"], 38, bg=(0, 0, 0, 0), fg=(230, 210, 180), fnt="mono", outline=(230, 210, 180)),
           W / 2, 560, 0.0, anim="fade", dur=0.6),
        El(text_sprite(spec["hook"], 112, hl=red, fnt="serif", max_w=940, line_gap=1.15), W / 2, 880, 0.55, anim="slam", dur=0.3),
        El(text_sprite(spec.get("hook_sub", "And nobody knows why."), 54, fnt="semi", color=(220, 205, 185), max_w=880),
           W / 2, 1230, 1.6, anim="up"),
    ]
    hook.sfx += [(0.0, "boom_low", 0.6), (0.55, "impact", 1.0), (1.6, "pop", 0.2)]
    hook.punch.append((0.55, 0.14))
    hook.shake.append((0.55, 0.5, 16))
    hook.flash.append(0.55)
    scenes.append(hook)

    for b in spec["beats"]:
        words = b["text"].replace("*", "").split()
        per = 0.17
        dur = b.get("seconds", max(3.4, 1.6 + len(words) * 0.28))
        sc = Scene(dur, transition=b.get("transition", "whip"))
        if b.get("tag"):
            sc.els.append(El(pill_sprite(b["tag"], 34, bg=(0, 0, 0, 0), fg=(230, 210, 180), fnt="mono",
                                         outline=(230, 210, 180)), W / 2, 500, 0.0, anim="fade"))
        if b.get("emoji"):
            sc.els.append(El(emoji_sprite(b["emoji"], 140), W / 2, 660, 0.05, anim="pop", float_amp=8))
        cache = {}

        def kinetic(img, t, text=b["text"], n=len(words), cache=cache, size=b.get("size", 80)):
            k = min(n, int(t / per) + 1)
            if k not in cache:
                cache[k] = text_sprite(text, size, hl=red, fnt="serif", max_w=920, line_gap=1.22, visible_words=k)
            spr = cache[k]
            paste(img, spr, W / 2 - spr.width / 2, 770)
        sc.els.append(El(None, 0, 0, draw=kinetic))
        if b.get("hit"):
            sc.sfx.append((0.0, "impact", 0.5))
            sc.punch.append((0.0, 0.06))
        scenes.append(sc)

    scenes.append(_outro(spec["outro"], red))
    return render(scenes, bg, out, music_style="dark", music_gain=0.3, brand=spec.get("brand"))


TEMPLATES = {"quiz": quiz, "facts": facts, "story": story}
