'use strict';

(() => {
  const rooms = [
    ['太和殿', '沿金柱往上看，宝座上方有一座蟠龙藻井。', 8.581, 1.219],
    ['中和殿', '从两侧垂穗宫灯之间，细看五扇座屏的描金纹样。', 5.105, 7.487],
    ['保和殿', '看看三扇浅色屏心外的朱漆边框和顶端金龙。', 15.372, 3.463],
    ['乾清宫', '从正大光明匾向下看，找一找御座两侧的铜鹤和珐琅炉。', -7.464, 5.136],
    ['交泰殿', '向左找自鸣钟，向右看铜壶滴漏，宝盝分列御座两侧。', 7.235, .192],
    ['坤宁宫', '转向西炕看供案和帷帐，低头看祭祀厅的拜毡。', -68.559, .945]
  ];
  const panel = $('orbit'), stage = $('viewer'), cube = $('cube');
  let index = 0, run = false, yaw = 0, pitch = 0, scale = 1, pointer = null;
  const faces = ['', 'rotateY(-90deg)', 'rotateY(180deg)', 'rotateY(90deg)', 'rotateX(-90deg)', 'rotateX(90deg)'];
  for (const dir of faces) {
    const face = document.createElement('img');
    face.draggable = false;
    face.alt = '';
    face.style.transform = dir + ' translateZ(-600px)';
    cube.append(face);
  }
  function distance() {
    return Math.max(stage.clientHeight * .83, stage.clientWidth * .55) * scale;
  }
  function update() {
    const d = distance();
    stage.style.perspective = d + 'px';
    cube.style.transform = 'translateZ(' + d + 'px) rotateX(' + pitch + 'deg) rotateY(' + yaw + 'deg)';
  }
  function reset() {
    [,, yaw, pitch] = rooms[index];
    scale = 1;
    update();
  }
  function show(i) {
    index = (i + rooms.length) % rooms.length;
    $('roomName').textContent = rooms[index][0];
    $('curator').textContent = rooms[index][1];
    [...cube.children].forEach((f,n) => f.src = 'panorama/' + index + '_' + n + '.webp');
    reset();
  }
  function open(i) {
    run = home.hidden && !clip.paused;
    clip.pause();
    home.inert = hud.inert = true;
    panel.hidden = false;
    pointer = null;
    $('resume').textContent = !home.hidden ? '返回首页' : run ? '继续试乘' : '回到车上';
    show(i);
    $('resume').focus({preventScroll: true});
  }
  function close() {
    panel.hidden = true;
    home.inert = hud.inert = false;
    if (run) play();
    wake();
  }
  function zoom(k) {
    scale = Math.min(3.5, Math.max(.72, scale * k));
    update();
  }
  stage.onpointerdown = e => {
    stage.setPointerCapture(e.pointerId);
    pointer = [e.pointerId, e.clientX, e.clientY];
  };
  stage.onpointermove = e => {
    if (!pointer || pointer[0] !== e.pointerId) return;
    const factor = 58 / distance();
    yaw -= (e.clientX - pointer[1]) * factor;
    pitch = Math.min(89.99, Math.max(-89.99, pitch + (e.clientY - pointer[2]) * factor));
    pointer = [e.pointerId, e.clientX, e.clientY];
    update();
  };
  stage.onpointercancel = stage.onpointerup = () => pointer = null;
  stage.onwheel = e => { e.preventDefault(); zoom(Math.exp(-e.deltaY * .0012)); };
  $('less').onclick = () => zoom(1 / 1.28);
  $('more').onclick = () => zoom(1.28);
  $('reset').onclick = reset;
  $('previous').onclick = () => show(index - 1);
  $('next').onclick = () => show(index + 1);
  $('explore').onclick = () => open(0);
  $('peek').onclick = () => { if (!$('peek').hidden) open(Number($('peek').dataset.room)); };
  $('resume').onclick = close;
  window.addEventListener('resize', () => { if (!panel.hidden) update(); });
  document.addEventListener('keydown', e => {
    if (panel.hidden) return;
    if (e.code === 'Escape') close();
    if (e.code === 'ArrowLeft') show(index - 1);
    if (e.code === 'ArrowRight') show(index + 1);
  });
})();

