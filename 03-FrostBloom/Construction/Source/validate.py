import bpy,bmesh,json,math
from mathutils.bvhtree import BVHTree
from collections import Counter
def meshcheck(mesh):
    mesh.calc_loop_triangles()
    bm=bmesh.new();bm.from_mesh(mesh);bm.normal_update()
    co=[v.co.copy() for v in mesh.vertices]
    triangles=[tuple(p.vertices) for p in mesh.loop_triangles]
    tree=BVHTree.FromPolygons(co,triangles,all_triangles=True)
    hit=[(i,j) for i,j in tree.overlap(tree) if i<j and set(triangles[i]).isdisjoint(triangles[j])]
    uv=mesh.uv_layers.active
    uv_degenerate=uv_mirror=0
    if uv:
        for tr in mesh.loop_triangles:
            a,b,c=[uv.data[i].uv for i in tr.loops]
            turn=(b-a).cross(c-a)
            uv_degenerate+=int(abs(turn)<1e-12)
            uv_mirror+=int(turn<0)
    result={
      'vertices':len(co),'faces':len(bm.faces),'tris':len(triangles),
      'loose_or_open_edges':sum(not e.is_manifold for e in bm.edges),
      'winding_errors':sum(not e.is_contiguous for e in bm.edges),
      'zero_area_tris':sum(t.area<=1e-13 for t in mesh.loop_triangles),
      'coincident_vertices':len(co)-len(set(tuple(p) for p in co)),
      'inward_or_flat_objects':int(bm.calc_volume(signed=True)<=0),
      'nonadjacent_crossings':len(hit),'missing_uv':int(uv is None),
      'collapsed_uv_tris':uv_degenerate,'reversed_uv_tris':uv_mirror}
    bm.free()
    return result
def check(items,stage='base'):
    dg=bpy.context.evaluated_depsgraph_get()
    counts=Counter()
    byobject={}
    bbox=[];bad=[]
    for obj in items:
        if obj.type!='MESH':continue
        ev=obj if stage=='base' else obj.evaluated_get(dg)
        m=ev.data
        stat=meshcheck(m)
        byobject[obj.name]=stat
        counts.update(stat)
        bbox+=[ev.matrix_world@v.co for v in m.vertices]
        errors={k:v for k,v in stat.items() if v and k not in ('vertices','tris','faces','reversed_uv_tris')}
        if errors:bad.append((obj.name,errors))
    bounds=[[round(min(v[i] for v in bbox),5),round(max(v[i] for v in bbox),5)] for i in range(3)]
    summary=dict(objects=len(byobject),bounds_xyz_m=bounds,**counts)
    print('AUDIT',stage,summary,flush=True)
    if bad:print('INSPECT',stage,bad[:25],flush=True)
    return {'totals':summary,'parts':byobject}
def report(models,select,path):
    results={}
    for k,coll in models.items():
        select(k)
        results[k]={s:check(coll.all_objects,s) for s in ('base','evaluated')}
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(results,indent=2),encoding='utf8')
    return results
