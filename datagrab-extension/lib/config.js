// ===== Edit these before publishing =====
export const CONFIG = {
  // Lemon Squeezy checkout link for "DataGrab Pro" (create the product first).
  CHECKOUT_URL: 'https://YOUR-STORE.lemonsqueezy.com/buy/YOUR-PRODUCT-ID',
  // Numeric Lemon Squeezy product id. When set, license keys from any other
  // product are rejected. Leave null only while testing.
  PRODUCT_ID: null,
  PRICE_LABEL: '$7/month',

  // Free plan limits
  FREE_ROWS_PER_EXPORT: 50,
  FREE_EXPORTS_PER_DAY: 5,

  // How often a saved license is re-checked with Lemon Squeezy.
  REVALIDATE_DAYS: 3,
};
