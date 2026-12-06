// DataGrab content script: finds repeating data (tables and lists) on the
// current page and turns them into rows and columns.
// Injected on demand from the popup; safe to inject more than once.
(() => {
  if (window.__dataGrab) return;

  const SKIP = new Set([
    'SCRIPT', 'STYLE', 'NOSCRIPT', 'SVG', 'TEMPLATE', 'HEAD', 'SELECT',
    'OPTION', 'BR', 'HR', 'IFRAME', 'CANVAS', 'VIDEO', 'AUDIO', 'BUTTON', 'INPUT', 'TEXTAREA',
  ]);
  const INLINE = new Set([
    'SPAN', 'B', 'STRONG', 'I', 'EM', 'SMALL', 'SUP', 'SUB', 'U', 'MARK', 'ABBR',
    'TIME', 'DATA', 'CODE', 'S', 'DEL', 'INS', 'BDI', 'BDO', 'WBR', 'Q', 'CITE', 'LABEL', 'FONT',
  ]);
  const TABLE_TAGS = new Set(['TABLE', 'TBODY', 'THEAD', 'TFOOT', 'TR']);
  const NOISY_CLASS = /\d{3,}|^(active|selected|hover|focus|odd|even|first|last|is-|js-)|--(active|selected|open)/i;
  const MAX_ELEMENTS = 25000;
  const HL_STYLE_ID = 'datagrab-highlight-style';

  let candidates = [];
  let selected = null; // candidate object currently shown in the popup

  const clean = (s) => (s || '').replace(/\s+/g, ' ').trim();

  const isVisible = (el) => {
    if (!el.getClientRects().length) return false;
    const cs = getComputedStyle(el);
    return cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0';
  };

  // Structural signature of an element: tag + stable class names.
  const sig = (el) => {
    const classes = [...el.classList].filter((c) => !NOISY_CLASS.test(c)).sort();
    return classes.length ? `${el.tagName}.${classes.join('.')}` : el.tagName;
  };

  const countFields = (root) => {
    let k = 0;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    while (w.nextNode() && k < 30) if (clean(w.currentNode.nodeValue)) k++;
    return k + Math.min(root.querySelectorAll('img, a[href]').length, 6) * 0.5;
  };

  // Text of an element with spaces between separate pieces (cells, spans).
  const textPreview = (el, max = 80) => {
    const parts = [];
    let len = 0;
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (w.nextNode() && len < max) {
      const t = clean(w.currentNode.nodeValue);
      if (t) { parts.push(t); len += t.length + 1; }
    }
    return parts.join(' ').slice(0, max);
  };

  // ---------- Detection ----------

  function findTables() {
    const out = [];
    for (const t of document.querySelectorAll('table')) {
      if (!isVisible(t)) continue;
      const rows = [...t.rows].filter((r) => [...r.cells].some((c) => c.tagName === 'TD'));
      if (rows.length < 2) continue;
      const cols = Math.max(...rows.map((r) => r.cells.length));
      if (cols < 2 && rows.length < 3) continue;
      // Layout tables (one big cell wrapping the page) are not data.
      if (cols === 1 && rows.some((r) => r.querySelector('table'))) continue;
      out.push({ type: 'table', el: t, items: rows, score: rows.length * Math.min(cols, 12) * 1.3 });
    }
    return out;
  }

  function findLists() {
    const out = [];
    const all = document.body ? document.body.getElementsByTagName('*') : [];
    const limit = Math.min(all.length, MAX_ELEMENTS);
    for (let i = 0; i < limit; i++) {
      const el = all[i];
      if (el.children.length < 3 || SKIP.has(el.tagName) || TABLE_TAGS.has(el.tagName)) continue;

      const groups = new Map();
      for (const c of el.children) {
        if (SKIP.has(c.tagName)) continue;
        const s = sig(c);
        if (!groups.has(s)) groups.set(s, []);
        groups.get(s).push(c);
      }
      let best = null;
      for (const g of groups.values()) if (!best || g.length > best.length) best = g;
      if (!best || best.length < 3) continue;

      const items = best.filter((c) => isVisible(c) && clean(c.textContent).length > 0);
      if (items.length < 3) continue;

      const sample = items.slice(0, 12);
      const avgFields = sample.reduce((a, c) => a + Math.min(countFields(c), 15), 0) / sample.length;
      const avgText = sample.reduce((a, c) => a + Math.min(clean(c.textContent).length, 400), 0) / sample.length;
      let score = items.length * (1 + avgFields) * Math.log10(10 + avgText);
      if (el.closest('nav, header, footer, [role="navigation"], [role="menu"]')) score *= 0.25;
      if (avgFields < 1.5) score *= 0.4; // plain link menus, tag clouds
      out.push({ type: 'list', el, items, score });
    }
    return out;
  }

  function detect() {
    const prevEl = selected && selected.el;
    const found = [...findTables(), ...findLists()].sort((a, b) => b.score - a.score);

    // Drop duplicates and candidates nested inside an already-chosen item
    // (e.g. a row of tags inside each product card).
    const chosen = [];
    for (const c of found) {
      if (chosen.some((p) => p.el === c.el)) continue;
      if (chosen.some((p) => p.items.some((it) => it.contains(c.el)))) continue;
      chosen.push(c);
      if (chosen.length >= 10) break;
    }
    candidates = chosen;

    let selectedIndex = candidates.findIndex((c) => c.el === prevEl);
    if (selectedIndex < 0) selectedIndex = 0;

    return {
      selectedIndex,
      candidates: candidates.map((c, i) => ({
        index: i,
        type: c.type,
        count: c.items.length,
        preview: textPreview(c.items[0]),
      })),
    };
  }

  // ---------- Extraction ----------

  function columnName(key, used) {
    const [path, kind] = key.split('|');
    const last = path.split('>').pop() || '';
    const [tag, ...classes] = last.split('.');
    let base = classes.length
      ? classes.reduce((a, b) => (b.length > a.length ? b : a)) // most descriptive class
      : (tag || 'item').toLowerCase();
    base = base.replace(/^(css|sc|jsx|styles?)-/i, '').replace(/[_-]+/g, ' ').trim() || 'field';
    if (kind === 'href') base = /link|url|href/i.test(base) ? base : `${base} link`;
    else if (kind === 'src') base = /image|img|photo|thumb|pic/i.test(base) ? base : `${base} image`;
    else if (kind === 'alt') base += ' image text';
    let name = base;
    let n = 2;
    while (used.has(name.toLowerCase())) name = `${base} ${n++}`;
    used.add(name.toLowerCase());
    return name;
  }

  function itemFields(item) {
    const fields = [];
    const seen = new Map();
    const push = (key, value) => {
      const n = seen.get(key) || 0;
      seen.set(key, n + 1);
      fields.push([n ? `${key}#${n}` : key, value]);
    };
    const pushMedia = (el, path) => {
      if (el.tagName === 'A' && el.href && !el.href.startsWith('javascript:')) push(`${path}|href`, el.href);
      if (el.tagName === 'IMG') {
        const src = el.currentSrc || el.src || el.getAttribute('data-src');
        if (src && !src.startsWith('data:')) push(`${path}|src`, src);
        if (clean(el.alt)) push(`${path}|alt`, clean(el.alt));
      }
    };
    // Inline children without their own class (e.g. "₹<b>499</b>") belong to the
    // same value; a classed child (e.g. <span class="old-price">) is its own field.
    const isInlineOnly = (el) => [...el.children].every(
      (c) => INLINE.has(c.tagName) && !c.getAttribute('class') && isInlineOnly(c),
    );

    const walk = (node, path) => {
      for (const ch of node.childNodes) {
        if (ch.nodeType === Node.TEXT_NODE) {
          const t = clean(ch.nodeValue);
          if (t) push(`${path}|text`, t);
          continue;
        }
        if (ch.nodeType !== Node.ELEMENT_NODE || SKIP.has(ch.tagName)) continue;
        if (ch.tagName !== 'IMG' && !isVisible(ch)) continue;
        const p = `${path}>${sig(ch)}`;
        pushMedia(ch, p);
        if (ch.tagName === 'IMG') continue;
        if (isInlineOnly(ch)) {
          // Treat "₹<b>499</b>" style markup as one value.
          const t = clean(ch.textContent);
          if (t) push(`${p}|text`, t);
          continue;
        }
        walk(ch, p);
      }
    };
    pushMedia(item, '');
    if (isInlineOnly(item)) {
      const t = clean(item.textContent);
      if (t) push('|text', t);
    } else {
      walk(item, '');
    }
    return fields;
  }

  function extractList(c) {
    const perItem = c.items.map(itemFields);
    const order = [];
    const coverage = new Map();
    for (const fields of perItem) {
      for (const [key] of fields) {
        if (!coverage.has(key)) { coverage.set(key, 0); order.push(key); }
        coverage.set(key, coverage.get(key) + 1);
      }
    }
    const minCover = Math.max(1, Math.ceil(perItem.length * 0.2));
    const keys = order.filter((k) => coverage.get(k) >= minCover);
    const used = new Set();
    const columns = keys.map((k) => columnName(k.replace(/#\d+$/, ''), used));
    const rows = perItem.map((fields) => {
      const m = new Map(fields);
      return keys.map((k) => m.get(k) ?? '');
    });
    return { columns, rows };
  }

  function extractTable(c) {
    const t = c.el;
    let headerCells = null;
    const headRow = (t.tHead && t.tHead.rows[t.tHead.rows.length - 1])
      || [...t.rows].find((r) => r.cells.length && [...r.cells].every((x) => x.tagName === 'TH'));
    if (headRow) headerCells = [...headRow.cells];

    const expand = (row) => {
      const cells = [];
      for (const cell of row.cells) {
        const span = Math.min(cell.colSpan || 1, 20);
        for (let i = 0; i < span; i++) cells.push(i === 0 ? cell : null);
      }
      return cells;
    };
    const bodyRows = c.items.map(expand);
    const width = Math.max(...bodyRows.map((r) => r.length), headerCells ? expand(headRow).length : 0);
    const headers = headerCells ? expand(headRow).map((h) => (h ? clean(h.textContent) : '')) : [];

    const used = new Set();
    const uniq = (name) => {
      let n = name; let k = 2;
      while (used.has(n.toLowerCase())) n = `${name} ${k++}`;
      used.add(n.toLowerCase());
      return n;
    };

    const columns = [];
    const getters = [];
    for (let i = 0; i < width; i++) {
      const name = uniq(headers[i] || `Column ${i + 1}`);
      columns.push(name);
      getters.push((cells) => (cells[i] ? clean(cells[i].innerText || cells[i].textContent) : ''));
      const hasLink = bodyRows.some((cells) => cells[i] && cells[i].querySelector('a[href]'));
      if (hasLink) {
        columns.push(uniq(`${name} link`));
        getters.push((cells) => {
          const a = cells[i] && cells[i].querySelector('a[href]');
          return a && !a.href.startsWith('javascript:') ? a.href : '';
        });
      }
    }
    const rows = bodyRows.map((cells) => getters.map((g) => g(cells)));
    return { columns, rows };
  }

  function extract(index) {
    const c = candidates[index];
    if (!c) return { columns: [], rows: [] };
    selected = c;
    const data = c.type === 'table' ? extractTable(c) : extractList(c);
    // Drop columns that are empty in every row.
    const keep = data.columns.map((_, i) => data.rows.some((r) => r[i] !== ''));
    return {
      columns: data.columns.filter((_, i) => keep[i]),
      rows: data.rows.map((r) => r.filter((_, i) => keep[i])),
      pageTitle: document.title,
      pageUrl: location.href,
    };
  }

  // ---------- Highlight ----------

  function clearHighlight() {
    document.querySelectorAll('[data-datagrab-item]').forEach((el) => el.removeAttribute('data-datagrab-item'));
    document.getElementById(HL_STYLE_ID)?.remove();
  }

  async function highlight(index) {
    clearHighlight();
    const c = candidates[index];
    if (!c) return;
    const style = document.createElement('style');
    style.id = HL_STYLE_ID;
    style.textContent = '[data-datagrab-item]{outline:2px dashed #7c3aed !important;outline-offset:-2px !important;background-color:rgba(124,58,237,.07) !important}';
    document.documentElement.appendChild(style);
    const BATCH = 50;
    for (let i = 0; i < c.items.length; i += BATCH) {
      await new Promise((r) => requestAnimationFrame(() => {
        c.items.slice(i, i + BATCH).forEach((el) => el.setAttribute('data-datagrab-item', ''));
        r();
      }));
    }
    c.items[0].scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  // ---------- Auto-scroll (loads infinite-scroll pages) ----------

  async function autoScroll(maxRounds = 15) {
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const scroller = document.scrollingElement || document.documentElement;
    let stableRounds = 0;
    let rounds = 0;
    for (; rounds < maxRounds && stableRounds < 2; rounds++) {
      const before = scroller.scrollHeight;
      scroller.scrollTo({ top: scroller.scrollHeight, behavior: 'instant' });
      await sleep(1300);
      stableRounds = scroller.scrollHeight > before ? 0 : stableRounds + 1;
    }
    return { rounds };
  }

  window.__dataGrab = { detect, extract, highlight, clearHighlight, autoScroll };

  // Remove the highlight as soon as the popup closes.
  if (globalThis.chrome?.runtime?.onConnect) {
    chrome.runtime.onConnect.addListener((port) => {
      if (port.name === 'datagrab-popup') port.onDisconnect.addListener(clearHighlight);
    });
  }
})();
