// ===== Edit these 4 values =====
const SITE = {
  chrome: 'https://chromewebstore.google.com/detail/YOUR-EXTENSION-ID', // after the store approves you
  checkout: 'https://YOUR-STORE.lemonsqueezy.com/buy/YOUR-PRODUCT-ID',
  email: 'support@example.com',
  price: '$7',
};

document.querySelectorAll('[data-link]').forEach((a) => {
  const key = a.dataset.link;
  a.href = key === 'email' ? `mailto:${SITE.email}` : SITE[key];
  if (key !== 'email') { a.target = '_blank'; a.rel = 'noopener'; }
});
document.querySelectorAll('[data-text]').forEach((el) => { el.textContent = SITE[el.dataset.text]; });
