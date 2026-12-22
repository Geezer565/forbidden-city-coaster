"""Bake the Blender scene into compressed, file:// compatible WebGL cells."""
from pathlib import Path
import sys, gzip, base64, json, math
import numpy as np
from PIL import Image
sys.path[:0]=['modeling','scenery']
from pathway import L, pos, speed, sample, when
from geometry import Parts, cart, runat, vect
from grove import trees

src=Path('build/scene')
out=Path('web/world')
out.mkdir(exist_ok=True,parents=True)
objects,palette,garden=json.loads((src/'scene.json').read_text('utf8'))
keys=list(palette)
rng=np.random.default_rng(37)
def color(kind):
    return keys.index(kind)
def paint_rail(c):
    return np.take([color('御轨 · '+k) for k in ('朱漆','古金','孔雀青','轨钢','乌金','棕皮','浅金','黛蓝')],c)
def encode(name,bin):
    raw=base64.b64encode(gzip.compress(bin,compresslevel=5,mtime=0)).decode('ascii')
    (out/(name+'.js')).write_text("CoasterData('"+name+"','"+raw+"');\n",'ascii')
    print(name,len(bin),'->',len(raw),flush=True)
def write_cell(name,items):
    # Coordinates are quantised relative to each batch. The material is part of
    # the index key so different surfaces can share a position and still shade independently.
    meta=[];chunks=[]
    def emit(v,c,dist,typ):
        xyz=v.reshape(-1,3)
        lo,hi=xyz.min(0),xyz.max(0)
        step=max(1/4096,float(np.max(hi-lo))/65533)
        q=np.empty((len(xyz),4),'<u2')
        q[:,:3]=np.rint((xyz-lo)/step);q[:,3]=c.repeat(3)
        ix,first,f=np.unique(q.view('<u8').ravel(),return_index=True,return_inverse=True)
        if len(ix)>65535:
            k=len(v)//2
            emit(v[:k],c[:k],dist,typ);emit(v[k:],c[k:],dist,typ)
            return
        # Keep original vertex traversal order for small delta values and the GPU vertex cache.
        order=first.argsort()
        rev=np.empty(len(order),'u2');rev[order]=np.arange(len(order))
        verts=q[first[order]]
        indices=rev[f.ravel()]
        meta.append([len(verts),len(indices),dist,typ,*lo.tolist(),*hi.tolist(),step])
        delta=np.diff(verts,axis=0,prepend=np.zeros((1,4),'u2'))
        ids=np.diff(indices,prepend=np.zeros(1,'u2'))
        chunks.extend([delta.T.copy().tobytes(),ids.tobytes()])
    skin=np.array([n.startswith(('琉璃 · 横','琉璃 · 纵','布瓦 ·','青绿琉璃','琉璃 · 东西坡','琉璃 · 南北坡','御道石 ·','檐椽 ·')) for n in keys])
    groups={}
    for v,c,typ,mode in items:
        if not len(c): continue
        centre=v.mean(1)
        if mode==0:
            d=np.sqrt(np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1))
            tier=np.select([d<.21,d<.83,d<2.25],[36,100,278],1150)
            tier[(np.ptp(v,axis=1).max(1)>7)|skin[c]]=1150
        elif mode==65:
            d=np.ptp(v,axis=1).max(1)
            tier=np.select([d<.065,d<.19],[12,24],56)
        else:tier=np.full(len(c),mode)
        tile=14 if mode==65 else 42 if typ==0 else 152
        batch=(np.floor(centre[:,0]/tile).astype('i8')+512)*1024+np.floor(centre[:,1]/tile).astype('i8')+512
        b=batch+tier*2**20
        ix=b.argsort(kind='stable')
        edges=np.r_[0,np.flatnonzero(np.diff(b[ix]))+1,len(b)]
        for a,z in zip(edges[:-1],edges[1:]):
            sel=ix[a:z]
            groups.setdefault((int(b[sel[0]]),int(tier[sel[0]]),typ),[]).append((v[sel],c[sel]))
    for (_,dist,typ),parts in sorted(groups.items()):
        vs,cs=zip(*parts);v=np.concatenate(vs);c=np.concatenate(cs)
        count=math.ceil(len(v)/60000)
        for a,b in zip(np.array_split(v,count),np.array_split(c,count)):
            emit(a,b,dist,typ)
    print(' batches',len(meta),'triangles',sum(m[1]for m in meta)//3,flush=True)
    hdr=json.dumps(meta,separators=(',',':')).encode()
    hdr+=b' '*(-len(hdr)%4)
    encode(name,len(hdr).to_bytes(4,'little')+hdr+b''.join(chunks))

def reduce_mesh(v,t,c,unit):
    if unit:
        p=np.floor((v-v.min(0))/unit).astype('i8')
        ids=p[:,0]+(p[:,1]<<21)+(p[:,2]<<42)
        _,ix,inv=np.unique(ids,return_index=True,return_inverse=True)
        t=inv.ravel()[t]
        keep=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])
        t=t[keep];c=c[keep]
        if len(t)>5000:
            a,b,z=np.sort(t,axis=1).T
            _,idx=np.unique((a*len(ix)+b)*len(ix)+z,return_index=True)
            idx.sort()
            t=t[idx];c=c[idx]
        # Use a centroid, not a rounded grid vertex. Keeps the roof surface smooth.
        count=np.bincount(inv.ravel())
        v=np.array([np.bincount(inv.ravel(),p)/count for p in v.T],dtype='f').T
    return v[t],c
def city():
    shell=[];halls=[];wood=[];rim=[]
    for i,(obj,col,n,lo,hi) in enumerate(objects):
        if i%700==0:print(i,obj,flush=True)
        if ' · 梁架与陈设' in obj and (min(abs(lo[0]),abs(hi[0]))>35 or lo[1]>337):continue
        with np.load(src/f'{i}.npz') as a:v,t,c=[a[k]for k in ('v','t','c')]
        if col.startswith('00 · 城外'):
            if '树冠' in obj:
                # Each tree has 72 faces. Retain whole trees by cluster, denser at the moat.
                pts=v[::46];x=np.abs(pts[:,0]);y=np.abs(pts[:,1])
                near=(x<480)&(y<580)
                keep=(x<1070)&(y<1120)&(near|(rng.random(len(x))<.124))
                mask=np.repeat(keep,72)
                rim.append((v[t[mask]],c[mask],1,650))
            elif '街巷' in obj:
                mask=(abs(v[t[:,0],0])<1660)&(abs(v[t[:,0],1])<1650)
                rim.append((v[t[mask]],c[mask],1,1580))
            else:
                q=v[t[:,0]]
                mask=(abs(q[:,0])<2150)&(abs(q[:,1])<2150)
                u,_=reduce_mesh(v,t[mask],c[mask],11.8)
                rim.append((u,np.zeros(len(u),'u2'),2,2400))
            continue
        centre=(np.array(hi)+lo)*.5
        gap=np.maximum(np.abs(pos[::38]-centre)-(np.array(hi)-lo)*.5,0.)
        d=np.sqrt((gap*gap).sum(1).min())
        inside=col.startswith(('01 ·','殿内陈设')) or '槅扇 · 开启' in obj
        sign='匾额' in obj or '题字' in col
        if inside:
            unit=.046 if n>180000 else .032 if n>10000 else .012
            if '金柱' in obj or '金漆' in obj:unit=.032
            if '扇' in obj and '座屏' not in obj:unit=.04
            limit=65
        elif sign:
            unit=.008 if d<50 else .045
            limit=135
        else:
            unit=.046 if d<14 else .105 if d<40 else .24 if d<85 else .48 if d<155 else .87
            if n>180000:unit=max(unit,.25)
            if '檐' in obj and d<40:unit=max(unit,.055)
            if '角楼' in obj:unit=.24
            if col.startswith('00 ·'):unit=.009 if '灯' in obj else .035
            if n<3000 and d<60:unit*=.35
            if col.startswith(('23 ','24 ','25 ','04 ')):unit=0
            if '品级山' in col:unit=.09
            limit=0
        u,m=reduce_mesh(v,t,c,unit)
        if len(u):
            (halls if inside else shell).append((u,m,0,limit))
    data=np.array(garden)
    v,t,c=trees(data[:,:3],data[:,5])
    colors=c[t].mean(1)
    m=213+(np.clip(colors[:,1]*24-2,0,11)).astype('u2');m[colors[:,0]>colors[:,1]]=138
    wood.append((v[t],m,0,560))
    for n,part in [('palace',shell),('halls',halls),('gardens',wood+rim)]:write_cell(n,part)

def route():
    # 30 cm spacing with original track banking, both inversions and per-sample clock.
    d=np.linspace(0,L,round(L/.3)+1)
    p,r,t,u=runat(d)
    m=np.column_stack((p,r,t,when(d),sample(speed,d))).astype('<f4')
    encode('path',m.tobytes())
    rails=Parts()
    step=np.linspace(0,L,round(L/.78),endpoint=False)
    for k in (-1,1):
        rails.rail(193,step,.477*k,0,.068,8)
        rails.rail(190,step,.42*k,-.138,.059,5)
        rails.rail(191,step,.533*k,-.104,.021,4)
    rails.rail(197,step,0,-.397,.121,7)
    rails.rail(191,step,0,-.526,.022,4)
    v,t,c,_=rails.arrays()
    stock=[(v[t],paint_rail(c),0,475)]
    # A continuous spine carries the skyline silhouette beyond the detailed rails.
    proxy=Parts()
    proxy.rail(197,np.linspace(0,L,round(L/2.7),endpoint=False),0,-.397,.108,4)
    v,t,c,_=proxy.arrays()
    stock.append((v[t],paint_rail(c),4,1280))
    d=np.linspace(0,L,round(L/1.32),endpoint=False)
    p,r,f,u=runat(d)
    b=Parts()
    b.boxes(190,p-u*.156,r*.572,f*.067,u*.046)
    for sg in (-1,1):
        b.boxes(191,p+sg*r*.475-u*.109,r*.103,f*.079,u*.044)
        b.tubes(192,p-u*.158+r*.45*sg,p-u*.404,.045,5,caps=False)
        b.tubes(190,p-u*.407,vect(np.roll(d,-1),sg*.462,0,-.191),.04,5,caps=False)
    v,t,c,_=b.arrays()
    stock.append((v[t],paint_rail(c),0,155))
    v,t,c,_=cart()
    stock.append((v[t],paint_rail(c),3,25))
    write_cell('track',stock)

def materials():
    mats=[]
    for name,rgb in palette.items():
        kind=0
        def has(*words):return any(word in name for word in words)
        if has('鎏金','库金','漆金','金漆','描金','赤金','贴金','金黄','金线','古金','浅金','沥粉浅金','髹金','轨钢','铜器','铜座','青铜','暗金','金箔','侧缘'):kind=1
        if has('丹柱','朱砂红','朱红','朱漆','髹朱','槅扇','檐椽','紫檀','红木','髹金御','沉影','木框'):kind=2
        if has('砖','铺地','石板','御道石','甬道','灰浆','慢道','庭院','垫层','走砖','宫巷'):kind=3
        if has('琉璃','布瓦'):kind=4
        if has('苑林','地被'):kind=5
        if has('灯纱','灯纸','宫灯','暖纱','透光绢','窗纸','绢纸'):kind=6
        if has('水纹'):kind=7
        if has('城垣','宫墙','丹墙','夯土'):kind=8
        if has('白玉','白石','须弥座','石雕','雕龙望柱'):kind=9
        if has('金砖'):kind=10
        if has('御轨 · 朱漆','御轨 · 孔雀青','御轨 · 黛蓝'):kind=11
        mats.append([*rgb,kind])
    assert len(mats)<=256
    encode('materials',np.array(mats,'u1').tobytes())
    Image.open(src/'atlas.png').convert('RGB').resize((2048,2048),Image.Resampling.LANCZOS).save(src/'district.webp',quality=90)
    # Decode the embedded Radiance RGBE sky into an LDR panorama.
    with open(src/'sky.hdr','rb') as stream:
        while stream.readline().strip():pass
        _,height,_,width=stream.readline().split()
        h,w=int(height),int(width)
        a=np.empty((h,4,w),'u1')
        for row in a:
            assert stream.read(4)==bytes([2,2,w>>8,w%256])
            for chan in row:
                x=0
                while x<w:
                    n=stream.read(1)[0]
                    if n>128:
                        n-=128;chan[x:x+n]=stream.read(1)[0]
                    else:chan[x:x+n]=np.frombuffer(stream.read(n),'u1')
                    x+=n
    sky=np.ldexp(a[:,:3].transpose(0,2,1).astype('f'),a[:,3,:,None].astype('i4')-136)
    pixels=((1-np.exp(-sky*[1.56,1.5,1.38]))**.49*255).astype('u1')
    Image.fromarray(pixels).resize((3072,1536),Image.Resampling.LANCZOS).save(src/'sky.webp',quality=94)
    # Inline images for origin-safe WebGL uploads when opened from file://.
    textures={key:'data:image/webp;base64,'+base64.b64encode((src/(key+'.webp')).read_bytes()).decode('ascii') for key in ('sky','district')}
    (out/'light.js').write_text('CoasterLight('+json.dumps(textures)+');\n','ascii')
if __name__=='__main__':
    todo=sys.argv[1:] or ['route','materials','city']
    for part in todo:{'city':city,'materials':materials,'route':route}[part]()
