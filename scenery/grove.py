"""Low-altitude skyline / high-altitude garden canopy, in metres and sRGB."""
import numpy as np

def _topology():
    # Tapered triangular stem; four interlocking swept leaf clusters.
    faces=[(2,1,0),(3,4,5)]
    for j in range(3):
        k=(j+1)%3
        faces.extend(((j,k,j+3),(j+3,k,k+3)))
    for start in range(6,46,10):
        for j in range(4):
            a,b=start+j,start+(j+1)%4
            faces.extend(((start+8,b,a),(a,b,a+4),(b,b+4,a+4),(a+4,b+4,start+9)))
    return np.asarray(faces,dtype=np.int32)

_TRIS=_topology()

def trees(xyz, heights, seed=73):
    """Generate independent 72-triangle trees. Normal orientation is outward.
    Each returned colour belongs to the corresponding vertex, not the face.
    """
    rng=np.random.default_rng(seed)
    base=np.asarray(xyz,dtype='f').reshape(-1,3)
    n=len(base)
    h=np.broadcast_to(np.asarray(heights,dtype='f').reshape(-1),(n,))
    if np.any(h<=0):
        raise ValueError('Expected positive tree heights')
    v=np.empty((n,46,3),dtype='f')
    col=np.empty_like(v)
    # Small directional displacement of the leaders gives a lopsided crown.
    u=rng.uniform
    tau=2*np.pi
    rot=u(0,tau,(n,1))
    thin=(rng.random((n,1))<.21).astype('f')
    lean=u(-.071,.071,(n,2))
    angle=rot+np.arange(3)*tau/3
    v[:,:3,:2]=np.stack([np.cos(angle),np.sin(angle)],-1)*u(.018,.035,(n,1,1))
    v[:,:3,2]=0
    v[:,3:6,:2]=v[:,:3,:2]*.62+lean[:,None,:]*.46
    v[:,3:6,2]=.55
    col[:,:6]=np.array([.206,.166,.125])*u(.68,1.15,(n,1,1))

    p=v[:,6:].reshape(n,4,10,3)
    # One tall leader, three outward-facing, lower branch ends.
    spread=rot+np.arange(4)*tau/3+u(-.31,.31,(n,4))
    offset=u(.20,.30,(n,4))*(1.-.11*thin)
    offset[:,0]=0
    centers=lean[:,None,:]+offset[:,:,None]*np.stack((np.cos(spread),np.sin(spread)),axis=-1)
    radius=u(.205,.296,(n,4))
    radius[:,0]=u(.305,.39,n)
    foot=u(.27,.48,(n,4))-.048*thin
    foot[:,0]=u(.275,.343,n)-thin[:,0]*.06
    peak=u(.748,1.022,(n,4))-.136*thin
    peak[:,0]=1.
    phase=u(0,tau,(n,4,1))
    for sl,turn,z,mag in [(slice(0,4),0.,.314,1.),(slice(4,8),.69,.745,.824)]:
        size=(n,4,4)
        a=phase+np.arange(4)*(tau/4)+turn+u(-.208,.208,size)
        r=radius[:,:,None]*mag*u(.793,1.218,size)
        if turn:
            r*=1-.224*thin[:,:,None]
        p[:,:,sl,0]=centers[:,:,None,0]+r*np.cos(a)
        p[:,:,sl,1]=centers[:,:,None,1]+r*np.sin(a)
        p[:,:,sl,2]=foot[:,:,None]+(peak-foot)[:,:,None]*(z+u(-.094,.094,size))
    p[:,:,8:,:2]=centers[:,:,None,:]+u(-.073,.073,(n,4,2,2))
    p[:,:,8,2]=foot
    p[:,:,9,2]=peak
    breadth=u(.792,1.103,n)-.1*thin[:,0]
    xy=v[:,6:,:2]
    breadth=np.clip(breadth,.701,1.099)
    xy*=u(.957,1.036,(n,1,2)).astype('f')
    xy*=(breadth/np.ptp(xy,axis=1).max(axis=1))[:,None,None]
    v[:,:,2]/=v[:,:,2].max(axis=1,keepdims=True)
    foliage=col[:,6:].reshape(n,4,10,3)
    palette=np.asarray([[.150,.239,.158],[.183,.253,.157],[.226,.316,.180],
                        [.286,.353,.190],[.281,.324,.146],[.335,.371,.189],
                        [.399,.402,.192],[.449,.369,.172],[.438,.302,.136]])
    # Evergreen trees run darker and cooler. Ochre appears only in rare groups.
    pick=rng.choice(len(palette),size=n,p=[.122,.156,.169,.185,.148,.107,.066,.031,.016])
    pick=np.where(thin[:,0]>.5,rng.integers(0,3,n),pick)
    tint=palette[pick]*u(.867,1.143,(n,1))*u(.925,1.075,(n,3))
    value=(.40+.615*np.clip((p[:,:,:,2]-.22)/.71,0.,1.))
    value*=u(.859,1.144,(n,4,1))*u(.851,1.113,(n,4,10))
    foliage[:]=tint[:,None,None,:]*value[:,:,:,None]
    v*=h[:,None,None]
    v+=base[:,None,:]
    tri=np.arange(n,dtype='i4')[:,None,None]*46+_TRIS[None,:,:]
    return v.reshape(-1,3),tri.reshape(-1,3),col.reshape(-1,3)
