import numpy as np
V=[];C=[];F=[]
stone=(.68,.63,.525);gold=(1.,.66,.205);green=(.078,.412,.312);blue=(.135,.31,.52);red=(.686,.142,.084);ink=(.084,.202,.224);bronze=(.44,.212,.123)
def face(a,b,c,d,col):
 i=len(V);V.extend([a,b,c,d]);C.extend([col]*4);F.extend([[i,i+1,i+2],[i,i+2,i+3]])
def ring(x,y,z,r,n,warp=0,sub=1):
 az=np.arange(n)*np.pi*2/n+np.pi/n
 p=np.c_[np.cos(az),np.sin(az)]*r/np.cos(np.pi/n)
 u=np.arange(sub)/sub
 return [(x+a,y+b,z+warp*(2*u[j]-1.)**6) for i in range(n) for j,(a,b) in enumerate(p[i]+u[:,None]*(p[(i+1)%n]-p[i]))]
def join(a,b,col):
 for i in range(len(a)):face(a[i-1],a[i],b[i],b[i-1],col)
def pillar(x,y,z,r,h,n,col):
 u=ring(x,y,z+h,r,n)
 join(ring(x,y,z,r,n),u,col);join(u,ring(x,y,z+h,.0001,n),col)
def make(x,y,z):
 main=abs(x)<35; octa=not main and abs(x)<110
 n,r,h,cl,band=(4,10.,7.9,gold,green) if main else (8,6.47,6.2,green,gold) if octa else (36,5.9,5.4,blue,(.314,.13,.19))
 pillar(x,y,z-6.,r*1.19,6.42,n,stone)
 pillar(x,y,z+.42,r*1.09,.5,n,stone)
 pillar(x,y,z+.92,r*.416,h-.8,n,(.281,.091,.052))
 for px,py,pz in ring(x,y,z+.92,r*.786,n if n<10 else 12,sub=5 if main else 1):
  pillar(px,py,pz,.254,h-.86,9,red);pillar(px,py,pz,.335,.32,9,stone)
  pillar(px,py,z+h-1.33,.46,.87,8,ink)
 z+=h
 for j in range(3 if main else 2):
  last=j==(2 if main else 1)
  pillar(x,y,z-.91,r*.866,.91,n,ink)
  pillar(x,y,z-.56,r*.877,.129,n,gold)
  sub=12 if main else 4 if n==8 else 1
  lift=1.14 if main else .63 if n==8 else 0
  def row(s,dz=0):return ring(x,y,z+dz+r*(s*.221+s*s*.615),r*(1.-s),n,lift*(1.-s)**3,sub)
  join(row(0,-.23),row(.01),bronze);join(row(.01),row(.074),band)
  end=.976 if last else .386
  for a,b in zip(np.linspace(.074,end,8)[:-1],np.linspace(.074,end,8)[1:]):join(row(a),row(b),cl)
  if last:
   pillar(x,y,z+r*.792,r*.084,r*.155,10,gold)
   pillar(x,y,z+r*.94,r*.036,r*.097,10,gold)
  else:
   pillar(x,y,z,r*.66,r*.355,n,red)
   z+=r*.39;r*=.827
def refine(v,t,c):
 pts=v.reshape(-1,14,3)[:,:4].mean(1)
 ids=np.where((abs(pts[:,0])<193)&(pts[:,1]>700)&(pts[:,1]<765)&(pts[:,2]>12))[0]
 assert len(ids)==20
 for x,y,z in pts[ids[::4]]:make(float(x),float(y),float(z)+3.)
 keep=~np.isin(t[:,0]//14,ids)
 return np.vstack((v,V)).astype('f'),np.vstack((t[keep],np.array(F)+len(v))).astype('i4'),np.vstack((c,C)).astype('f')
