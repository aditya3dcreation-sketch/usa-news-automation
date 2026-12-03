// 9:16 Shorts built from a film's scenes. Include after the film:
//   // @include films/<name>/film.js
//   // @include engine/short.js
// then call makeShort({...}). The film's 1920x1080 world is shown zoomed (Z) in a window
// between the big top text and the bottom of the frame.

const SW = 1080, SH = 1920;

// Huge white words with a fat black outline (thumbnail style).
function bigWord(ctx, str, x, y, size, color = '#ffffff', alpha = 1) {
  withAlpha(ctx, alpha, () => {
    ctx.save(); ctx.font = font(size, 'Heavy'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    const w = ctx.measureText(str).width; ctx.translate(x, y); if (w > 1000) ctx.scale(1000 / w, 1000 / w);
    ctx.strokeStyle = '#000'; ctx.lineWidth = size * 0.2; ctx.strokeText(str, 0, 0);
    ctx.fillStyle = color; ctx.fillText(str, 0, 0); ctx.restore();
  });
}

// Wrapped subtitle, centred in the 1080 frame.
function shortSub(ctx, str, y, alpha, color = PAL.text, size = 64) {
  ctx.font = font(size); const lines = []; let cur = '';
  for (const w of str.split(' ')) { const nx = cur ? cur + ' ' + w : w; if (ctx.measureText(nx).width > 940 && cur) { lines.push(cur); cur = w; } else cur = nx; }
  lines.push(cur);
  lines.forEach((l, i) => text(ctx, l, SW / 2, y + (i - (lines.length - 1) / 2) * size * 1.15, { size, alpha, color }));
}

// cfg:
//   clips:    [{a, b, scene (film scene start time), l0 (scene local start), cropX (world left edge), speed=1}]
//   cards:    [{a, b, draw(ctx, lt)}]          full-frame cards (bridges, end card) drawn on black
//   caps:     [{a, b, text, color}]            subtitles (y = subY)
//   whispers: [{a, b, text}]                   the Feed, cyan typing, top of the window
//   says:     [{a, b, text}]                   speech bubble, top of the window
//   top(t):   -> [[text, color, size], [text, color, size]] or null   big hook text above the window
function makeShort(cfg) {
  const Z = cfg.zoom || 1.25, WIN_Y = cfg.winY || 430, WH = 1080 * Z, subY = cfg.subY || 1480;
  const sceneAt = a => { const s = SCENES.find(s => s.a === a); if (!s) throw new Error('no film scene at ' + a); return s; };
  FILM.width = SW; FILM.height = SH; FILM.duration = cfg.duration;
  FILM.render = function (ctx, t) {
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, SW, SH);
    for (const c of cfg.clips) {
      if (t < c.a || t >= c.b) continue;
      const dip = 0.15, a = Math.min(c.a === 0 ? 1 : prog(t, c.a, c.a + dip), 1 - prog(t, c.b - dip, c.b));
      withAlpha(ctx, a, () => {
        ctx.save(); ctx.beginPath(); ctx.rect(0, WIN_Y, SW, WH); ctx.clip();
        ctx.translate(0, WIN_Y); ctx.scale(Z, Z); ctx.translate(-c.cropX, 0);
        ctx.fillStyle = PAL.bg; ctx.fillRect(c.cropX, 0, SW, 1080);
        sceneAt(c.scene).draw(ctx, c.l0 + (t - c.a) * (c.speed || 1), t);
        ctx.restore();
      });
    }
    for (const [y0, y1] of [[WIN_Y, WIN_Y + 140], [WIN_Y + WH, WIN_Y + WH - 140]]) {
      const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g; ctx.fillRect(0, Math.min(y0, y1), SW, 140);
    }
    for (const c of cfg.cards || []) if (t >= c.a && t < c.b) c.draw(ctx, t - c.a);
    const top = cfg.top && cfg.top(t);
    if (top) top.forEach(([s, col, size], i) => bigWord(ctx, s, SW / 2, 230 + i * 115, size || (i ? 120 : 96), col || '#ffffff'));
    for (const w of cfg.whispers || []) {
      const al = fade(t, w.a, w.b, 0.2, 0.3); if (al <= 0) continue;
      const n = Math.floor(w.text.length * prog(t, w.a, w.a + 0.8));
      text(ctx, w.text.slice(0, n), SW / 2, WIN_Y + 110, { size: 56, color: PAL.feed, glow: PAL.feed, alpha: al });
    }
    for (const s of cfg.says || []) {
      const al = fade(t, s.a, s.b, 0.2, 0.3); if (al <= 0) continue;
      withAlpha(ctx, al, () => {
        ctx.font = font(54); const w = ctx.measureText(s.text).width + 60, y = WIN_Y + 110;
        rr(ctx, SW / 2 - w / 2, y - 44, w, 88, 28); fill(ctx, 'rgba(10,12,16,.9)'); stroke(ctx, '#9aa1ad', 3);
        text(ctx, s.text, SW / 2, y + 2, { size: 54 });
      });
    }
    for (const c of cfg.caps || []) { const al = fade(t, c.a, c.b, 0.2, 0.25); if (al > 0) shortSub(ctx, c.text, subY, al, c.color); }
  };
}

// Standard end card: two big lines, hourglass, "full film on the channel".
function endCard(line1, line2, color2 = PAL.amber) {
  return (ctx, lt) => {
    bigWord(ctx, line1, SW / 2, 760, 96, '#ffffff', prog(lt, 0.1, 0.4));
    bigWord(ctx, line2, SW / 2, 880, 120, color2, prog(lt, 0.3, 0.6));
    hourglass(ctx, SW / 2, 1080, 80, 1, lt);
    text(ctx, 'full film on the channel', SW / 2, 1250, { size: 56, alpha: prog(lt, 1.0, 1.4) });
    text(ctx, 'TINY WARS', SW / 2, 1340, { size: 44, family: 'Heavy', color: '#9aa1ad', alpha: prog(lt, 1.2, 1.6), spacing: 6 });
  };
}

// Quick bridge card ("14 DAYS EARLIER").
function bridgeCard(str, color = '#ffffff') {
  return (ctx, lt) => {
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, SW, SH);
    bigWord(ctx, str, SW / 2 + (1 - easeOut(prog(lt, 0, 0.3))) * 60, SH / 2, 110, color, prog(lt, 0, 0.15));
  };
}
