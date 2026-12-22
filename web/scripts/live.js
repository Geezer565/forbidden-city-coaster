'use strict';
const $=id=>document.getElementById(id);
const symbols={
  play:'M6 4L20 12L6 20Z', pause:'M5 4H10V20H5ZM14 4H19V20H14Z',
  back:'M15 4L7 12L15 20', close:'M5 5L19 19M5 19L19 5',
  mute:'M2 9H6L12 4V20L6 15H2ZM16 9L22 15M22 9L16 15',
  sound:'M2 9H6L12 4V20L6 15H2ZM16 8Q20 12 16 16M19 5Q26 12 19 19',
  hide:'M2 12Q12 -4 22 12Q12 28 2 12ZM4 3L20 21',
  full:'M3 9V3H9M15 3H21V9M3 15V21H9M15 21H21V15',
  aim:'M12 1V6M12 18V23M1 12H6M18 12H23M20 12A8 8 0 1 1 4 12A8 8 0 0 1 20 12M11 12H13',
  tune:'M2 8H7M11 8H22M2 16H13M17 16H22M7 8A2 2 0 1 1 11 8A2 2 0 1 1 7 8M13 16A2 2 0 1 1 17 16A2 2 0 1 1 13 16',
  map:'M2 5L9 2L15 5L22 2V19L15 22L9 19L2 22ZM9 2V19M15 5V22'
};
function setIcon(el,key){
  if(el.dataset.shown===key)return;
  el.dataset.shown=key;
  el.innerHTML='<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" fill="'+(['play','pause'].includes(key)?'currentColor':'none')+'"><path d="'+symbols[key]+'"/></svg>';
}
document.querySelectorAll('[data-i]').forEach(el=>setIcon(el,el.dataset.i));

function run(city) {
  const rail=city.railway,train=new Train(rail),canvas=city.canvas;
  const controls=$('controls'),atlas=$('atlas'),panel=$('panel'),seek=$('seek'),target=$('target');
  const keys=new Set(),pointers=new Map();
  const level=-.103;
  let yaw=0,pitch=level,zoom=1,dirty=true,last=0,clock=0,locked=false,timeout,notice;
  let resume=false,scrubbing=false,oldRun=false;
  const stops=R.marks.slice(5).map(([time,text],i)=>({s:rail.offset(time-R.lead),name:i?text:'午门站'}));
  const trackIndex=()=>stops.findLastIndex(mark=>mark.s<=train.s+.001);
  const sound=new RideSound();
  function syncAudio(){
    sound.sync(train,()=>{updateSound();message('当前浏览器无法播放音轨')});
  }
  function updateSound(){
    setIcon($('sound').firstElementChild,sound.enabled?'sound':'mute');
    $('sound').setAttribute('aria-pressed',String(sound.enabled));
  }
  $('sound').onclick=()=>{sound.enabled=!sound.enabled;updateSound();syncAudio()};
  updateSound();
  function message(text){
    $('hint').hidden=false;
    $('hint').textContent=text;
    clearTimeout(notice);
    notice=setTimeout(()=>$('hint').hidden=true,2200);
  }
  function wake(){
    clearTimeout(timeout);
    if(!locked&&controls.classList.contains('idle'))dirty=true;
    controls.classList.toggle('idle',locked);
    if(!locked && train.running && !scrubbing && panel.hidden)
      timeout=setTimeout(()=>controls.classList.add('idle'),3900);
  }
  function toggleHUD(){
    locked=!controls.classList.contains('idle');
    if(locked)panelOpen(false);
    wake();
  }
  $('hide').onclick=()=>{toggleHUD();canvas.focus()};
  $('full').hidden=!document.fullscreenEnabled;
  $('full').onclick=async()=>{
    try{
      if(document.fullscreenElement)await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    }catch{message('当前浏览器未开放全屏')}
  };
  function reset(){
    yaw=0;pitch=level;zoom=1;dirty=true;
  }
  $('center').onclick=reset;
  function seekTo(s,forward=true){
    train.seek(s);
    if(forward)reset();
    dirty=true;
    if(!scrubbing)syncAudio();
    wake();
  }
  function toggle(){
    if(scrubbing||atlas.open)return;
    if(train.arrived)reset();
    if(!panel.hidden)panelOpen(false);
    train.toggle();
    last=performance.now();
    $('hint').hidden=true;
    dirty=true;syncAudio();wake();
  }
  $('drive').onclick=toggle;
  seek.max=rail.length;
  seek.onpointerdown=()=>{
    scrubbing=true;oldRun=train.running;
    train.running=false;syncAudio();wake();
  };
  function releaseSeek(){
    if(!scrubbing)return;
    scrubbing=false;train.running=oldRun&&!train.arrived;
    last=performance.now();dirty=true;syncAudio();wake();
  }
  window.addEventListener('pointerup',releaseSeek);
  window.addEventListener('pointercancel',releaseSeek);
  seek.oninput=()=>seekTo(+seek.value,false);
  seek.onchange=releaseSeek;
  function panelOpen(open){
    panel.hidden=!open;
    $('adjust').setAttribute('aria-expanded',String(open));
    wake();
  }
  $('adjust').onclick=()=>panelOpen(panel.hidden);
  function rangeFill(el){
    el.style.setProperty('--percent',100*(el.value-el.min)/(el.max-el.min)+'%');
  }
  function setSpeed(manual){
    const changing=(train.target===null)===manual;
    train.target=manual?+target.value/3.6:null;
    if(!train.running&&train.launch===4&&!train.arrived)train.velocity=train.target??train.frame.speed;
    if(changing)syncAudio();
    $('auto').setAttribute('aria-pressed',String(!manual));
    $('value').textContent=target.value+' km/h';
    $('adjust').lastElementChild.textContent=manual?target.value+' km/h':'调速';
    $('adjust').setAttribute('aria-label',manual?'调速，目标 '+target.value+' 公里每小时':'调速，随轨变速');
    rangeFill(target);dirty=true;
  }
  $('auto').onclick=()=>setSpeed(false);
  target.oninput=()=>setSpeed(true);
  for(const b of panel.querySelectorAll('[data-speed]'))b.onclick=()=>{
    target.value=b.dataset.speed;setSpeed(true);
  };
  setSpeed(false);
  // Both the car pin and the route use the palace's local metre grid.
  $('buildings').setAttribute('d',R.buildings);
  for(const el of [$('route'),$('done')])el.setAttribute('d',R.line);
  function choose(s){
    seekTo(s);
    atlas.close();
  }
  for(const {s,name} of stops){
    const button=document.createElement('button');
    button.textContent=name;
    const km=document.createElement('small');
    km.textContent=(s/1000).toFixed(2)+' km';
    button.append(km);button.onclick=()=>choose(s);$('stations').append(button);
    const tick=document.createElement('i');
    tick.style.left=100*s/rail.length+'%';$('ticks').append(tick);
  }
  $('plan').onclick=e=>{
    const p=new DOMPoint(e.clientX,e.clientY).matrixTransform($('plan').getScreenCTM().inverse());
    let best=Infinity,dist=0;
    for(const [x,y,,,,s] of R.samples){
      const d=(464+x-p.x)**2+(576-y-p.y)**2;
      if(d<best){best=d;dist=s}
    }
    choose(dist);
  };
  $('map').onclick=()=>{
    if(atlas.open||scrubbing)return;
    resume=train.running;train.running=false;dirty=true;syncAudio();
    panelOpen(false);keys.clear();
    const [x,y]=train.frame.p;
    $('pin').setAttribute('cx',464+x);$('pin').setAttribute('cy',576-y);
    $('done').setAttribute('stroke-dasharray',100*train.s/rail.length+' 100');
    const index=trackIndex();
    Array.from($('stations').children).forEach((b,i)=>b.classList.toggle('active',i===index));
    atlas.showModal();
    $('stations').children[index].scrollIntoView({block:'center'});
  };
  $('close').onclick=()=>atlas.close();
  atlas.onclose=()=>{
    train.running=resume&&!train.arrived;
    dirty=true;last=performance.now();syncAudio();wake();
  };
  // Yaw and pitch stay in the moving seat frame, including upside down.
  const spread=()=>{const [a,b]=pointers.values();return Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))};
  let moved=false,downTime=0,lastTap=-1000;
  canvas.onpointerdown=e=>{
    if(e.button!==0)return;
    panelOpen(false);
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    moved=pointers.size>1;downTime=performance.now();
  };
  canvas.onpointermove=e=>{
    const p=pointers.get(e.pointerId);
    if(!p){if(e.pointerType==='mouse')wake();return}
    const before=pointers.size===2?spread():1;
    const dx=e.clientX-p.x,dy=e.clientY-p.y;
    if(!moved && Math.abs(dx)+Math.abs(dy)<3)return;
    p.x=e.clientX;p.y=e.clientY;moved=true;
    if(pointers.size===2)zoom=limit(zoom*spread()/before,.7,2.8);
    else{
      const sensitivity=3.25/Math.max(440,Math.min(innerWidth,innerHeight*1.4))/zoom;
      yaw+=dx*sensitivity;pitch=limit(pitch-dy*sensitivity,-1.518,1.518);
    }
    $('hint').hidden=true;
    dirty=true;
  };
  canvas.onpointerup=e=>{
    if(!pointers.delete(e.pointerId))return;
    const now=performance.now();
    if(!moved && now-downTime<380){
      if(now-lastTap<330){reset();lastTap=-1000}
      else lastTap=now;
      locked=false;wake();
    }
  };
  canvas.onlostpointercapture=canvas.onpointercancel=e=>pointers.delete(e.pointerId);
  canvas.onwheel=e=>{
    e.preventDefault();
    zoom=limit(zoom*Math.exp(-e.deltaY*.0011),.7,2.8);
    dirty=true;
  };
  const arrows=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','KeyW','KeyA','KeyS','KeyD'];
  window.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey)return;
    if(atlas.open){if(e.code==='KeyG')atlas.close();return}
    if(e.target.tagName==='INPUT'&&e.target.matches(':focus-visible')&&e.code.startsWith('Arrow'))return;
    if(arrows.includes(e.code)){e.preventDefault();keys.add(e.code);return}
    const action={Space:toggle,KeyR:reset,KeyG:()=>$('map').click(),KeyH:toggleHUD,
      KeyM:()=>$('sound').click(),KeyF:()=>$('full').click(),Escape:()=>{locked=false;panelOpen(false)}}[e.code];
    if(action&&!e.repeat){e.preventDefault();action();if(e.code!=='KeyH')wake()}
  });
  window.addEventListener('keyup',e=>keys.delete(e.code));
  window.addEventListener('blur',()=>keys.clear());
  window.addEventListener('resize',()=>dirty=true);
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden){
      resume=false;oldRun=false;
      if(train.running)toggle();
    }
    last=performance.now();dirty=true;
  });
  controls.onpointermove=wake;
  controls.addEventListener('pointerup',e=>{if(e.target.tagName==='INPUT')e.target.blur()});
  controls.addEventListener('focusin',()=>{locked=false;wake()});
  function ui(){
    const pos=trackIndex();
    $('speed').textContent=Math.round(train.speed*3.6);
    $('distance').textContent=(train.s/1000).toFixed(2);
    $('status').textContent='实时试乘 · '+(train.running?'行驶中':train.arrived?'已到站':train.s===0?'候车':'暂停');
    $('location').textContent=train.arrived?'午门站':stops[pos].name;
    $('drive').lastElementChild.textContent=train.running?'暂停':train.arrived?'再乘':train.s===0?'发车':'继续';
    setIcon($('drive').firstElementChild,train.running?'pause':'play');
    if(!scrubbing)seek.value=train.s;
    rangeFill(seek);
  }
  function frame(now){
    const dt=limit((now-last)/1000,0,.5);
    last=now;
    if(keys.size){
      const held=(a,b)=>Number(keys.has('Arrow'+a)||keys.has('Key'+b));
      yaw+=(held('Right','D')-held('Left','A'))*dt*1.88/zoom;
      pitch=limit(pitch+(held('Up','W')-held('Down','S'))*dt*1.5/zoom,-1.518,1.518);
      dirty=true;
    }
    if(train.running){
      train.advance(dt);sound.update(train);clock+=dt;dirty=true;
      if(train.arrived){locked=false;syncAudio();wake()}
    }
    if(dirty){
      city.draw(train.frame,yaw,pitch,zoom,clock);
      if(!controls.classList.contains('idle'))ui();
      dirty=false;
    }
    requestAnimationFrame(frame);
  }
  const params=new URLSearchParams(location.hash.slice(1));
  const start=params.has('s')?Number(params.get('s')):rail.offset(Number(params.get('t'))-R.lead);
  if(Number.isFinite(start)&&start>0)seekTo(start);
  if(+params.get('kmh')>=5&&+params.get('kmh')<=180){
    target.value=params.get('kmh');setSpeed(true);
  }
  city.draw(train.frame,yaw,pitch,zoom,0);
  ui();controls.hidden=false;$('loading').hidden=true;dirty=false;
  requestAnimationFrame(frame);
}
function failure(error){
  $('loading').hidden=false;$('controls').hidden=true;
  $('label').textContent=error.message+'。请刷新，或在开启硬件加速的新版浏览器中打开。';
  $('retry').hidden=false;$('retry').onclick=()=>location.reload();
}
(async()=>{
  try{
    $('world').addEventListener('webglcontextlost',()=>failure(Error('三维画面已中断')));
    const city=new City($('world'));
    await city.load(pc=>{
      $('fill').style.width=pc+'%';
      $('label').textContent=pc>=92?'正在计算光影':'正在载入三维宫城 · '+pc+'%';
    });
    run(city);
  }catch(e){failure(e)}
})();
