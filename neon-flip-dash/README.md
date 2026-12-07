# Neon Flip Dash — HTML5 game (CrazyGames ready)

Ek original neon / synthwave endless-runner game. Player gravity flip karke (floor ↔ ceiling)
spikes, blocks aur saws se bachta hai, coins collect karta hai aur skins unlock karta hai.

- **Single file**: `index.html` (koi image/sound file nahi — graphics canvas pe, sound Web Audio se banta hai). Size ~40 KB.
- **Controls**: Tap / Click / Space / ↑ = gravity flip · P / Esc = pause
- **Desktop + Mobile** (mobile pe landscape; portrait me "rotate device" screen aata hai)
- **Features**: increasing speed, 6 obstacle patterns, shield + magnet power-ups, 8 skins shop,
  best score + coins save, synth music + SFX, mute button, screen shake / particles.

## CrazyGames SDK v3 integration (already done)
| Feature | Kahan |
|---|---|
| `loadingStart / loadingStop` | game boot |
| `gameplayStart / gameplayStop` | run start, pause, game over, menu |
| `happytime()` | new high score |
| **Midgame ad** | Retry dabane par (SDK khud frequency limit karta hai) |
| **Rewarded ad** | Revive, 2x Coins, Shop me "+60 coins" |
| `SDK.data` | save data (localStorage fallback) |
| Audio mute during ads + `muteAudio` setting | ✅ |

SDK ke bina (local test) bhi game chalta hai.

## Local test
`index.html` browser me open karein. CrazyGames SDK ke saath test karne ke liye local server chalayein:
`python3 -m http.server 8000` → `http://localhost:8000/?useLocalSdk=true`

## CrazyGames par upload kaise karein
1. https://developer.crazygames.com par account banayein (Developer portal).
2. **Upload new game** → engine: **HTML5**.
3. `neon-flip-dash.zip` upload karein (zip ke root me `index.html` hai).
4. Covers: `covers/` folder ki images (1920x1080, 800x1200, 800x800).
5. Orientation: **Landscape**, Mobile: **Yes**, controls description ke liye upar wale controls likhein.
6. QA tool me ads + gameplay events check karein, phir submit. Pehle "Basic Launch" hota hai, achhe
   stats (playtime, retention) par "Full Launch" milta hai — wahan se ad revenue share milta hai.

Tip: description me likhein "One-tap gravity flip runner. Dodge neon spikes & saws, collect coins, unlock skins!"

---

# Playgama version

Playgama ke liye alag build hai jisme **Playgama Bridge SDK** laga hai (CrazyGames SDK ki jagah):

- `neon-flip-dash-playgama.zip` → isi ko Playgama par upload karein (andar `index.html` + `playgama-bridge-config.json`)
- `playgama/` → wahi files unzipped (local test ke liye)

Bridge integration:
| Feature | Code |
|---|---|
| Init | `bridge.initialize()` |
| Loading khatam | `bridge.platform.sendMessage('game_ready')` |
| Gameplay | `gameplay_started` / `gameplay_stopped` messages |
| Interstitial | Retry par `bridge.advertisement.showInterstitial()` (min 60 sec gap) |
| Rewarded | Revive, 2x Coins, +60 coins → `showRewarded()`; reward sirf `rewarded` state aane par |
| Save | `bridge.storage.get/set` |
| Platform pause / audio | `pause_state_changed`, `audio_state_changed` events |

**Game code badalne ke baad** Playgama build dobara banayein:
`python3 build/build-playgama.py`

## Playgama par upload kaise karein
1. https://developer.playgama.com par sign up / login karein.
2. "Add game" → HTML5 → `neon-flip-dash-playgama.zip` upload karein.
3. Title, description, category (Arcade / Casual / Runner), aur `covers/` folder ki images daalein.
4. Orientation: Landscape. Controls: Tap / Click / Space = flip gravity.
5. Playgama ke test/QA preview me ads aur save check karein, phir moderation ke liye submit karein.
6. Submit karte waqt aap aur platforms (Yandex, Poki, etc.) bhi chun sakte hain — Bridge SDK unhe bhi support karta hai.
