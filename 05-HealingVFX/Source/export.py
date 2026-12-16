"""Export evaluated Blender triangles, normals and lights to a transient render cache."""
import bpy as b, numpy as np, struct,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'renders'
root.mkdir(exist_ok=True)
def export(s,i,f,objects):
 s.frame_set(f)
 dg=b.context.evaluated_depsgraph_get()
 with open(root/('%d_%d.bin'%(i,f)),'wb') as out:
  for obj in objects:
   o=obj.evaluated_get(dg)
   if o.type=='LIGHT':
    out.write(struct.pack('i5f',-1,*o.location,o.data.energy,o.data.shadow_soft_size))
    continue
   if o.type!='MESH' or max(o.scale)<.0002:continue
   m=o.data
   if m.materials[0].name.startswith('Stage'):continue
   kind=m.materials[0].get('pass',0)
   v=np.empty((len(m.vertices),3),'f');n=np.empty_like(v)
   if not len(v):continue
   m.vertices.foreach_get('co',v.ravel())
   if kind==4 and np.ptp(v[:,2])<.0003:continue
   m.vertices.foreach_get('normal',n.ravel())
   t=np.array(o.matrix_world,dtype='f')
   v=v@t[:3,:3].T+t[:3,3]
   n=n@np.linalg.pinv(t[:3,:3])
   n/=np.maximum(1e-8,np.linalg.norm(n,axis=1)[:,None])
   m.calc_loop_triangles()
   face=np.empty((len(m.loop_triangles),3),'i')
   m.loop_triangles.foreach_get('vertices',face.ravel())
   if o.color[3]<.002:continue
   out.write(struct.pack('iiif',kind,len(v),len(face),o.color[3]))
   out.write(np.column_stack((v,n)).tobytes())
   out.write(face.tobytes())
for i,s in enumerate(b.data.scenes,1):
 b.context.window.scene=s
 if i==1:export(s,0,1,next(g for g in s.collection.children if g.name.startswith('00')).objects)
 group=next(g for g in s.collection.children if g.name.startswith('%02d'%i))
 for f in ([40,62,78,94,112,126,144,169] if 'test' in sys.argv else range(31,191)):
  export(s,i,f,group.objects)
 print(s.name,flush=True)
