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
