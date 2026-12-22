'use strict';

// Keep the V5 mix for the original pace. With a custom speed the film's
// wheel and wind cues would be out of place, so use its score and synthesise them.
class RideSound {
  constructor() {
    this.mix=new Audio();
    this.score=new Audio();
    this.mix.preload=this.score.preload='none';
    this.mix.src='world/sound.m4a';
    this.score.src='world/score.m4a';
    this.score.loop=true;
    this.mix.volume=.62;
    this.score.volume=.53;
    this.enabled=true;
  }
  build(){
    const ctx=this.ctx=new AudioContext();
    const buffer=ctx.createBuffer(1,ctx.sampleRate*3,ctx.sampleRate);
    const noise=buffer.getChannelData(0);
    for(let i=0;i<noise.length;i++)noise[i]=Math.random()*2-1;
    const source=ctx.createBufferSource();
    source.buffer=buffer;source.loop=true;
    function layer(type,q){
      const filter=ctx.createBiquadFilter(),gain=ctx.createGain();
      filter.type=type;filter.Q.value=q;gain.gain.value=0;
      source.connect(filter).connect(gain).connect(ctx.destination);
      return {freq:filter.frequency,gain:gain.gain};
    }
    this.air=layer('lowpass',.66);
    this.rail=layer('bandpass',2.9);
    source.start();
  }
  update(train){
    if(!this.ctx || this.active!==this.score)return;
    const t=this.ctx.currentTime,x=train.speed/50;
    const joint=Math.pow(.5+.5*Math.cos(2*Math.PI*train.s/5.28),6);
    this.air.freq.setTargetAtTime(230+x*1050,t,.15);
    this.air.gain.setTargetAtTime(.37*x*x,t,.14);
    this.rail.freq.setTargetAtTime(68+220*x,t,.06);
    this.rail.gain.setTargetAtTime(Math.sqrt(x)*(.45+.21*joint),t,.03);
  }
  sync(train,onFailure) {
    const next=!this.enabled||!train.running?null:train.target===null?this.mix:this.score;
    const changed=next!==this.active;
    if(changed)this.active?.pause();
    this.active=next;
    if(next!==this.score && this.ctx)this.ctx.suspend().catch(()=>{});
    if(!next)return;
    if(next===this.score){
      try{
        if(!this.ctx&&window.AudioContext)this.build();
        this.ctx?.resume().catch(()=>{});
      }catch{ /* the orchestral track can play alone */ }
      if(train.s===0)this.score.currentTime=0;
    }else{
      const cue=train.launch<4?4.34+train.launch:6.34+train.frame.time;
      if(Math.abs(next.currentTime-cue)>.25)next.currentTime=cue;
    }
    next.play().catch(e=>{
      if(e.name!=='AbortError'&&next===this.active){
        this.enabled=false;this.sync(train);onFailure();
      }
    });
  }
}
