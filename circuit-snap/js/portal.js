/* One interface for ads, saves and gameplay events; the portal behind it is chosen in config.js.
   rewarded() resolves true only when the player earned the reward. */
const Portal = (() => {
  const kind = CONFIG.portal;
  let ready = false, lastBreak = Date.now(), onBlock = () => {};

  const script = src => new Promise((ok, fail) => {
    const s = document.createElement('script');
    s.src = src; s.onload = ok; s.onerror = () => fail(new Error('Could not load ' + src));
    document.head.append(s);
  });
  const guard = fn => { try { if (ready) fn(); } catch (e) { console.warn('Portal SDK:', e); } };
  const adBreak = run => new Promise(resolve => {
    let done = false;
    const end = ok => { if (done) return; done = true; onBlock('ad', false); resolve(ok); };
    onBlock('ad', true);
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
    event(name) { window.CrazyGames.SDK.game[name === 'started' || name === 'resumed' ? 'gameplayStart' : 'gameplayStop'](); },
  };

  // ---- Playgama Bridge v2. build-playgama.sh adds the SDK, and boot.js initializes it before this file loads. ----
  const playgama = {
    ownPacing: true, // the Bridge decides how often an interstitial may show
    async init() {
      const { bridge } = window, { platform, EVENT_NAME } = bridge;
      if (!bridge.isInitialized) throw new Error('The Bridge is not running');
      onBlock('portal-audio', !platform.isAudioEnabled);
      platform.on(EVENT_NAME.AUDIO_STATE_CHANGED, on => onBlock('portal-audio', !on));
      platform.on(EVENT_NAME.PAUSE_STATE_CHANGED, paused => onBlock('pause', paused));
    },
    canReward: () => window.bridge.advertisement.isRewardedSupported,
    show: type => adBreak(end => {
      const ads = window.bridge.advertisement, rewarded = type === 'rewarded';
      if (!(rewarded ? ads.isRewardedSupported : ads.isInterstitialSupported)) return end(false);
      const event = window.bridge.EVENT_NAME[rewarded ? 'REWARDED_STATE_CHANGED' : 'INTERSTITIAL_STATE_CHANGED'];
      let earned = false, silent = 0;
      const finish = ok => { clearTimeout(silent); ads.off(event, listen); end(ok); };
      const listen = state => {
        clearTimeout(silent);
        if (state === 'rewarded') earned = true;
        if (state === 'closed' || state === 'failed') finish(rewarded ? earned : state === 'closed');
      };
      ads.on(event, listen);
      silent = setTimeout(() => finish(false), 6000); // no answer at all: go on without the ad
      if (rewarded) ads.showRewarded('continue'); else ads.showInterstitial('round_end');
    }),
    loaded() { window.bridge.platform.sendMessage('game_ready'); },
    event(name, data) { window.bridge.platform.sendMessage('level_' + name, data); },
    track(name, data) { window.bridge.analytics.send(name, data); },
    async read(key) {
      const [v] = await window.bridge.storage.get([key]);
      return typeof v === 'string' ? JSON.parse(v) : v;
    },
    write: (key, value) => window.bridge.storage.set([key], [JSON.stringify(value)]),
  };

  // ---- No portal: a clearly marked stand-in, so that the whole flow can be tried ----
  const none = {
    async init() {}, loaded() {}, event() {},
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
    /** block(reason, on) is called whenever an ad or the portal wants the game silent or paused. */
    async init(block) {
      onBlock = block;
      try { await sdk.init(); ready = true; } catch (e) { console.warn('Playing without a portal.', e); }
    },
    /** The first playable screen is visible. */
    loaded: () => guard(sdk.loaded),
    /** name: started, completed, failed, paused or resumed */
    event: (name, world, level) => guard(() => sdk.event(name, { world, level: String(level) })),
    track: (name, data) => guard(() => sdk.track?.(name, data)),
    canReward: () => ready && (sdk.canReward ? sdk.canReward() : true),
    ownPacing: !!sdk.ownPacing,

    // ---- Saves. A portal with its own storage is written less often: see `eachMove`. ----
    eachMove: !sdk.write,
    async read(key) {
      try { return (sdk.read ? ready && await sdk.read(key) : JSON.parse(localStorage.getItem(key))) || {}; } catch { return {}; }
    },
    write(key, value) {
      if (!sdk.write) { try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* blocked storage */ } return; }
      if (ready) Promise.resolve(sdk.write(key, value)).catch(e => console.warn('Not saved.', e));
    },

    async rewarded() {
      if (!ready) return false;
      const ok = await sdk.show('rewarded');
      if (ok) lastBreak = Date.now(); // no interstitial right after a rewarded ad
      return ok;
    },
    async interstitial() {
      if (!ready || (!sdk.ownPacing && Date.now() - lastBreak < CONFIG.interstitialGapSeconds * 1000)) return;
      lastBreak = Date.now();
      await sdk.show('interstitial');
    },
  };
})();
