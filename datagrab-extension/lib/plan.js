// Free / Pro plan: license activation with Lemon Squeezy and daily usage limits.
import { CONFIG } from './config.js';

const API = 'https://api.lemonsqueezy.com/v1/licenses';
const DAY_MS = 24 * 60 * 60 * 1000;

const today = () => new Date().toISOString().slice(0, 10);

async function callApi(action, params) {
  const res = await fetch(`${API}/${action}`, {
    method: 'POST',
    headers: { Accept: 'application/json', 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams(params),
  });
  let data = {};
  try { data = await res.json(); } catch { /* non-JSON error page */ }
  return { ok: res.ok, data };
}

function productMatches(data) {
  if (CONFIG.PRODUCT_ID == null) return true;
  return Number(data?.meta?.product_id) === Number(CONFIG.PRODUCT_ID);
}

export async function getPlan() {
  const { license } = await chrome.storage.local.get('license');
  if (!license?.key) return { pro: false };

  // Re-check periodically so refunded / cancelled keys stop working.
  if (Date.now() - (license.checkedAt || 0) > CONFIG.REVALIDATE_DAYS * DAY_MS) {
    try {
      const { ok, data } = await callApi('validate', { license_key: license.key, instance_id: license.instanceId });
      if (ok && data.valid && data.license_key?.status === 'active' && productMatches(data)) {
        license.checkedAt = Date.now();
        await chrome.storage.local.set({ license });
      } else if (ok || data.valid === false) {
        await chrome.storage.local.remove('license');
        return { pro: false, message: 'Your Pro license is no longer active.' };
      }
    } catch {
      // Offline: keep Pro working until the next successful check.
    }
  }
  return { pro: true, email: license.email || '' };
}

export async function activateLicense(key) {
  key = key.trim();
  if (!key) throw new Error('Enter your license key.');
  let res;
  try {
    res = await callApi('activate', { license_key: key, instance_name: `DataGrab on ${navigator.platform || 'Chrome'}` });
  } catch {
    throw new Error('Could not reach the license server. Check your internet connection.');
  }
  const { data } = res;
  if (!data.activated) throw new Error(data.error || 'This license key is not valid.');
  if (!productMatches(data)) throw new Error('This key is for a different product.');
  await chrome.storage.local.set({
    license: {
      key,
      instanceId: data.instance?.id,
      email: data.meta?.customer_email || '',
      checkedAt: Date.now(),
    },
  });
}

export async function deactivateLicense() {
  const { license } = await chrome.storage.local.get('license');
  if (license?.key && license.instanceId) {
    try { await callApi('deactivate', { license_key: license.key, instance_id: license.instanceId }); } catch { /* ignore */ }
  }
  await chrome.storage.local.remove('license');
}

export async function exportsLeftToday() {
  const { usage } = await chrome.storage.local.get('usage');
  const used = usage?.day === today() ? usage.count : 0;
  return Math.max(0, CONFIG.FREE_EXPORTS_PER_DAY - used);
}

export async function recordExport() {
  const { usage } = await chrome.storage.local.get('usage');
  const count = usage?.day === today() ? usage.count + 1 : 1;
  await chrome.storage.local.set({ usage: { day: today(), count } });
}
