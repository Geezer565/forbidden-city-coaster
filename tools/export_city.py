"""Read the released Blender scene into a local mesh cache. Run from repository root."""
from pathlib import Path
import json,sys
import bpy
import numpy as np

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
source=Path(args[0] if args else 'forbidden-city.blend').resolve()
cache=Path('build/scene')
cache.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.frame_set(781)
palette={a.name:[round(255*max(0.,v)**(1/2.2)) for v in a.diffuse_color[:3]] for a in bpy.data.materials}
keys=list(palette)
objects=[]
groves=[]
def get(data,key,n,dtype):
    a=np.empty(len(data)*n,dtype=dtype)
    data.foreach_get(key,a)
    return a.reshape(-1,n) if n>1 else a
def extract(ob):
    m=ob.data
    v=get(m.vertices,'co',3,'f')
    a=np.array(ob.matrix_world,'f')
    v=v@a[:3,:3].T+a[:3,3]
    if len(m.loops)==len(m.polygons)*3:
        tri=get(m.loops,'vertex_index',1,'i4').reshape(-1,3)
        slots=get(m.polygons,'material_index',1,'i4')
    else:
        tri=get(m.loop_triangles,'vertices',3,'i4')
        slots=get(m.loop_triangles,'material_index',1,'i4')
    if m.color_attributes.get('色彩'):
        c=get(m.color_attributes['色彩'].data,'color',4,'f')[:,:3]
        # Preserve the district's original tint in RGB565.
        q=np.minimum(1,np.maximum(c,0)**(1/2.2))
        rgb=np.mean(q[tri],axis=1)
        packed=np.rint(rgb*[31,63,31]).astype('u4')
        colors=packed[:,0]*2048+packed[:,1]*32+packed[:,2]
    else:
        lut=np.array([keys.index(k.name) if k else 0 for k in m.materials],'u2')
        colors=lut[slots] if len(lut) else np.zeros(len(tri),'u2')
    return v,tri,colors.astype('u2')

# Keep the visible versions of the actual opened doors, gilded screens and roof.
# Trees and repeating pavers use reduced geometry or fragment materials in the browser.
for ob in sc.objects:
    if ob.type!='MESH' or ob.hide_render: continue
    col=ob.users_collection[0]
    name=ob.name
    if col.hide_render or '备份' in col.name or '中性展台' in name: continue
    if col.name.startswith('00 外景') and ('枝叶' in name or '枝叶' in ob.data.name or '古柏' in name or '老树' in name):
        groves.append([*ob.matrix_world.translation,*ob.dimensions])
        continue
    if col.name in ['成组树池','御花园 · 花石甬路','外朝砖面联动单元','外朝边沟接砖']:continue
    if name.startswith(('01 双轨','02 斜撑','05 云纹车')):continue
    if '外景' in col.name and len(ob.data.polygons)>4000 and ob.dimensions.z>2 and max(ob.dimensions.x,ob.dimensions.y)<18:
        groves.append([*ob.matrix_world.translation,*ob.dimensions])
        continue
    v,t,c=extract(ob)
    if not len(t):continue
    ix=len(objects)
    np.savez(cache/f'{ix}.npz',v=v,t=t,c=c)
    objects.append([name,col.name,len(t),v.min(0).tolist(),v.max(0).tolist()])
    if ix%1000==0:print(ix,name,len(t),flush=True)
print(len(objects),len(groves),sum(a[2]for a in objects))
(cache/'scene.json').write_text(json.dumps([objects,palette,groves],ensure_ascii=False),'utf8')
for image in bpy.data.images:
    if image.packed_file:
        key='sky.hdr' if image.filepath.lower().endswith('.hdr') else 'atlas.png'
        (cache/key).write_bytes(image.packed_file.data)
        print(image.name,key)
