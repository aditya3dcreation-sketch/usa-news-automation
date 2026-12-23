/* One interface for ads and gameplay events; the portal behind it is chosen in config.js.
   rewarded() resolves true only when the player earned the reward. */
const Portal = (() => {
  const kind = CONFIG.portal;
  let ready = false, lastBreak = Date.now(), onPause = () => {}, onResume = () => {};

  const script = src => new Promise((ok, fail) => {
    const s = document.createElement('script');
    s.src = src; s.onload = ok; s.onerror = () => fail(new Error('Could not load ' + src));
    document.head.append(s);
  });
  const guard = fn => { try { if (ready) fn(); } catch (e) { console.warn('Portal SDK:', e); } };
  const adBreak = run => new Promise(resolve => {
    let done = false;
    const end = ok => { if (done) return; done = true; onResume(); resolve(ok); };
    onPause();
    try { run(end); } catch (e) { console.warn('Ad failed:', e); end(false); }
  });

  // ---- CrazyGames SDK v3: https://docs.crazygames.com/sdk/intro/ ----
  const crazy = {
    async init() {
      await script('https://sdk.crazygames.com/crazygames-sdk-v3.js');
      await window.CrazyGames.SDK.init();
    },
    show: type => adBreak(end => window.CrazyGames.SDK.ad.requestAd(type === 'rewarded' ? 'rewarded' : 'midgame', {
      adStarted() {}, adFinished: () => end(true), adError: () => end(false),
    })),
    loaded() { window.CrazyGames.SDK.game.loadingStop(); },
    start() { window.CrazyGames.SDK.game.gameplayStart(); },
    stop() { window.CrazyGames.SDK.game.gameplayStop(); },
  };

  // ---- Playgama Bridge v2: put dist/playgama-bridge.js from the npm package @playgama/bridge,
  //      and playgama-bridge-config.json, next to index.html ----
  const playgama = {
    async init() { await script('playgama-bridge.js'); await window.bridge.initialize(); },
    show: type => adBreak(end => {
      const ads = window.bridge.advertisement, rewarded = type === 'rewarded';
      if (!(rewarded ? ads.isRewardedSupported : ads.isInterstitialSupported)) return end(false);
      const event = rewarded ? 'rewarded_state_changed' : 'interstitial_state_changed';
      let earned = false;
      const listen = state => {
        if (state === 'rewarded') earned = true;
        if (state === 'closed' || state === 'failed') { ads.off(event, listen); end(rewarded ? earned : state === 'closed'); }
      };
      ads.on(event, listen);
      if (rewarded) ads.showRewarded('continue'); else ads.showInterstitial('next_round');
    }),
    loaded() { window.bridge.platform.sendMessage('game_ready'); },
    start() { window.bridge.platform.sendMessage('gameplay_started'); },
    stop() { window.bridge.platform.sendMessage('gameplay_stopped'); },
  };

  // ---- No portal: a clearly marked stand-in, so that the whole flow can be tried ----
  const none = {
    async init() {}, loaded() {}, start() {}, stop() {},
    show: type => adBreak(end => {
      const box = document.getElementById('testad'), left = document.getElementById('adleft'), skip = document.getElementById('adclose');
      let n = 3;
      const tick = () => {
        left.textContent = n ? `Closes in ${n}` : type === 'rewarded' ? 'Reward earned' : 'Break over';
        skip.disabled = n > 0;
        if (n-- > 0) setTimeout(tick, 1000); else skip.focus();
      };
      skip.onclick = () => { box.close(); end(true); };
      box.oncancel = e => e.preventDefault();
      box.showModal(); tick();
    }),
  };

  const sdk = { crazygames: crazy, playgama }[kind] || none;
  return {
    async init(pause, resume) {
      onPause = pause; onResume = resume;
      try { await sdk.init(); ready = true; } catch (e) { console.warn('Playing without ads.', e); }
      guard(sdk.loaded);
    },
    start: () => guard(sdk.start),
    stop: () => guard(sdk.stop),
    async rewarded() {
      if (!ready) return false;
      const ok = await sdk.show('rewarded');
      if (ok) lastBreak = Date.now(); // no interstitial right after a rewarded ad
      return ok;
    },
    async interstitial() {
      if (!ready || Date.now() - lastBreak < CONFIG.interstitialGapSeconds * 1000) return;
      lastBreak = Date.now();
      await sdk.show('interstitial');
    },
  };
})();
