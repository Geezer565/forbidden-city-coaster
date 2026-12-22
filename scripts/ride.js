'use strict';

const $ = id => document.getElementById(id);
const signs = {
  play: 'M6 3L21 12L6 21Z',
  pause: 'M6 4H9V20H6ZM15 4H18V20H15Z',
  map: 'M2 5L9 2L15 5L22 2V19L15 22L9 19L2 22ZM9 2V19M15 5V22',
  back: 'M10 4L2 12L10 20M3 12H22',
  expand: 'M3 9V3H9M15 3H21V9M3 15V21H9M15 21H21V15',
  eye: 'M2 12Q12 -4 22 12Q12 28 2 12ZM4 3L20 21',
  sound: 'M2 9H6L12 4V20L6 15H2ZM16 8Q20 12 16 16M19 5Q26 12 19 19',
  mute: 'M2 9H6L12 4V20L6 15H2ZM16 9L22 15M22 9L16 15',
  replay: 'M4 11A8 8 0 1 1 6 18M4 4V11H11',
  download: 'M12 3V15M7 10L12 15L17 10M4 16V20H20V16',
  share: 'M9 15L15 9M13 6L15 4A4.24 4.24 0 0 1 21 10L17 14Q15 16 12 15M11 18L9 20A4.24 4.24 0 0 1 3 14L7 10Q9 8 12 9'
};
function icon(key) {
  const fill = ['play', 'pause'].includes(key) ? 'currentColor' : 'none';
  return '<svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="' + fill + '"><path d="' + signs[key] + '"/></svg>';
}
document.querySelectorAll('[data-icon]').forEach(el => el.innerHTML = icon(el.dataset.icon));
const pad = v => String(v).padStart(2, '0');
const stamp = t => pad(Math.floor(t / 60)) + ':' + pad(Math.floor(t % 60));
const hud = $('hud'), panel = $('drawer'), home = $('home'), seek = $('seek');
const duration = R.duration, clip = $('a');
seek.max = duration;
let rate = 1, silent = false, restore = false, last = -1, timer, message;
let requestedTime = 0, objectURL;

function say(s, ms = 2400) {
  $('msg').textContent = s;
  $('msg').hidden = false;
  clearTimeout(message);
  message = setTimeout(() => $('msg').hidden = true, ms);
}
function wake() {
  clearTimeout(timer);
  hud.classList.remove('sleep');
  if (!clip.paused && panel.hidden) timer = setTimeout(() => hud.classList.add('sleep'), 3600);
}

// The two SVG maps use the same metric coordinates as the model.
function atlas(small) {
  const width = small ? 19 : 9, radius = small ? 36 : 19;
  return '<svg viewBox="0 0 928 1152" xmlns="http://www.w3.org/2000/svg">' +
    '<rect x="54" y="66" width="820" height="1020" fill="#102828" stroke="#1f5054" stroke-width="55"/>' +
    '<rect x="97" y="107" width="734" height="938" fill="none" stroke="#a4513d" stroke-width="9"/>' +
    '<path fill="#345250" d="' + R.buildings + '"/><g stroke-linejoin="round" fill="none" stroke-width="' + width + '">' +
    '<path d="' + R.line + '" stroke="#ffdc9e"/><path class="progress" d="' + R.line + '" stroke="#ef7453" pathLength="100"/></g>' +
    '<circle class="pin" r="' + radius + '" fill="#c62f1e" stroke="#fffbe5" stroke-width="' + (radius / 3) + '"/></svg>';
}
$('mini').innerHTML = atlas(true);
$('route').innerHTML = atlas(false);
const pins = document.querySelectorAll('.pin'), lines = document.querySelectorAll('.progress');
const list = R.marks.map(([ts, title]) => {
  const el = document.createElement('button');
  el.innerHTML = '<span>' + stamp(ts) + '</span>' + title;
  el.onclick = () => go(ts);
  $('stations').append(el);
  return el;
});

const tours = [
  [[47.7, '太和殿', 'throne'], [63.5, '中和殿', 'middle'], [77, '保和殿', 'banquet'],
   [96.4, '乾清宫', 'inside'], [108.2, '交泰殿', 'clock'], [119, '坤宁宫', 'ritual']],
  [[151.9, '凌空俯冲', 'lift'], [185.3, '西墙翻滚', 'roll'], [228.2, '东路飞降', 'slope'], [235.3, '东墙翻滚', 'east']]
];
function choose(index) {
  $('links').replaceChildren();
  $('links').classList.toggle('fast', index === 1);
  $('palace').setAttribute('aria-pressed', index === 0);
  $('thrill').setAttribute('aria-pressed', index === 1);
  for (const [ts, title, pic] of tours[index]) {
    const el = document.createElement('button');
    el.className = 'chapter';
    el.style.backgroundImage = 'linear-gradient(0deg,#030c10ec,transparent 82%),url("assets/' + pic + '.jpg")';
    el.innerHTML = '<b>' + title + '</b><small>试乘 ↗</small>';
    el.onclick = () => { location.href = 'ride.html#t=' + (pic === 'throne' ? 49.45 : ts); };
    $('links').append(el);
  }
}
$('thrill').onclick = () => choose(1);
$('palace').onclick = () => choose(0);
choose(0);

// The camera is stationary until 26s. A four-second ramp then joins the
// uniform sampled timeline. Return both track time and its first derivative.
function travelClock(t) {
  if (t <= R.launch) return [0, 0];
  if (t >= R.launch + 4) return [t - R.lead, 1];
  const u = (t - R.launch) / 4;
  return [4 * (u ** 3 - .5 * u ** 4), u * u * (3 - 2 * u)];
}
function screenClock(track) {
  if (track >= 2) return track + R.lead;
  let low = R.launch, high = low + 4;
  for (let j = 0; j < 18; j++) {
    const m = (low + high) / 2;
    if (travelClock(m)[0] < track) low = m;
    else high = m;
  }
  return low;
}
const roomsAt = [[18.5,31.7], [34.6,44.9], [48.4,58.5], [67.3,78.2], [79.3,89.0], [90.2,101.4]];
function draw(t) {
  const flight = t < R.boarding, [rideTime, speedScale] = travelClock(t);
  if (flight !== $('gauges').hidden) {
    $('gauges').hidden = $('mini').hidden = flight;
    $('skip').hidden = !flight;
    $('route').classList.toggle('flight', flight);
    if (!flight && home.hidden && panel.hidden) wake();
  }
  const h = roomsAt.findIndex(([a,b]) => a <= rideTime && rideTime < b);
  $('peek').hidden = h < 0;
  $('peek').dataset.room = h;
  let idx = R.marks.length - 1;
  while (idx > 0 && R.marks[idx][0] > t) idx--;
  if (last !== idx) {
    list[last]?.classList.remove('now');
    last = idx;
    list[idx].classList.add('now');
    $('seq').textContent = pad(idx + 1) + ' / ' + R.marks.length;
    $('name').textContent = R.marks[idx][1];
  }
  const j = Math.min(Math.floor(rideTime * 10), R.samples.length - 2);
  const f = Math.min(1, rideTime * 10 - j);
  const [x, y, z, v, , dist] = R.samples[j].map((val, i) => val + f * (R.samples[j + 1][i] - val));
  for (const pin of pins) {
    pin.setAttribute('cx', 464 + x);
    pin.setAttribute('cy', 576 - y);
  }
  for (const line of lines) line.setAttribute('stroke-dasharray', dist / R.length * 100 + ' 101');
  seek.value = t;
  $('speed').textContent = Math.round(v * speedScale);
  $('height').textContent = z.toFixed(1);
  $('time').textContent = stamp(t) + ' / ' + stamp(Math.round(duration));
}

function controls() {
  $('pause').innerHTML = icon(clip.ended ? 'replay' : clip.paused ? 'play' : 'pause');
  $('sound').innerHTML = icon(silent ? 'mute' : 'sound');
  if (!clip.paused) $('continue').hidden = true;
  if (clip.paused || clip.currentTime >= R.boarding || !hud.classList.contains('sleep')) wake();
}
function unavailable() {
  $('missing').hidden = false;
  $('continue').hidden = true;
  wake();
}
function play() {
  clip.play().catch(e => {
    if (e.name === 'NotAllowedError') {
      wake();
      $('continue').hidden = false;
    } else if (e.name !== 'AbortError' && home.hidden) unavailable();
  });
}
function go(t, run = true) {
  requestedTime = Math.max(0, Math.min(t, duration - .05));
  panel.hidden = $('orbit').hidden = true;
  home.inert = hud.inert = false;
  home.hidden = true;
  hud.hidden = false;
  $('msg').hidden = $('missing').hidden = true;
  $('continue').hidden = run;
  clearTimeout(timer);
  hud.classList.toggle('sleep', requestedTime < R.boarding && run);
  clip.muted = silent;
  clip.volume = .8;
  clip.playbackRate = rate;
  clip.classList.add('live');
  draw(requestedTime);
  if (clip.error) return unavailable();
  clip.currentTime = requestedTime;
  if (run) play();
  else clip.pause();
  controls();
}
clip.onpause = clip.onplay = controls;
clip.onerror = () => { if (home.hidden) unavailable(); };
clip.onloadedmetadata = () => {
  if (home.hidden && requestedTime && !clip.currentTime) clip.currentTime = requestedTime;
};
clip.onended = () => { controls(); say('回到午门了，按播放再坐一圈。', 3900); };
clip.ontimeupdate = clip.onseeked = () => {
  if (home.hidden && !clip.error && clip.readyState >= 1) draw(clip.currentTime);
};
function tick() {
  if (!home.hidden || clip.paused) return;
  if (!hud.classList.contains('sleep') && !clip.seeking && clip.readyState >= 2) draw(clip.currentTime);
  requestAnimationFrame(tick);
}
clip.addEventListener('play', tick);

$('skip').onclick = () => go(R.skip, !clip.paused);
$('ride').onclick = () => go(0);

$('pause').onclick = () => { if (clip.paused) play(); else clip.pause(); wake(); };
$('continue').onclick = () => play();
$('back').onclick = () => {
  clip.pause();
  clip.classList.remove('live');
  home.hidden = false;
  hud.hidden = $('msg').hidden = $('missing').hidden = true;
  if (location.hash.startsWith('#t=')) history.replaceState(null, '', location.href.split('#')[0]);
};
$('sound').onclick = () => { silent = !silent; clip.muted = silent; controls(); };
$('hide').onclick = () => hud.classList.add('sleep');
$('expand').onclick = async () => {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if ($('stage').requestFullscreen) await $('stage').requestFullscreen();
    else if (clip.webkitEnterFullscreen) clip.webkitEnterFullscreen();
    else say('当前浏览器不支持全屏');
  } catch { say('当前浏览器不支持全屏'); }
};
for (const b of document.querySelectorAll('[data-rate]')) {
  b.onclick = () => {
    document.querySelector('#rate .on').classList.remove('on');
    b.classList.add('on');
    clip.playbackRate = rate = Number(b.dataset.rate);
    wake();
  };
}
seek.oninput = () => { clip.currentTime = Number(seek.value); draw(clip.currentTime); wake(); };
hud.onpointermove = e => { if (e.pointerType === 'mouse') wake(); };
hud.onfocusin = wake;
hud.onclick = e => {
  if (e.target !== hud) return;
  if (hud.classList.contains('sleep')) wake();
  else $('pause').click();
};

$('map').onclick = $('mini').onclick = $('homeMap').onclick = () => {
  restore = !clip.paused;
  clip.pause();
  panel.hidden = false;
  home.inert = hud.inert = true;
  draw(home.hidden ? clip.currentTime : 0);
  list[last].scrollIntoView({ block: 'center' });
  $('close').focus();
};
function closeMap() {
  panel.hidden = true;
  home.inert = hud.inert = false;
  if (restore) play();
  wake();
}
$('close').onclick = closeMap;
panel.addEventListener('click', e => { if (e.target === panel) closeMap(); });
const svg = $('route').firstElementChild;
svg.onclick = e => {
  let pt = svg.createSVGPoint();
  pt.x = e.clientX;
  pt.y = e.clientY;
  pt = pt.matrixTransform(svg.getScreenCTM().inverse());
  let best = Infinity, t = 0;
  R.samples.forEach(([x, y], i) => {
    const d = (x + 464 - pt.x) ** 2 + (576 - y - pt.y) ** 2;
    if (d < best) { best = d; t = i / 10; }
  });
  go(screenClock(t));
};

// A shared URL opens at the exact time, paused for browsers that block audio.
// Never include a visitor's local filesystem path in the clipboard.
$('share').onclick = async () => {
  const hash = '#t=' + Number(clip.currentTime.toFixed(2));
  const offline = location.protocol === 'file:';
  const link = offline ? hash : location.href.split('#')[0] + hash;
  try {
    await navigator.clipboard.writeText(link);
    say(offline ? '已复制时间点 ' + hash : '已复制 ' + stamp(clip.currentTime) + ' 的播放链接');
  } catch { window.prompt(offline ? '复制时间点' : '复制播放链接', link); }
  wake();
};
function followTime() {
  const matched = /^#t=(\d+(?:\.\d+)?)$/.exec(location.hash);
  if (matched && Number(matched[1]) < duration) go(Number(matched[1]), false);
}
window.addEventListener('hashchange', followTime);

// An offline installation can also play a separately downloaded MP4.
$('download').href = $('film').href;
$('local').onclick = () => $('file').click();
$('file').onchange = () => {
  const f = $('file').files[0];
  if (!f) return;
  if (objectURL) URL.revokeObjectURL(objectURL);
  objectURL = URL.createObjectURL(f);
  clip.src = objectURL;
  clip.load();
  $('file').value = '';
  go(requestedTime);
};
document.addEventListener('keydown', e => {
  if (!$('orbit').hidden) return;
  if (!panel.hidden) { if (e.key === 'Escape') closeMap(); return; }
  if (!home.hidden || e.ctrlKey || e.altKey || e.metaKey) return;
  const actions = { Space: 'pause', KeyF: 'expand', KeyM: 'sound', KeyH: 'hide', KeyG: 'map', KeyV: 'peek' };
  if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') {
    e.preventDefault();
    clip.currentTime = Math.max(0, Math.min(duration, clip.currentTime + (e.code === 'ArrowLeft' ? -5 : 5)));
    wake();
  } else if (actions[e.code]) {
    e.preventDefault();
    if (e.code === 'KeyH' && hud.classList.contains('sleep')) wake();
    else $(actions[e.code]).click();
  }
});
draw(0);
controls();
followTime();
