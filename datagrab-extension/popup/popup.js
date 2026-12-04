import { CONFIG } from '../lib/config.js';
import { toCSV, toTSV, toJSON, fileBaseName, download } from '../lib/export.js';
import { getPlan, activateLicense, deactivateLicense, exportsLeftToday, recordExport } from '../lib/plan.js';

const $ = (id) => document.getElementById(id);
const PREVIEW_ROWS = 8;

const state = {
  tabId: null,
  pro: false,
  sets: [],
  index: 0,
  data: null, // { columns, rows, pageTitle }
  enabled: [], // booleans per column
};

// ---------- helpers ----------

function setStatus(text, isError = false) {
  const el = $('status');
  el.textContent = text;
  el.classList.toggle('error', isError);
  el.hidden = !text;
}

let toastTimer;
function toast(text) {
  const el = $('toast');
  el.textContent = text;
  el.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('show'), 2400);
}

async function runInPage(fn, args = []) {
  const [res] = await chrome.scripting.executeScript({ target: { tabId: state.tabId }, func: fn, args });
  return res?.result;
}

function selectedData() {
  const { columns, rows } = state.data;
  const idx = columns.map((_, i) => i).filter((i) => state.enabled[i]);
  return { columns: idx.map((i) => columns[i]), rows: rows.map((r) => idx.map((i) => r[i])) };
}

// ---------- plan / footer ----------

async function refreshPlan() {
  const plan = await getPlan();
  state.pro = plan.pro;
  document.body.classList.toggle('is-pro', plan.pro);
  $('plan-badge').textContent = plan.pro ? 'Pro' : 'Free';
  $('plan-badge').classList.toggle('pro', plan.pro);
  $('free-box').hidden = plan.pro;
  $('pro-box').hidden = !plan.pro;
  $('pro-email').textContent = plan.email ? `· ${plan.email}` : '';
  $('upgrade').href = CONFIG.CHECKOUT_URL;
  $('upgrade').textContent = `Upgrade to Pro – ${CONFIG.PRICE_LABEL}`;
  if (!plan.pro) {
    const left = await exportsLeftToday();
    $('limit-note').textContent = `Free plan: up to ${CONFIG.FREE_ROWS_PER_EXPORT} rows per export, ${left} of ${CONFIG.FREE_EXPORTS_PER_DAY} exports left today. Pro: unlimited rows & exports, JSON, auto-load more rows.`;
  }
  if (plan.message) toast(plan.message);
  if (state.data) renderRowNote();
}

// ---------- rendering ----------

function renderNav() {
  const set = state.sets[state.index];
  const kind = set.type === 'table' ? 'Table' : 'List';
  $('set-title').textContent = `Data set ${state.index + 1} of ${state.sets.length} · ${kind} · ${set.count} rows`;
  $('set-preview').textContent = set.preview;
  $('prev').disabled = state.sets.length < 2;
  $('next').disabled = state.sets.length < 2;
}

function renderColumns() {
  const box = $('columns');
  box.replaceChildren();
  state.data.columns.forEach((name, i) => {
    const label = document.createElement('label');
    label.className = 'chip';
    label.classList.toggle('off', !state.enabled[i]);
    label.title = name;
    const cb = document.createElement('input');
    cb.type = 'checkbox';
    cb.checked = state.enabled[i];
    cb.addEventListener('change', () => {
      state.enabled[i] = cb.checked;
      label.classList.toggle('off', !cb.checked);
      renderPreview();
    });
    const span = document.createElement('span');
    span.textContent = name;
    label.append(cb, span);
    box.append(label);
  });
}

function renderPreview() {
  const { columns, rows } = selectedData();
  const table = $('preview');
  table.replaceChildren();
  const thead = table.createTHead().insertRow();
  for (const c of columns) {
    const th = document.createElement('th');
    th.textContent = c;
    th.title = c;
    thead.append(th);
  }
  const tbody = table.createTBody();
  for (const r of rows.slice(0, PREVIEW_ROWS)) {
    const tr = tbody.insertRow();
    for (const v of r) {
      const td = tr.insertCell();
      td.textContent = v;
      td.title = v;
    }
  }
  renderRowNote();
  const none = columns.length === 0;
  for (const id of ['csv', 'copy', 'json']) $(id).disabled = none;
}

function renderRowNote() {
  const total = state.data.rows.length;
  let note = `Showing ${Math.min(PREVIEW_ROWS, total)} of ${total} rows.`;
  if (!state.pro && total > CONFIG.FREE_ROWS_PER_EXPORT) {
    note += ` Free plan exports the first ${CONFIG.FREE_ROWS_PER_EXPORT} — upgrade to export all ${total}.`;
  }
  $('row-note').textContent = note;
}

// ---------- page interaction ----------

async function loadSet(index) {
  state.index = index;
  renderNav();
  state.data = await runInPage((i) => window.__dataGrab.extract(i), [index]);
  state.enabled = state.data.columns.map(() => true);
  renderColumns();
  renderPreview();
  runInPage((i) => window.__dataGrab.highlight(i), [index]).catch(() => {});
}

async function scan() {
  const res = await runInPage(() => window.__dataGrab.detect());
  state.sets = res?.candidates || [];
  if (!state.sets.length) {
    $('picker').hidden = true;
    setStatus('No list or table found on this page. Scroll so the data is visible, then open DataGrab again.');
    return;
  }
  setStatus('');
  $('picker').hidden = false;
  await loadSet(res.selectedIndex);
}

// ---------- exports ----------

async function guardExport({ proOnly = false } = {}) {
  if (proOnly && !state.pro) {
    toast('This is a Pro feature.');
    chrome.tabs.create({ url: CONFIG.CHECKOUT_URL });
    return null;
  }
  const data = selectedData();
  if (!state.pro) {
    if ((await exportsLeftToday()) <= 0) {
      toast(`Daily free limit reached (${CONFIG.FREE_EXPORTS_PER_DAY}). Upgrade for unlimited exports.`);
      return null;
    }
    data.rows = data.rows.slice(0, CONFIG.FREE_ROWS_PER_EXPORT);
  }
  return data;
}

async function afterExport(message) {
  if (!state.pro) await recordExport();
  toast(message);
  refreshPlan();
}

$('csv').addEventListener('click', async () => {
  const data = await guardExport();
  if (!data) return;
  download(`${fileBaseName(state.data.pageTitle)}.csv`, toCSV(data.columns, data.rows), 'text/csv;charset=utf-8');
  await afterExport(`Downloaded ${data.rows.length} rows as CSV`);
});

$('copy').addEventListener('click', async () => {
  const data = await guardExport();
  if (!data) return;
  try {
    await navigator.clipboard.writeText(toTSV(data.columns, data.rows));
  } catch {
    toast('Copy failed — try Download CSV instead.');
    return;
  }
  await afterExport(`Copied ${data.rows.length} rows — paste into Google Sheets or Excel`);
});

$('json').addEventListener('click', async () => {
  const data = await guardExport({ proOnly: true });
  if (!data) return;
  download(`${fileBaseName(state.data.pageTitle)}.json`, toJSON(data.columns, data.rows), 'application/json');
  await afterExport(`Downloaded ${data.rows.length} rows as JSON`);
});

$('scroll').addEventListener('click', async () => {
  if (!state.pro) {
    toast('Load more rows is a Pro feature.');
    chrome.tabs.create({ url: CONFIG.CHECKOUT_URL });
    return;
  }
  const btn = $('scroll');
  btn.disabled = true;
  btn.textContent = 'Scrolling page…';
  const before = state.data.rows.length;
  try {
    await runInPage(() => window.__dataGrab.autoScroll(15));
    await scan();
    toast(`Now ${state.data.rows.length} rows (was ${before})`);
  } catch (e) {
    toast(`Could not load more: ${e.message}`);
  } finally {
    btn.disabled = false;
    btn.textContent = 'Load more rows';
  }
});

$('prev').addEventListener('click', () => loadSet((state.index - 1 + state.sets.length) % state.sets.length));
$('next').addEventListener('click', () => loadSet((state.index + 1) % state.sets.length));

// ---------- license ----------

$('license-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn = e.submitter || $('license-form').querySelector('button');
  btn.disabled = true;
  try {
    await activateLicense($('license-key').value);
    $('license-key').value = '';
    toast('Pro activated — thank you!');
    await refreshPlan();
  } catch (err) {
    toast(err.message);
  } finally {
    btn.disabled = false;
  }
});

$('deactivate').addEventListener('click', async () => {
  await deactivateLicense();
  toast('License removed from this browser.');
  await refreshPlan();
});

// ---------- start ----------

async function init() {
  await refreshPlan();
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab?.id) {
    setStatus('No active tab found.', true);
    return;
  }
  state.tabId = tab.id;
  if (tab.url && !/^(https?|file):/i.test(tab.url)) {
    setStatus('DataGrab works on regular websites. Open a page with a list or table and try again.');
    return;
  }
  try {
    await chrome.scripting.executeScript({ target: { tabId: tab.id }, files: ['content/extractor.js'] });
    // Lets the page remove its highlight when this popup closes.
    chrome.tabs.connect(tab.id, { name: 'datagrab-popup' });
    await scan();
  } catch (e) {
    setStatus(/cannot access|cannot be scripted|gallery/i.test(e.message)
      ? 'Chrome does not allow extensions on this page (for example the Chrome Web Store or settings pages).'
      : `Could not read this page: ${e.message}`, true);
  }
}

init();
