// Run from the repository root with Node.js. No browser or dependencies required.
const fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib'),assert=require('node:assert/strict');
const web=name=>fs.readFileSync('web/'+name,'utf8');
const env={};
vm.runInNewContext(['route','engine','motion'].map(name=>web('scripts/'+name+'.js')).join('\n')+
  '\nObject.assign(this,{Train,Railway,dot,R})',env);
const {Train,Railway,dot,R}=env;
let buffer;
vm.runInNewContext(web('world/path.js'),{CoasterData(name,str){
  assert.equal(name,'path');
  const raw=zlib.gunzipSync(Buffer.from(str,'base64'));
  buffer=raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length);
}});
const rail=new Railway(buffer);
let rolls=0,flipped=false,peak=0;
const dist=(p,q)=>Math.hypot(...p.map((v,k)=>v-q[k]));
for(let i=0;i<=rail.n;i++){
  const s=i/rail.n*rail.length;
  const {r,t,u,p,time}=rail.pose(s);
  assert(Math.max(Math.abs(dot(r,u)),Math.abs(dot(t,u)),Math.abs(dot(t,r)))<1e-5);
  assert(Math.abs(dot(r,r)-1)<1e-5);
  assert(Math.abs(rail.offset(time)-s)<.01);
  if(!flipped&&u[2]<-.9)rolls++;
  flipped=u[2]<-.9;
  peak=Math.max(peak,p[2]);
}
assert.equal(rolls,2);
const gap=dist(rail.pose(0).p,rail.pose(rail.length).p);
assert(gap<.01);
const errors=R.samples.map(row=>dist(rail.pose(row[5]).p,row));
assert(Math.max(...errors)<.12);
console.log(rail.n+1,'poses,',rolls,'rolls, peak',peak.toFixed(2),'m, loop gap',gap.toFixed(3),'m, maximum map error',Math.max(...errors).toFixed(3),'m');
for(const speed of [null,10,60,180]){
  const lap=new Train(rail);
  lap.target=speed===null?null:speed/3.6;
  const step=1/30;
  lap.toggle();
  let sec=0,max=0;
  while(lap.running&&sec<2200){
    const start=lap.s;
    lap.advance(step);
    assert(lap.s>=start&&lap.s-start<=50.01*step);
    if(sec>10&&sec<11&&speed)assert(Math.abs(lap.speed*3.6-speed)<.01);
    max=Math.max(max,lap.speed*3.6);
    sec+=step;
    if(sec>12&&sec<12+step){
      lap.toggle();const s=lap.s;lap.advance(1);assert.equal(lap.s,s);lap.toggle();
    }
  }
  assert(lap.arrived&&!lap.running&&lap.speed===0);
  lap.toggle();assert(lap.s===0&&lap.running);
  console.log(speed??'auto','lap',sec.toFixed(1),'s, peak',max.toFixed(1),'km/h');
}
