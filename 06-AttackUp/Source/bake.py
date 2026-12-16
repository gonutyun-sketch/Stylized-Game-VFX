"""Blender 4.3 background bake. Use -- /destination/Clips after this script."""
from pathlib import Path
import bpy, numpy as np, sys, struct
folder=Path(sys.argv[-1]);folder.mkdir(parents=True,exist_ok=True)
def grid(n,m,closed):
 f=[]
 for i in range(n if closed else n-1):
  for j in range(m):
   a=i*m+j;b=i*m+(j+1)%m;c=(a+m)%(n*m);d=(b+m)%(n*m)
   f.extend([(a,b,d),(d,c,a)])
 return f
def topology(o):
 m=o.data;n=len(m.vertices)
 if n==368:
  return None,[(a,b,c) for a in (0,1) for b in (2,3) for c in (4,5)]
 if n in (1920,644,776,520):
  rows,cols,rr,cc={1920:(160,12,80,4),644:(23,28,10,14),776:(97,8,49,4),520:(65,8,49,4)}[n]
  idx=(np.linspace(0,rows-1 if n!=1920 else 158,rr).round().astype(int)[:,None]*cols+np.arange(cc)*(cols//cc)).ravel()
  return idx,grid(rr,cc,n==1920)
 m.calc_loop_triangles()
 return np.arange(n),[tuple(x.vertices) for x in m.loop_triangles]
for s in bpy.data.scenes:
 bpy.context.window.scene=s
 coll=next(c for c in s.collection.children if c.name.startswith(s.name[:2]))
 objects=[o for o in coll.objects if o.type=='MESH']
 for o in objects:
  for mod in o.modifiers:
   if mod.type=='BEVEL':mod.segments=2
 s.frame_set(94);dg=bpy.context.evaluated_depsgraph_get()
 entries=[];faces=[];count=0
 for obj in objects:
  o=obj.evaluated_get(dg);idx,f=topology(o)
  entries.append((obj,idx,len(o.data.vertices),o.data.materials[0]['pass']))
  faces.extend([(a+count,b+count,c+count) for a,b,c in f])
  count+=len(idx) if idx is not None else 6
 name=s.name[3:].replace(" ","")
 with (folder/(name+'.bytes')).open('wb') as w:
  w.write(struct.pack('<4sIII',b'DMV1',count,len(faces)*3,81))
  w.write(np.array(faces,dtype='<u2').tobytes())
  for frame in range(30,191,2):
   s.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
   buf=np.zeros((count,4),dtype='<i2');pos=0
   for obj,idx,n,kind in entries:
    o=obj.evaluated_get(dg)
    if idx is None:
     v=np.vstack([np.eye(3)[[i,i]]*[ [1],[ -1] ] for i in range(3)])
    else:
     assert n==len(o.data.vertices)
     v=np.empty((n,3),'f');o.data.vertices.foreach_get('co',v.ravel());v=v[idx]
    mat=np.array(o.matrix_world)
    xyz=(v@mat[:3,:3].T+mat[:3,3])[:,[0,2,1]]
    assert np.isfinite(xyz).all() and abs(xyz).max()<3.99
    b=buf[pos:pos+len(v)]
    b[:,:3]=np.rint(xyz*8192)
    b[:,3]=kind+256*min(127,round(127*o.color[3]))
    pos+=len(v)
   assert pos==count
   w.write(buf.tobytes())
 print(name,count,len(faces),flush=True)
