// Converts extracted rows into CSV / TSV / JSON and triggers downloads.

// Cells that start with these characters can run as formulas when a CSV is
// opened in Excel or Sheets; prefix them so they stay plain text.
const FORMULA_START = /^[=+@\t\r]|^-(?![\d.,\s]*$)/;
const safeCell = (v) => {
  const s = v == null ? '' : String(v);
  return FORMULA_START.test(s) ? `'${s}` : s;
};

export function toCSV(columns, rows) {
  const esc = (v) => {
    const s = safeCell(v);
    return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  return [columns, ...rows].map((r) => r.map(esc).join(',')).join('\r\n');
}

// Tab-separated text pastes straight into Google Sheets / Excel cells.
export function toTSV(columns, rows) {
  const esc = (v) => safeCell(v).replace(/[\t\r\n]+/g, ' ');
  return [columns, ...rows].map((r) => r.map(esc).join('\t')).join('\n');
}

export function toJSON(columns, rows) {
  return JSON.stringify(rows.map((r) => Object.fromEntries(columns.map((c, i) => [c, r[i] ?? '']))), null, 2);
}

export function fileBaseName(title) {
  const base = (title || 'data').replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-+|-+$/g, '').slice(0, 60) || 'data';
  const d = new Date();
  const stamp = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  return `${base}-${stamp}`;
}

export function download(filename, text, mime) {
  // BOM so Excel opens UTF-8 (Hindi, ₹, emojis) correctly.
  const bom = mime.startsWith('text/csv') ? '﻿' : '';
  const url = URL.createObjectURL(new Blob([bom + text], { type: mime }));
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}
