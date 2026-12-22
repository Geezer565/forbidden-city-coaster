from blocks import *
from PIL import Image,ImageDraw
from math import *
import grove
rng=np.random.default_rng(3103)
S=4096
# orthographic ground and land use. y grows north in raster memory
map0=Image.new('RGB',(S,S),(102,103,85));ink=ImageDraw.Draw(map0)
mask=Image.new('L',(S,S),1);occ=ImageDraw.Draw(mask)
def pts(a):return list(map(tuple,(a+S/2).astype(int)))
def tag(r):return {c.get('k'):c.get('v') for c in r.findall('tag')}
def hill(x,y):
 ht=42.*np.exp(-((x-1.)/131)**2-((y-753.)/78)**2)+6.*np.exp(-((x-2.)/29)**2-((y-754.)/32)**2)
 ht+=12.*np.exp(-((np.abs(x)-127.)/61)**2-((y-718.)/57)**2)
 ht+=32*np.exp(-((x+850.)/85)**2-((y-772.)/147)**2)
 return ht-0.39
for t,a in ways.values():
 if t.get('leisure') in ('park','garden') or t.get('natural') in ('wood','grassland') or t.get('landuse') in ('forest','grass'):
  ink.polygon(pts(a),(79,93,58));occ.polygon(pts(a),2)
for r in root.findall('relation'):
 if tag(r).get('natural')=='water':
  for c in sorted(r.findall('member'),key=lambda c:c.get('role')!='outer'):
   if c.get('ref') not in ways:continue
   water=c.get('role')=='outer';a=ways[c.get('ref')][1]
   ink.polygon(pts(a),(53,88,101) if water else (72,91,58));occ.polygon(pts(a),0 if water else 2)
roads={'primary':11,'primary_link':7,'secondary':8,'tertiary':7,'cycleway':3,'pedestrian':8,'living_street':5,'residential':5,'service':4,'unclassified':5,'footway':2,'steps':2,'path':2}
for t,a in ways.values():
 typ=t.get('highway')
 if typ not in roads:continue
 width=roads[typ]
 area=t.get('area')=='yes'
 p=pts(a);occ.line(p,0,width+3)
 if area:
  ink.polygon(p,(148,139,120));occ.polygon(p,0)
 else:
  ink.line(p,(152,146,128),width+2)
  if width>3:ink.line(p,(101,105,105) if typ!='pedestrian' else (149,139,125),width)
  if width>=7 and typ!='pedestrian':ink.line(p,(158,153,136),1)
for p in [np.array([[-46,-565],[47,-565],[46,-1120],[-46,-1120]])]:
 ink.polygon(pts(p),(150,142,128));occ.polygon(pts(p),0)
# Imperial halls, walls, Beijing grey-tiled hutong ridgelines.
plans=[]
def add(x,y,w,d,angle,base,top,ht,m=0):
 plans.append([x,y,w,d,angle,base,top,ht,m])
def pav(x,y,z,w,d,high):
 add(x,y,w,d,0,z-3,z+1.,.2,3)
 add(x,y,w*.86,d*.86,0,z+1.,z+high*.48,high*.28,1)
 add(x,y,w*.69,d*.69,0,z+high*.65,z+high*.85,high*.41,1)
 add(x,y,w*.08,d*.08,0,z+high*1.22,z+high*1.34,.5,1)
def outside(x,y):return (np.abs(x)>452.)|(y>554.)|(y< -567.)
for t,a in ways.values():
 if 'building' not in t and 'building:part' not in t and t.get('barrier') not in ('wall','city_wall'):continue
 x,y=a[:-1].mean(0)
 if not outside(x,y) or max(abs(x),abs(y))>1620:continue
 if t.get('building')=='wall' or 'barrier' in t:
  for p,q in zip(a,a[1:]):
   X,Y=(p+q)*.5;l=np.linalg.norm(p-q)
   if l<1.2 or l>460 or not outside(X,Y):continue
   z=hill(X,Y);add(X,Y,l,1.14,atan2(*(q-p)[::-1]),z-1,z+3.7,.45,2)
  continue
 if len(a)<4:continue
 rec=sh.Polygon(a).minimum_rotated_rectangle
 if rec.geom_type!='Polygon':continue
 quad=np.array(rec.exterior.coords)[:4]
 x,y=quad.mean(0);u=quad[1]-quad[0];v=quad[2]-quad[1]
 if np.linalg.norm(u)<np.linalg.norm(v):u,v=v,u
 l=np.linalg.norm(u);d=np.linalg.norm(v)
 if d<1.4 or l>158 or d>83:continue
 z=hill(x,y);ang=atan2(u[1],u[0])
 occ.polygon(pts(quad),0);ink.polygon(pts(quad),(91,79,68))
 if '亭' in t.get('name','') and y>660 and abs(x)<185:
  pav(x,y,z,19 if abs(x)<25 else 12,17 if abs(x)<25 else 11,16 if abs(x)<25 else 10);continue
 if t.get('name') in ['端门','天安门']:
  add(x,y,l,d,ang,z-1,z+12,.24,2);pav(x,y,z+12,68,30,19);continue
 red=bool(t.get('roof:colour') in ('yellow','gold','#eed25d') or t.get('building') in ['gatehouse','temple','palace'] or
          (d>=9 and ((abs(x)<394 and -1123<y< -587) or (abs(x)<197 and y<1034 and y>590))))
 try:ht=float(t['height'].replace('m','')) if 'height' in t else float(t['building:levels'])*3.34
 except:ht=0
 ht=ht or (min(d*.59+1.2,13.) if red else float(rng.uniform(3.1,5.1) if d<14 else rng.choice([6.,8.,13.,16.])))
 flat=d>17 and not red
 add(x,y,l,d,ang,z-1.7,z+min(55,ht),.032 if flat else min(d*.32,9),1 if red else 4 if flat else 0)
# Sparse areas beyond the surveyed streets get secondary grey court roofs & a hazy distant city
vac=np.asarray(mask).copy()
def sample(x,y):return vac[np.clip((y+2048).astype(int),0,4095),np.clip((x+2048).astype(int),0,4095)]
for _ in range(17500):
 x,y=rng.uniform([-1740,-1600],[1740,1780])
 if not outside(x,y) or sample(x,y)!=1 or (x< -470 and x> -1430 and abs(y)<1240) or (abs(x)<489 and y<590):continue
 w,d=rng.uniform([11,5],[23,10])
 if np.min(vac[int(y+2047-d*.5):int(y+2049+d*.5),int(x+2047-w*.5):int(x+2049+w*.5)])==0:continue
 z=hill(x,y)
 add(x,y,w,d,rng.normal()*.033,z-1,z+rng.uniform(3.1,5.9),d*.27)
 vac[int(y+2048-d*.5):int(y+2048+d*.5),int(x+2048-w*.5):int(x+2048+w*.5)]=0
for _ in range(38500):
 x,y=rng.uniform(-5450,5450,2)
 if abs(x)<1510 and -1170<y<1650:continue
 w,d=rng.uniform([11,9],[46,31])
 H=rng.uniform(5.,18.)+(rng.random()**4)*max(0,min(110,(np.hypot(x,y)-2050)*.048))
 add(x,y,w,d,rng.normal()*.075,-2,H,.012,4)
# grid, architecture, foliage
def buildings():
 x,y,w,d,a,b,z,h,typ=np.array(plans).T
 w*=.5;d*=.5;lip=np.where(typ==1,1.45,np.where(typ==4,.13,.48))
 ridge=np.where(h>.5,w-np.minimum(d*.47,w*.66),w*.7)
 H=z+h
 uv=[(-w,-d,b),(w,-d,b),(w,d,b),(-w,d,b),(-w,-d,z),(w,-d,z),(w,d,z),(-w,d,z),(-w-lip,-d-lip,z),(w+lip,-d-lip,z),(w+lip,d+lip,z),(-w-lip,d+lip,z),(-ridge,w*0,H),(ridge,w*0,H)]
 V=np.stack([np.stack([x+np.cos(a)*u-np.sin(a)*v,y+np.sin(a)*u+np.cos(a)*v,k],-1)for u,v,k in uv],1).astype('f')
 F=np.array([[0,1,4],[4,1,5],[1,2,6],[6,5,1],[2,3,7],[7,6,2],[3,0,4],[4,7,3],[8,9,13],[13,12,8],[9,10,13],[10,11,12],[12,13,10],[11,8,12]])
 F=(F+14*np.arange(len(V))[:,None,None]).reshape(-1,3)
 C=np.array([[.406,.383,.355],[.573,.184,.093],[.57,.21,.143],[.62,.59,.53],[.63,.591,.528]],'f')[typ.astype(int)]
 R=np.array([[.357,.367,.375],[.875,.558,.179],[.392,.367,.342],[.665,.651,.61],[.511,.51,.483]],'f')[typ.astype(int)]
 vary=rng.uniform(.73,1.16,len(V))[:,None]
 C*=vary;R*=vary
 col=np.stack([C*.64]*4+[C]*4+[R]*4+[R*1.084]*2,1)
 return V.reshape(-1,3),F.astype('i4'),col.reshape(-1,3)
def landscape():
 u=np.unique(np.r_[np.arange(-5700,5700,90),np.arange(-1120,1120,6)]);x,y=np.meshgrid(u,u)
 n=len(u);z=hill(x,y)
 q=np.arange(x.size).reshape(x.shape)[:-1,:-1];T=np.stack([q,q+1,q+n,q+1,q+n+1,q+n],-1).reshape(-1,3)
 V=np.stack([x,y,z],-1).reshape(-1,3)
 return V.astype('f'),T.astype('i4'),np.full(V.shape,-1,'f')
def forest():
 x,y=rng.uniform([-1540,-1210],[1600,1610],size=(95200,2)).T
 occ=sample(x,y);chance=rng.random(len(x))
 valid=outside(x,y)&(occ>0)&(chance<np.where((occ==2)|((x< -469)&(x> -1390))|((abs(x)<402)&(y< -580)),.72,.22))
 x=x[valid];y=y[valid]
 # street trees at the outside curb of the moat
 for s in (-1,1):
  x=np.r_[x,np.full(174,s*458.5)+rng.normal(0,.8,174),np.linspace(-440,440,133)]
  y=np.r_[y,np.linspace(-546,550,174),np.full(133,560 if s==1 else -571)+rng.normal(0,.85,133)]
 ok=~((abs(x)<51)&(y< -560))&~((abs(y+352)<15)&(abs(x)<474))
 x=x[ok];y=y[ok]
 # Distinct foreground crowns, evergreen groves either side of the old city and courtyard edges.
 x0,y0=rng.uniform([-560,590],[560,1140],size=(26900,2)).T
 keep=(sample(x0,y0)>0)&((sample(x0,y0)==2)|(rng.random(len(x0))<.27))
 x=np.r_[x,x0[keep]];y=np.r_[y,y0[keep]]
 x0,y0=rng.uniform([-1490,-1340],[1490,-587],size=(36600,2)).T
 keep=(sample(x0,y0)>0)&((sample(x0,y0)==2)|(rng.random(len(x0))<.42))&(abs(x0)>58)
 x=np.r_[x,x0[keep]];y=np.r_[y,y0[keep]]
 h=rng.uniform(5.8,15.7,len(x))
 h*=np.where((abs(x)<168)&(y>700)&(y<805),.85,1.)
 print('trees',len(x))
 return grove.trees(np.c_[x,y,hill(x,y)-.33],h)
print('buildings',len(plans))
dest=Path(__file__).resolve().parent/'build'
dest.mkdir(exist_ok=True)
map0.save(dest/'atlas.png')
for label,raw in [('land',landscape),('city',buildings),('wood',forest)]:
 v,t,c=raw()
 if label=="city":
  import pavilions
  v,t,c=pavilions.refine(v,t,c)
 np.savez(dest/(label+'.npz'),v=v,t=t,c=c)
 print(label,v.shape,t.shape)
