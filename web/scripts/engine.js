'use strict';

// Keep the ride independent of video decoding, frame rate and the film's head turns.
const plus=(a,b,s=1)=>a.map((v,i)=>v+b[i]*s);
const scale=(v,s)=>v.map(x=>x*s);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const unit=a=>scale(a,1/Math.max(1e-8,Math.hypot(...a)));
const limit=(x,a,b)=>Math.max(a,Math.min(b,x));
const rotate=(a,b,t)=>plus(scale(a,Math.cos(t)),b,Math.sin(t));
const rows=(a,b,c,d)=>new Float32Array([a,b,c,d].flatMap((_,i)=>[a[i],b[i],c[i],d[i]]));
class Railway {
  constructor(data) {
    this.arr=new Float32Array(data);
    this.n=this.arr.length/11-1;
    this.length=R.length;
    if (this.n<1000||Math.abs(this.arr[11*this.n+9]-227.3333)>.01) throw Error('轨道数据不完整');
  }
  offset(t) {
    let a=0,b=this.n;
    while (a+1<b) {
      const k=(a+b)>>1;
      if(this.arr[k*11+9]>t)b=k;else a=k;
    }
    const dt=this.arr[b*11+9]-this.arr[a*11+9];
    return this.length*(a+limit((t-this.arr[a*11+9])/dt,0,1))/this.n;
  }
  pose(s) {
    const j=limit(s/this.length,0,1)*this.n, i=Math.min(Math.floor(j),this.n-1), f=j-i;
    const at=k=>this.arr[11*i+k]*(1-f)+this.arr[11*i+11+k]*f;
    const p=[at(0),at(1),at(2)],t=unit([at(6),at(7),at(8)]);
    const u=unit(cross([at(3),at(4),at(5)],t)),r=cross(t,u);
    return {p,r,t,u,time:at(9),speed:at(10)};
  }
}

const loads=new Map();
function loadPart(name) {
  return new Promise((resolve,reject)=>{
    const tag=document.createElement('script');
    loads.set(name,{resolve,reject});
    tag.src='world/'+name+'.js';
    tag.onerror=()=>reject(Error('下载失败 · '+name));
    tag.onload=()=>tag.remove();
    document.head.append(tag);
  });
}
async function CoasterData(name,data) {
  const cb=loads.get(name);
  try {
    const compressed=typeof Uint8Array.fromBase64==='function'?Uint8Array.fromBase64(data):stringBytes(atob(data));
    const stream=new Blob([compressed]).stream().pipeThrough(new DecompressionStream('gzip'));
    cb.resolve(await new Response(stream).arrayBuffer());
  } catch(e) {cb.reject(e);}
  loads.delete(name);
}
function stringBytes(str) {
  const a=new Uint8Array(str.length);
  for(let i=0;i<a.length;i++)a[i]=str.charCodeAt(i);
  return a;
}
function CoasterLight(images) {
  const sky=new Image(),map=new Image();
  sky.src=images.sky;map.src=images.district;
  const cb=loads.get('light');
  Promise.all([sky.decode(), map.decode()]).then(()=>cb.resolve({sky,map}),cb.reject);
  loads.delete('light');
}

class City {
  constructor(canvas) {
    this.canvas=canvas;
    const g=this.gl=canvas.getContext('webgl2',{alpha:false,antialias:true,powerPreference:'high-performance'});
    if(!g || !window.DecompressionStream)throw Error('此浏览器需要支持 WebGL 2 和流式解压');
    this.mobile=matchMedia('(pointer: coarse)').matches;
    this.sun=unit([.86,-.53,.56]);
    const x=unit(cross([0,0,1],this.sun)),y=cross(this.sun,x);
    this.lamp=rows([...scale(x,1/735),0],[...scale(y,1/670),0],[...scale(this.sun,-1/1150),0],[0,0,0,1]);
    this.batches=[];this.pixelLimit=this.mobile?1200000:2370000;
    this.prog=this.program(projectGL,shadeGL);
    this.sky=this.program(backdropGL,skyGL);
    this.depth=this.program(projectGL,'#version 300 es\nprecision highp float;void main(){}');
    this.materials=this.parts=0;
  }
  program(vs,fs) {
    const g=this.gl,prog=g.createProgram();
    for(const [type,src] of [[g.VERTEX_SHADER,vs],[g.FRAGMENT_SHADER,fs]]){
      const shader=g.createShader(type);
      g.shaderSource(shader,src);g.compileShader(shader);
      if(!g.getShaderParameter(shader,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(shader));
      g.attachShader(prog,shader);g.deleteShader(shader);
    }
    g.linkProgram(prog);
    if(!g.getProgramParameter(prog,g.LINK_STATUS))throw Error(g.getProgramInfoLog(prog));
    const p={id:prog};
    for(let i=0;i<g.getProgramParameter(prog,g.ACTIVE_UNIFORMS);i++){
      const key=g.getActiveUniform(prog,i).name;
      p[key]=g.getUniformLocation(prog,key);
    }
    return p;
  }
  upload(buffer) {
    const g=this.gl, header=new DataView(buffer).getUint32(0,true);
    const cells=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,4,header)));
    const data=new Uint16Array(buffer,header+4);
    let vertexSize=0,indexSize=0;
    for(const [nv,ni] of cells){vertexSize+=4*nv;indexSize+=ni;}
    if(data.length!==vertexSize+indexSize)throw Error('模型分块校验失败');
    const vertices=new Uint16Array(vertexSize),faces=new Uint16Array(indexSize);
    const vao=g.createVertexArray();
    g.bindVertexArray(vao);
    const vb=g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER,vb);
    g.enableVertexAttribArray(0);
    g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,g.createBuffer());
    let k=0,vi=0,fi=0;
    for(const [nv,ni,range,kind,x,y,z,x1,y1,z1,step] of cells){
      for(let j=0;j<4;j++){
        let cur=0;
        for(let i=0;i<nv;i++)vertices[vi+4*i+j]=cur+=data[k++];
      }
      let cur=0;
      for(let i=0;i<ni;i++)faces[fi+i]=cur+=data[k++];
      this.batches.push({vao,vb,at:vi*2,offset:fi*2,n:ni,range,kind,
        x:(x+x1)/2,y:(y+y1)/2,z:(z+z1)/2,rx:(x1-x)/2,ry:(y1-y)/2,rz:(z1-z)/2,
        cell:new Float32Array([x,y,z,step])});
      vi+=4*nv;fi+=ni;
    }
    g.bufferData(g.ARRAY_BUFFER,vertices,g.STATIC_DRAW);
    g.bufferData(g.ELEMENT_ARRAY_BUFFER,faces,g.STATIC_DRAW);
    g.bindVertexArray(null);
  }
  texture(i){
    const g=this.gl;
    g.activeTexture(g.TEXTURE0+i);
    const tex=g.createTexture();g.bindTexture(g.TEXTURE_2D,tex);
    return tex;
  }
  async load(show){
    const g=this.gl,T=g.TEXTURE_2D;
    const progress={path:2,track:6,materials:1,gardens:15,palace:48,halls:17,light:3};
    let pc=0;
    const acquire=async name=>{
      const raw=await loadPart(name);
      if(name==='path')this.railway=new Railway(raw);
      else if(name==='materials'){
        this.texture(0);
        g.texImage2D(T,0,g.RGBA,raw.byteLength/4,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(raw));
        g.texParameteri(T,g.TEXTURE_MIN_FILTER,g.NEAREST);
        g.texParameteri(T,g.TEXTURE_MAG_FILTER,g.NEAREST);
      }else if(name==='light'){
        for(const [index,img] of [[1,raw.sky],[2,raw.map]]){
          this.texture(index);g.texImage2D(T,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,img);
          g.generateMipmap(T);g.texParameteri(T,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
        }
      }else this.upload(raw);
      pc+=progress[name];show(pc);
    };
    await Promise.all(Object.keys(progress).map(acquire));
    const pixels=new Uint8Array(256*256);
    for(let i=0;i<pixels.length;i++)pixels[i]=(Math.random()*256)|0;
    this.texture(3);g.texImage2D(T,0,g.R8,256,256,0,g.RED,g.UNSIGNED_BYTE,pixels);
    g.generateMipmap(T);
    const p=this.prog;
    g.useProgram(p.id);g.uniform1i(p.palette,0);g.uniform1i(p.grain,3);g.uniform1i(p.district,2);
    g.uniform1i(p.depthAtlas,4);g.uniform3fv(p.sun,this.sun);
    g.uniformMatrix4fv(p.lamp,false,this.lamp);
    g.useProgram(this.sky.id);g.uniform1i(this.sky.sky,1);g.uniform3fv(this.sky.sun,this.sun);
    await new Promise(resolve=>requestAnimationFrame(resolve));
    this.bake();
    const err=g.getError();
    if(err!==g.NO_ERROR)throw Error('渲染初始化失败 '+err);
    show(100);
  }
  bake(){
    const g=this.gl,T=g.TEXTURE_2D;
    const size=Math.min(this.mobile?2048:4096,g.getParameter(g.MAX_TEXTURE_SIZE));
    const tex=this.texture(4);
    g.texImage2D(T,0,g.DEPTH_COMPONENT24,size,size,0,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null);
    g.texParameteri(T,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(T,g.TEXTURE_MAG_FILTER,g.LINEAR);
    g.texParameteri(T,g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE);
    g.texParameteri(T,g.TEXTURE_COMPARE_FUNC,g.LEQUAL);
    const fb=g.createFramebuffer();
    g.bindFramebuffer(g.FRAMEBUFFER,fb);
    g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,T,tex,0);
    g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
    if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('此设备无法创建光照贴图');
    g.viewport(0,0,size,size);
    g.enable(g.DEPTH_TEST);g.clear(g.DEPTH_BUFFER_BIT);
    g.useProgram(this.depth.id);
    g.uniformMatrix4fv(this.depth.vp,false,this.lamp);
    this.submit(this.depth,this.batches.filter(b=>b.kind!==3 && b.range>=150 && Math.abs(b.x)-b.rx<780 && Math.abs(b.y)-b.ry<780));
    g.bindFramebuffer(g.FRAMEBUFFER,null);g.deleteFramebuffer(fb);
    g.useProgram(this.prog.id);g.uniform2f(this.prog.shadowTexel,1/size,1/size);
  }
  submit(p,list){
    const g=this.gl;
    let current=null,kind=-1;
    for(const b of list){
      if(current!==b.vao){
        g.bindVertexArray(current=b.vao);g.bindBuffer(g.ARRAY_BUFFER,b.vb);
      }
      if(kind!==b.kind)g.uniform1i(p.kind,kind=b.kind);
      g.vertexAttribIPointer(0,4,g.UNSIGNED_SHORT,8,b.at);
      g.uniform4fv(p.cell,b.cell);
      g.drawElements(g.TRIANGLES,b.n,g.UNSIGNED_SHORT,b.offset);
    }
    g.bindVertexArray(null);
  }
  visible(matrix,eye){
    const frustum=[];
    for(let j=0;j<3;j++)for(const sign of [-1,1]){
      const [x,y,z,d]=[0,4,8,12].map(i=>matrix[i+3]+sign*matrix[i+j]);
      frustum.push([x,y,z,d,Math.abs(x),Math.abs(y),Math.abs(z)]);
    }
    const list=[];
    let total=0;
    const rangeScale=this.mobile?.64:.88;
    const indoors=Math.abs(eye[0])<13 && eye[2]<18 &&
      [[-106,-77],[-35,-20],[16,41],[214,233],[253,268],[285,301]].some(([lo,hi])=>eye[1]>lo&&eye[1]<hi);
    // From the platform the walls occlude distant districts.
    const horizon=indoors?190:eye[2]<10&&eye[1]<-485?300:Infinity;
    outside:for(const b of this.batches){
      if(b.kind!==3){
        const x=Math.max(0,Math.abs(b.x-eye[0])-b.rx);
        const y=Math.max(0,Math.abs(b.y-eye[1])-b.ry);
        const z=Math.max(0,Math.abs(b.z-eye[2])-b.rz);
        b.distance=x*x+y*y+z*z;
        if(b.distance>horizon*horizon)continue;
        if(b.kind===4&&b.distance<(240*rangeScale)**2)continue;
        if(indoors && b.distance>115**2 && b.range<800)continue;
        if(b.distance>(b.range*(b.range<800?rangeScale:1))**2)continue;
        for(const f of frustum){
          if(f[0]*b.x+f[1]*b.y+f[2]*b.z+f[3]+f[4]*b.rx+f[5]*b.ry+f[6]*b.rz<-.15)continue outside;
        }
      }else b.distance=-1;
      total+=b.n;
      list.push(b);
    }
    this.triangles=total/3;
    return list.sort((a,b)=>a.distance-b.distance);
  }
  draw(frame,yaw,pitch,zoom,clock) {
    const g=this.gl, canvas=this.canvas;
    const w=canvas.clientWidth,h=canvas.clientHeight;
    const dpr=Math.min(window.devicePixelRatio,Math.sqrt(this.pixelLimit/(w*h)));
    const width=Math.max(1,Math.round(w*dpr)),height=Math.max(1,Math.round(h*dpr));
    if(width!==canvas.width||height!==canvas.height){canvas.width=width;canvas.height=height;}
    const {p,r,t,u}=frame;
    const eye=plus(plus(p,u,1.485),t,-.237);
    const x=rotate(r,t,-yaw),forward=rotate(t,r,yaw);
    const f=rotate(forward,u,pitch),y=rotate(u,forward,-pitch);
    const aspect=width/height;
    const halfX=limit(Math.sqrt(aspect/1.68),.56,1.34)/zoom,halfY=halfX/aspect;
    const split=10,far=3200;
    const row=(dir,m,c=0)=>[...scale(dir,m),-dot(dir,eye)*m+c];
    const view=(a,b)=>rows(row(x,1/halfX),row(y,1/halfY),row(f,(b+a)/(b-a),-2*a*b/(b-a)),row(f,1));
    const model=new Float32Array([...r,0,...t,0,...u,0,...p,1]);
    g.viewport(0,0,width,height);
    g.clear(g.DEPTH_BUFFER_BIT);g.disable(g.DEPTH_TEST);
    g.useProgram(this.sky.id);
    g.uniformMatrix3fv(this.sky.rays,false,new Float32Array([...scale(x,halfX),...scale(y,halfY),...f]));
    g.drawArrays(g.TRIANGLES,0,3);
    g.enable(g.DEPTH_TEST);
    const m=this.prog;
    g.useProgram(m.id);g.uniformMatrix4fv(m.vehicle,false,model);
    g.uniform3fv(m.eye,eye);g.uniform2f(m.view,width,height);g.uniform1f(m.clock,clock);
    // Preserve depth precision from the close handrail to courtyard stones 500 m away.
    const list=this.visible(view(.055,far),eye);
    const near=[],distant=[];
    for(const b of list){
      if(b.kind===3){near.push(b);continue}
      const depth=(b.x-eye[0])*f[0]+(b.y-eye[1])*f[1]+(b.z-eye[2])*f[2];
      const radius=b.rx*Math.abs(f[0])+b.ry*Math.abs(f[1])+b.rz*Math.abs(f[2]);
      if(depth-radius<split+.02)near.push(b);
      if(depth+radius>split-.02)distant.push(b);
    }
    g.depthRange(0,.4);g.uniformMatrix4fv(m.vp,false,view(.055,split));
    this.submit(m,near);
    g.depthRange(.4,1);g.uniformMatrix4fv(m.vp,false,view(split-.001,far));
    this.submit(m,distant);
    g.depthRange(0,1);
  }
}
