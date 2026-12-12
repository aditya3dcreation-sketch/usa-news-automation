# RPM Pixels: channel rules

## Every Short MUST carry the @RPMPixels watermark
- Shorts built with the pixel renderer (`quartz_short/` and any new Short made from it): the watermark is drawn by
  `ui.watermark()`, called at the end of `ui.overlay()`. Never remove that call. Keep the top-right corner
  (base px x>=180, y 6-20) free of other UI so it stays visible.
- Any other video (made elsewhere, edited, re-cut): stamp it before delivery with
  `branding/add_watermark.sh in.mp4 out.mp4` (uses `branding/watermark_1080x1920.png`).
- Before delivering a Short, check one frame and confirm "@RPMPIXELS" is visible top-right.

## Every Short MUST ask viewers to follow
- Every new Short mentions following @RPMPixels in three places:
  1. End card: one extra line after the number reveal, e.g. `NEW MACHINE EVERY DAY. *FOLLOW*` (about 1 s, before the loop returns).
  2. Description / Instagram caption: first line or last line says "New machine every day: follow @RPMPixels".
  3. UPLOAD.md: include a suggested pinned comment ("Tomorrow: <topic>. Follow so you don't miss it.").
- Do not add follow text on top of the top-right watermark area.

## Upload text is always English
- YouTube / Instagram title, description, tags, hashtags and pinned comment are ALWAYS written in English, and when delivering a Short
  the full text is pasted in chat in English, ready to copy (never a Hinglish summary of it). Chat explanations may stay Hinglish.

## Brand assets (`branding/`)
- Avatar `rpm_pixels_avatar_800.png`, banner `rpm_pixels_banner_2560x1440.png`, wide logo `rpm_pixels_logo_wide_1600.png`.
- Regenerate with `python3 branding/make_logo.py` (run from `branding/`).
- Colours: navy `#0c1430`, yellow `#ffd23f`, white, green `#5cff7a`, red `#ff4a5a`; 1px outline `#06070f`.

## Short format
- 1080x1920, 30 fps, rendered at 270x480 and upscaled 4x nearest-neighbour; audio mastered to -14 LUFS.
- Full rebuild of a Short: `quartz_short/build.sh out.mp4`.
