/* SDK-ADAPTER-START */
/* ===================== Playgama Bridge wrapper ===================== */
const SDKW = {
  sdk:null, ok:false, env:'none', cache:{},
  async init(){
    try{
      if(window.bridge){
        await window.bridge.initialize();
        const B=window.bridge; this.ok=true; this.env=B.platform.id;
        // load saved data into a sync cache so the rest of the game can read it directly
        try{ const v=await B.storage.get(KEY); if(v!=null) this.cache[KEY]=typeof v==='string'?v:JSON.stringify(v); }catch(e){}
        this.sdk={ data:{
          getItem:k=>this.cache[k]==null?null:this.cache[k],
          setItem:(k,v)=>{ this.cache[k]=v; try{ B.storage.set(k,v).catch(()=>{}); }catch(e){} }
        }};
      }
    }catch(e){ console.warn('Playgama Bridge init failed', e); this.ok=false; }
  },
  msg(m){ if(!this.ok) return; try{ window.bridge.platform.sendMessage(m).catch(()=>{}); }catch(e){} },
  loadingStart(){},
  loadingStop(){ this.msg('game_ready'); },
  gameplayStart(){ if(this.playing) return; this.playing=true; this.msg('gameplay_started'); },
  gameplayStop(){ if(!this.playing) return; this.playing=false; this.msg('gameplay_stopped'); },
  happytime(){},
  // resolves 'ok' | 'error' | 'skipped' | 'nosdk'  (reward is given for 'ok' and 'nosdk')
  ad(type){
    return new Promise(res=>{
      if(!this.ok){ res('nosdk'); return; }
      const B=window.bridge, rewarded=type==='rewarded', A=B.advertisement;
      if(rewarded?!A.isRewardedSupported:!A.isInterstitialSupported){ res(rewarded?'nosdk':'ok'); return; }
      const ev=rewarded?B.EVENT_NAME.REWARDED_STATE_CHANGED:B.EVENT_NAME.INTERSTITIAL_STATE_CHANGED;
      let done=false, gotReward=false, timer=null;
      const fin=r=>{ if(done) return; done=true; clearTimeout(timer); try{ A.off&&A.off(ev,on); }catch(e){}
        G.adPlaying=false; Snd.setAdMute(false); res(r); };
      const on=state=>{
        if(done) return; clearTimeout(timer);
        if(state==='opened'){ G.adPlaying=true; Snd.setAdMute(true); }
        else if(state==='rewarded') gotReward=true;
        else if(state==='closed') fin(rewarded?(gotReward?'ok':'skipped'):'ok');
        else if(state==='failed') fin(rewarded?'error':'ok');
        if(state==='loading') timer=setTimeout(()=>fin(rewarded?'error':'ok'),12000);
      };
      A.on(ev,on);
      // an interstitial can be skipped silently (e.g. too soon after the last one): don't wait forever
      timer=setTimeout(()=>fin(rewarded?'error':'ok'),2500);
      try{ rewarded?A.showRewarded():A.showInterstitial(); }catch(e){ fin(rewarded?'error':'ok'); }
    });
  },
  // platform pause / audio signals
  hooks(){
    if(!this.ok) return;
    const B=window.bridge;
    try{
      if(B.platform.isAudioEnabled===false){ Snd.platformMuted=true; Snd.apply(); }
      B.platform.on(B.EVENT_NAME.AUDIO_STATE_CHANGED,on=>{ Snd.platformMuted=!on; Snd.apply(); });
      B.platform.on(B.EVENT_NAME.PAUSE_STATE_CHANGED,p=>{ if(p) pauseGame(); });
    }catch(e){}
  }
};
/* SDK-ADAPTER-END */
