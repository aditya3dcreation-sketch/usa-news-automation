# Chrome Web Store Listing — DataGrab

> Last Updated: 2026-12-06

## Store Listing

**Extension Name**
DataGrab – Export Any List or Table to CSV & Sheets

**Short Description** (≤132)
Export product lists, search results, directories and tables from any webpage to CSV, Excel or Google Sheets in one click.

**Detailed Description**
DataGrab turns lists and tables on any website into a clean spreadsheet in one click. No coding, no copy-pasting row by row.

What you can export:
• Product listings with names, prices, ratings, links and image URLs
• Search results, job listings, real-estate and business directories
• Lead and contact lists, leaderboards, price tables, any HTML table

How it works:
1. Open a page that shows a list or table.
2. Click the DataGrab icon. DataGrab finds the data and highlights it on the page.
3. Not the right data? Use the arrows to switch to another list or table.
4. Turn columns on or off, then click Download CSV or Copy for Sheets and paste into Google Sheets or Excel.

Free plan: up to 50 rows per export and 5 exports per day.
DataGrab Pro: unlimited rows and exports, JSON export, and "Load more rows", which automatically scrolls pages that load more items as you scroll and captures them all.

Privacy: DataGrab only reads a page when you click its icon, and everything stays in your browser. Page content is never uploaded anywhere. The only network request is a license check when you activate Pro.

Support: YOUR-SUPPORT-EMAIL

**Category:** Productivity
**Single Purpose:** Exports lists and tables shown on the current webpage to a spreadsheet file or the clipboard.
**Primary Language:** English

## Graphics & Assets

| Asset | Dimensions | Status | Filename |
|-------|-----------|--------|----------|
| Store Icon | 128×128 PNG | ✅ Ready | icons/icon-128.png |
| Screenshot 1 | 1280×800 | ✅ Ready | store-assets/screenshot-1.png (product page + popup) |
| Screenshot 2 | 1280×800 | ✅ Ready | store-assets/screenshot-2.png (pasted into a spreadsheet) |
| Screenshot 3 | 1280×800 | ✅ Ready | store-assets/screenshot-3.png (directory table → lead list) |
| Small Promo Tile | 440×280 | ✅ Ready | store-assets/promo-tile-440x280.png |

## Permissions Justification

| Permission | Type | Justification |
|------------|------|---------------|
| activeTab | permissions | When the user clicks the DataGrab icon, the extension reads the current page to find the lists and tables the user wants to export. It has no access to any page until the user clicks the icon. |
| scripting | permissions | Runs the data-detection script in the current tab after the icon click, highlights the detected items, and scrolls the page when the user clicks "Load more rows". |
| storage | permissions | Saves the free plan's daily export counter and the user's Pro license key on the device. |
| https://api.lemonsqueezy.com/* | host_permissions | Checks that a Pro license key the user enters is valid with our payment provider. Only the license key is sent, never page content or browsing data. |

## Privacy & Data Use

**Does the extension collect user data?** Yes — website content, processed locally only.

| Data Type | Collected? | Transmitted Off-Device? | Purpose | Shared with Third Parties? |
|-----------|-----------|------------------------|---------|---------------------------|
| Personally identifiable info | No | No | – | No |
| Authentication info | License key only | Yes, to Lemon Squeezy | License validation | Payment processor only |
| Web history | No | No | – | No |
| User activity | No | No | – | No |
| Website content | Yes (current page, on click) | No | Show and export the user's chosen data | No |

- [x] Data is NOT sold to third parties
- [x] Data is NOT used for purposes unrelated to the extension's core functionality
- [x] Data is NOT used for creditworthiness or lending purposes

## Privacy Policy
**URL:** `https://YOUR-SITE/privacy.html` — the landing page in `datagrab-site/` already includes it.

## Distribution
Visibility: Public · Regions: All

## Developer Info
Publisher Name: ______ · Contact Email: ______ · Support: ______

## Pre-publish checklist
- [ ] `lib/config.js`: CHECKOUT_URL, PRODUCT_ID, PRICE_LABEL filled in
- [ ] PRIVACY.md hosted, support email filled in
- [x] 3 screenshots at 1280×800 + promo tile (store-assets/)
- [ ] datagrab-site/site.js: Chrome Web Store link, checkout link, support email
- [ ] ZIP excludes test/, store-assets/, *.md, icons/make_icons.py

## Version History
| Version | Date | Notes |
|---------|------|-------|
| 1.0.0 | 2026-12-06 | First release: auto-detect lists/tables, CSV, copy for Sheets, JSON & auto-scroll (Pro), Lemon Squeezy licensing |
