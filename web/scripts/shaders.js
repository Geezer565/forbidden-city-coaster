'use strict';

// Each cell holds 16-bit local coordinates with an independent scale.
const projectGL = '#version 300 es\n'+`
precision highp float;
precision highp int;
layout(location=0) in uvec4 vertex;
uniform mat4 vp;
uniform mat4 vehicle;
uniform vec4 cell;
uniform int kind;
uniform sampler2D palette;
out vec3 world;
flat out vec3 albedo;
flat out int surface;
void main(){
    vec3 p=vec3(vertex.xyz)*cell.w+cell.xyz;
    if(kind==3) p=(vehicle*vec4(p,1.)).xyz;
    world=p;
    uint m=vertex.w;
    if(kind==1){
        albedo=vec3(m>>11u,(m>>5u)&63u,m&31u)/vec3(31.,63.,31.);
        surface=albedo.y>albedo.x+.024 ? 5:12;
    } else if(kind==2) {
        albedo=vec3(1.); surface=13;
    } else {
        vec4 c=texelFetch(palette,ivec2(int(m),0),0);
        albedo=c.rgb;
        surface=int(c.a*255.+.5);
    }
    gl_Position=vp*vec4(p,1.);
}`;

const backdropGL=`#version 300 es
out vec2 beam;
void main(){
  beam=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
  gl_Position=vec4(beam,1.,1.);
}`;

const skyGL=`#version 300 es
precision highp float;
in vec2 beam;
uniform mat3 rays;
uniform sampler2D sky;
uniform vec3 sun;
out vec4 frag;
void main(){
    vec3 v=normalize(rays*vec3(beam,1.));
    float a=asin(clamp(v.z,-1.,1.));
    vec2 p=vec2(.668+atan(v.y,v.x)/6.2831853,.5-clamp(a*1.18+.039,.005,1.57)/3.14159265);
    vec3 c=texture(sky,p).rgb;
    c=mix(vec3(.808,.837,.875),c,smoothstep(-.007,.18,a));
    float glint=max(dot(v,sun),0.);
    c+=vec3(.27,.194,.103)*pow(glint,25.)+vec3(.67,.49,.25)*pow(glint,420.);
    c*=1.-.07*dot(beam,beam);
    frag=vec4(c,1.);
}`;

const shadeGL=`#version 300 es
precision highp float;
precision highp int;
precision highp sampler2DShadow;
in vec3 world;
flat in vec3 albedo;
flat in int surface;
uniform mat4 lamp;
uniform vec3 sun,eye;
uniform vec2 view,shadowTexel;
uniform sampler2DShadow depthAtlas;
uniform sampler2D district,grain;
uniform float clock;
out vec4 frag;
float seed(vec2 p){return texture(grain,p/256.).r;}
float stone(vec2 p){
    vec2 q=p*vec2(1.56,3.12);
    vec2 fw=clamp(fwidth(q),.001,1.);
    q.x+=.5*mod(floor(q.y),2.);
    vec2 edge=min(fract(q),1.-fract(q));
    vec2 stone=smoothstep(.003-fw*.45,.013+fw*.45,edge);
    float wear=textureLod(grain,(floor(q)+.5)/256.,0.).r;
    return mix(1.,(.83+.22*stone.x*stone.y)*(.9+.17*wear),1.-smoothstep(.09,.53,max(fw.x,fw.y)));
}
float daylight(vec3 pos,vec3 n){
    vec3 uv=(lamp*vec4(pos+n*.096+sun*.07,1.)).xyz*.5+.5;
    if(max(abs(uv.x-.5),abs(uv.y-.5))>.495)return 1.;
    uv.z-=.000031;
    return .25*(texture(depthAtlas,uv+vec3(shadowTexel*vec2(-.7,.1),0.))+
        texture(depthAtlas,uv+vec3(shadowTexel*vec2(.7,-.1),0.))+
        texture(depthAtlas,uv+vec3(shadowTexel*vec2(-.1,-.7),0.))+
        texture(depthAtlas,uv+vec3(shadowTexel*vec2(.1,.7),0.)));
}
void main(){
    vec3 p=world;
    vec3 n=normalize(cross(dFdx(p),dFdy(p)));
    vec3 V=eye-p;
    float d=length(V);
    V/=max(.001,d);
    vec2 side=vec2(p.x+p.y,p.z);
    vec2 uv=abs(n.z)>.64?p.xy:side;
    vec3 c=albedo;
    float r=seed(uv*2.42)*.56+seed(uv*14.)*.32+seed(uv*.39)*.12;
    float spec=.045,gloss=30.,emit=0.;
    if(surface==13){
        if(abs(p.x)<450. && p.y<552. && p.y> -556.)discard;
        c=texture(district,p.xy/4096.+.5).rgb;
        c*=.83+.31*r;
    }else if(surface==1){
        float cut=seed(uv*vec2(34.,57.));
        c*=vec3(1.04,.95,.84)*(.88+.22*cut);
        spec=.63;gloss=21.;
    }else if(surface==2 || surface==11){
        float streak=seed(uv*vec2(48.,.65));
        c*=.83+.195*streak+.106*r;
        spec=surface==11?.34:.18;gloss=42.;
    }else if(surface==3||surface==10){
        c*=stone(uv*(surface==10?.66:1.))*(.873+.224*r);
        if(surface==10){spec=.16;gloss=12.;}
    }else if(surface==4){
        vec2 q=abs(n.y)>abs(n.x)?p.xy:p.yx;
        float fade=1.-smoothstep(.16,.54,fwidth(q.x*4.1));
        float ridge=cos(25.76*q.x);
        c*=vec3(1.18,1.105,.91)*(1.+fade*(.172*ridge+.05*cos(21.*q.y))+.07*(r-.5));
        spec=.315;gloss=26.;
    }else if(surface==5){
        float leaf=seed(vec2(p.x+p.z*.23,p.y+p.z)*3.7);
        c*=vec3(.73,.84,.75)*(.66+.48*r+.37*leaf);
        emit=.08;
    }else if(surface==6){
        c*=vec3(1.05,1.,.91);
        emit=.54;spec=.01;
    }else if(surface==7){
        float wave=seed(p.xy*vec2(.63,5.6)+clock*.33);
        float glint=.13+.6*pow(1.-abs(V.z),2.);
        c=mix(c*vec3(.67,.87,.99),vec3(.62,.759,.82),glint+wave*.1);
        n=normalize(n+vec3((r-.5)*.13,(wave-.5)*.192,0.));
        spec=.68;gloss=81.;
    }else if(surface==8){
        c*=vec3(.97,.83,.79)*(.79+.309*r+.114*seed(uv*.29));
        spec=.012;
    }else if(surface==9){
        c*=.89+.22*r;
    }else if(surface==12 && abs(n.z)<.2 && p.z>1.8 && c.r>.32){
        vec2 grid=fract(side*vec2(.36,.31));
        c*=1.-.35*step(.22,grid.x)*step(grid.x,.78)*step(.2,grid.y)*step(grid.y,.7);
    }else c*=.932+.132*r;
    float shadow=daylight(p,n);
    float facing=max(0.,dot(n,sun));
    float ambient=clamp(.54+.27*n.z,.19,.96);
    float inHall=(1.-smoothstep(19.,38.,abs(p.x)))*(1.-smoothstep(14.,22.,p.z));
    inHall*=(1.-smoothstep(20.,24.,abs(p.y+91.)))+(1.-smoothstep(12.,15.,abs(p.y+28.)))+
       (1.-smoothstep(14.,18.,abs(p.y-30.)))+(1.-smoothstep(14.,17.,abs(p.y-226.)))+
       (1.-smoothstep(9.,12.,abs(p.y-261.)))+(1.-smoothstep(10.,14.,abs(p.y-294.)));
    vec3 bounce=mix(vec3(.295,.369,.459),vec3(.48,.355,.277),inHall);
    vec3 illum=bounce*(.535+.935*ambient)+vec3(1.24,1.073,.78)*shadow*facing;
    float rim=pow(1.-abs(dot(V,n)),3.);
    float lobe=pow(max(0.,dot(normalize(V+sun),n)),gloss);
    float fill=pow(max(0.,dot(n,normalize(vec3(-.7,.24,.9)+V))),gloss*.62);
    vec3 rgb=c*sqrt(illum+emit)+spec*(vec3(1.,.93,.72)*(.09*rim+.9*lobe*shadow+.29*fill));
    if(surface==1)rgb+=c*(.08+.19*fill);
    vec3 haze=mix(vec3(.727,.799,.876),vec3(.987,.883,.746),pow(max(.0,dot(-V,sun)),3.));
    float fog=1.-exp(-pow(max(0.,d-3.)*mix(.00221,.00129,smoothstep(21.,93.,eye.z)),1.48));
    rgb=mix(rgb,haze,fog);
    vec2 f=gl_FragCoord.xy/view-.5;
    rgb=(rgb-.42)*1.086+.423;
    rgb+=vec3(.018,.024,.029)*(1.-smoothstep(.03,.39,rgb.g));
    rgb*=1.026-.265*dot(f,f);
    frag=vec4(rgb,1.);
}`;
