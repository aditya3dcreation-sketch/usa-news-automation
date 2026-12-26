"""Overlay for the bicycle Short. Reuses the shared pixel UI."""
import numpy as np
import scene  # noqa: F401
import ui
from ui import (panel, draw_text, text_width, caption, step_label, watermark, WHITE, YELLOW, GREY, GREEN, REDC)
from engine import W

ui.STEP_WORD = {1: 'CATCH', 2: 'SPREAD', 3: 'CARRY'}
T_REAL = scene.SUIT_KG


def gauge(img, t):
    if t < scene.T_TITLE or t >= scene.CARD[1]:
        return
    x0, y0, x1, y1 = 140, 392, 264, 458
    panel(img, x0, y0, x1, y1)
    pl = scene.pressure_left(t)
    if pl is not None:
        draw_text(img, x0 + 8, y0 + 6, 'BLAST PRESSURE', 1, color=GREY, shadow=False)
        txt = '%d%%' % round(pl)
        draw_text(img, x1 - 8 - text_width(txt, 2), y0 + 24, txt, 2, color=YELLOW if pl > 40 else GREEN, shadow=False)
        bx0, bx1, by = x0 + 8, x1 - 8, y0 + 50
        img[by:by + 5, bx0:bx1] = (6, 7, 15)
        img[by + 1:by + 4, bx0:bx0 + int((bx1 - bx0) * pl / 100.0)] = YELLOW if pl > 40 else GREEN
        return
    x, v, s = scene.frag_state(t)
    draw_text(img, x0 + 8, y0 + 6, 'FRAGMENT', 1, color=GREY, shadow=False)
    txt = '%d M/S' % round(v / 5.0) * 5 if False else '%d M/S' % (int(v / 5) * 5)
    draw_text(img, x1 - 8 - text_width(txt, 2), y0 + 18, txt, 2, color=REDC if v > 200 else (YELLOW if v > 0 else GREEN), shadow=False)
    draw_text(img, x0 + 8, y0 + 40, 'LAYERS TORN', 1, color=GREY, shadow=False)
    n = scene.layers_pierced(t)
    draw_text(img, x1 - 8 - text_width('%d/8' % n, 1), y0 + 40, '%d/8' % n, 1, color=WHITE, shadow=False)
    draw_text(img, x0 + 8, y0 + 52, 'EXAMPLE SPEED', 1, color=GREY, shadow=False)


def tag(img, t):
    if t < scene.T1 or t >= scene.T_UP:
        return
    txt = 'EXTREME SLOW-MO'
    w = text_width(txt, 1) + 14
    panel(img, 4, 6, 4 + w, 20, border=YELLOW, bw=1)
    if int(t * 4) % 2 == 0:
        img[11:15, 8:12] = YELLOW
    draw_text(img, 15, 10, txt, 1, color=YELLOW, shadow=False)


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('BOMB SUIT', YELLOW), ('PROTECT?', WHITE))):
        if age < 0.1 * i:
            break
        sc = 3 if text_width(s, 3) <= W - 16 else 2
        tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS ITS', '*WEIGHT*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 70, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '%d KG' % T_REAL; sc = 7 if age > 0.1 else 5
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('WEIGHT OF THE *SUIT*', 'ALONE (TYPICAL)'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('LAYERS CATCH *FRAGMENTS*', 'FOAM SPREADS *PRESSURE*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 2.0:
        panel(img, x0, y1 + 4, x1, y1 + 38, bw=2)
        s = 'NEW MACHINE EVERY DAY'
        tw = text_width(s, 1); draw_text(img, (W - tw) // 2, y1 + 10, s, 1, color=GREY, shadow=False)
        s = '*FOLLOW* FOR MORE'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y1 + 20, s, 2)


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'WHAT STOPPED THIS *FRAGMENT*?', None),
    (scene.T_TITLE, _T[0], "LET'S *REWIND*", None),
    (_T[0], _T[1], 'A *FRAGMENT* FLIES AT THE SUIT', 1),
    (_T[1], _T[2], 'IT TEARS THROUGH THE *COVER*...', 1),
    (_T[2], _T[3], '*ARAMID* LAYERS SLOW IT TO A STOP', 1),
    (_T[3], _T[4], 'THEN THE *BLAST WAVE* ARRIVES', 2),
    (_T[4], _T[5], '*FOAM + PLATES* SPREAD THE PRESSURE', 2),
    (_T[5], scene.T_UP, 'ALL THESE LAYERS *ADD UP*', 3),
]
T_CARD0, T_CARD1 = scene.CARD[0] + 0.2, scene.CARD[1]


def overlay(img, t, v):
    tag(img, t)
    if scene.T_COLD <= t < scene.T_TITLE:
        title_card(img, t - scene.T_COLD)
    for t0, t1, cap, step in CAPTIONS:
        if t0 <= t < t1:
            caption(img, cap, t - t0)
            if step:
                first = min(c[0] for c in CAPTIONS if c[3] == step)
                step_label(img, step, t - first)
    if T_CARD0 <= t < T_CARD1:
        final_card(img, t - T_CARD0)
    gauge(img, t)
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
