# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild from the repository or Blender ZIP with Blender 5.2 in background mode."""
from pathlib import Path
from math import pi,sin,cos,tau
import bpy,random,numpy as np
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
src=base/'UnityProject/Assets/Dotmoss/CelestialJudgmentSeven/Textures'
if not src.is_dir():src=base/'Source/Plates'
assert (src/'Seal6.png').exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Seven Elements'
s.frame_start=1;s.frame_end=720;s.render.fps=60
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=12
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//Renders/Seven_'
s.render.use_sequencer=False;s.render.ffmpeg.audio_codec='NONE'
s.world=bpy.data.worlds.new('Night Studio')
for n in s.world.node_tree.nodes:
    if n.type=='BACKGROUND':n.inputs[0].default_value=(.002,.004,.011,1)
s.view_settings.view_transform='AgX'
names=['Fire','Holy','Lightning','Frost','Nature','Void','Origin']
colors=[(1,.045,.005),(1,.53,.046),(.043,.26,1),(.068,.855,1),(.008,.76,.22),(.39,.041,1),(.97,.965,.91)]
def C(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
def obj(c,n,d):
    o=bpy.data.objects.new(n,d);c.objects.link(o);return o
def key(o,a,f,value):
    setattr(o,a,value);o.keyframe_insert(data_path=a,frame=f+1)
def size(o,f,r,z=1):key(o,'scale',f,(max(.00001,r),max(.00001,r),max(.00001,z)))
def active(o,first,last):
    for f,on in [(0,False),(first,True),(last,False)]:
        key(o,'hide_render',f,not on)
        key(o,'hide_viewport',f,not on)
def mat(name,color,g=1):
    m=bpy.data.materials.new(name)
    t=m.node_tree;t.nodes.clear()
    out=t.nodes.new('ShaderNodeOutputMaterial');out.location=(690,0)
    e=t.nodes.new('ShaderNodeEmission');e.name='Radiance';e.location=(180,0)
    e.inputs[0].default_value=(*color,1);e.inputs[1].default_value=g
    t.links.new(e.outputs[0],out.inputs[0]);m.diffuse_color=(*color,1)
    return m
def gain(m,pairs):
    for f,g in pairs:key(m.node_tree.nodes['Radiance'].inputs[1],'default_value',f,g)
def mesh(c,n,v,faces,m):
    d=bpy.data.meshes.new(n);d.from_pydata(v,[],faces);d.materials.append(m)
    return obj(c,n,d)
def band(c,n,ri,ro,m,segments=192):
    v=[];faces=[]
    for i in range(segments):
        a=tau*i/segments
        v.extend([(r*cos(a),r*sin(a),0) for r in (ri,ro)])
        j=2*i;faces.append((j,j+1,(j+3)%(2*segments),(j+2)%(2*segments)))
    o=mesh(c,n,v,faces,m)
    uv=o.data.uv_layers.new(name='Seal UV')
    for loop in o.data.loops:
        x,y,_=v[loop.vertex_index];uv.data[loop.index].uv=(.5+x/2.048,.5-y/2.048)
    return o
def tube(c,n,points,r,m):
    d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2
    sp=d.splines.new('POLY');sp.points.add(len(points)-1)
    for p,xyz in zip(sp.points,points):p.co=(*xyz,1)
    d.materials.append(m);return obj(c,n,d)
stage=C('00 | Studio')
cam=obj(stage,'Study Camera',bpy.data.cameras.new('Vertical 36 mm'))
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.lens=46;s.camera=cam
for f,x,y in [(0,3,-44),(401,8,-39),(419,8,-39),(429,8,-39),(434,8,-42),(470,8,-40),(719,11,-42)]:
    p=Vector((x,y,2.0));key(cam,'location',f,p);key(cam,'rotation_euler',f,(Vector((0,0,11.8))-p).to_track_quat('-Z','Y').to_euler())
ground=mat('Basalt',(.013,.017,.026));grid=mat('Perspective Lines',(.083,.094,.12))
gain(ground,[(0,1),(406,1),(413,.4),(427,1),(429,4),(445,1.6),(576,1.2),(645,1)])
mesh(stage,'Slate',[(-120,-120,0),(120,-120,0),(120,120,0),(-120,120,0)],[(0,1,2,3)],ground)
v=[];fs=[]
for i in range(-46,47):
    for axis in range(2):
        a=len(v)
        for h,w in [(-.012,-80),(.012,-80),(.012,80),(-.012,80)]:
            x=i*1.6+h;v.append((x,w,.006) if axis else (w,x,.006))
        fs.append((a,a+1,a+2,a+3))
mesh(stage,'Meter Grid',v,fs,grid)
plasma=C('09 | Helical Plasma')
for i,(name,col) in enumerate(zip(names,colors)):
    c=C(f'{i+1:02d} | '+name);b=[30,57,80,100,117,131,142][i];die=570+i*11
    s.timeline_markers.new(name,frame=b+1)
    m=mat(name+' | Engraving',col,3)
    gain(m,[(0,0),(b,0),(b+11,8),(b+24,3),(390,2.64),(405,3.8),(409,1.45),(419,1.45),(420,12),(428,2.8),(die,2.3),(die+44,0)])
    t=m.node_tree;out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL')
    tx=t.nodes.new('ShaderNodeTexImage');tx.location=(-580,170)
    tx.image=bpy.data.images.load(str(src/f'Seal{i}.png'));tx.image.colorspace_settings.name='Non-Color'
    tx.image.name=name+' | Plate';tx.image.pack();tx.image.filepath='//Plates/'+name+'.png';tx.image.packed_files[0].filepath=tx.image.filepath
    mix=t.nodes.new('ShaderNodeMixShader');mix.location=(462,41)
    tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.location=(173,192)
    t.links.new(tx.outputs[0],mix.inputs[0]);t.links.new(tr.outputs[0],mix.inputs[1])
    t.links.new(t.nodes['Radiance'].outputs[0],mix.inputs[2]);t.links.new(mix.outputs[0],out.inputs[0])
    m.surface_render_method='BLENDED'
    for j in (0,1):
        o=band(c,name+(' | Crown' if j==0 else ' | Iris'),.715 if not j else .0001,1.016 if not j else .715,m)
        active(o,b+1,die+43)
        r=[6.42,5.91,5.43,5.49,4.86,4.62,3.63][i]
        for f,d in [(0,1.11),(158,1.11),(402,.815),(420,.815),(455,.872),(706,.92)]:key(o,'location',f,(0,0,22.4-d*i))
        for f,k in [(0,0),(b+j*4,0),(b+13+j*3,.91),(b+22,1),(420,1),(423,1.027),(431,1),(die,1),(die+45,1.08)]:size(o,f,r*k)
        for f,w in [(0,-4),(b,-3.7),(303,-2.15),(374,-1.46),(408,0),(420,0),(610,2.8),(719,3.3)]:key(o,'rotation_euler',f,(0,0,w*(-1)**(j+i)*(1+.107*i+.6*j)))
    wire=mat(name+' | Plasma',col,5)
    gain(wire,[(0,0),(b,0),(b+21,.73),(391,4),(408,.67),(419,.67),(420,9),(446,4),(570,4),(614,0)])
    for j in (0,1):
        pts=[]
        for u in range(151):
            a=i*tau/7+u*.081+j*.17
            r=1.34+.28*sin(u*.166+i)+.11*j
            pts.append((r*cos(a),r*sin(a),-22.35*u/150))
        o=tube(plasma,name+(' | Thread' if j else ' | Flow'),pts,.017 if j else .053,wire)
        o.location.z=22.4;active(o,b+1,612)
        for f,r,h in [(0,.01,.01),(b,.02,.01),(b+24,.45,i*1.11),(403,.57,4.89),(417,.15,4.89),(420,.89,4.89),(429,1,22.35),(570,1,22.35),(616,.02,22.35)]:size(o,f,r,h/22.35)
        for f,v in [(0,0),(390,6),(408,9),(419,9),(590,25),(620,27)]:key(o,'rotation_euler',f,(0,0,v))
core=C('08 | Platinum Column')
white=mat('White Heat',(.91,.973,1),15)
gain(white,[(0,0),(419,0),(420,18),(432,29),(450,12),(570,10),(620,0)])
shaft=tube(core,'Continuous Core',[(0,0,0),(0,0,-1)],.62,white);shaft.location.z=17.51;active(shaft,421,618)
for f,r,h in [(0,0,0),(421,0,0),(422,.98,.2),(429,1.36,17.51),(440,1,17.51),(570,1,17.51),(620,0,17.51)]:size(shaft,f,r,h)
waves=C('10 | Impact Waves')
for i,speed in enumerate([28,48,87,109]):
    m=mat('Wave '+str(i),colors[(6,1,3,6)[i]])
    gain(m,[(0,0),(428,0),(429,11),(429+speed,0)])
    o=band(waves,'Wave '+str(i),1-[.011,.065,.018,.106][i],1,m);o.location.z=.039+.015*i;active(o,429,428+speed)
    for f,r in [(0,0),(428,0),(429,.16),(429+speed,19-i*1.8)]:size(o,f,r)
dust=C('11 | Instanced Embers')
rng=random.Random(719)
def sparks(name,m,starts,ends,f0,f1):
    ob=mesh(dust,name,starts,[],m)
    active(ob,f0+1,f1-1)
    ob.shape_key_add(name='Birth')
    dest=ob.shape_key_add(name='Travel')
    for d,p in zip(dest.data,ends):d.co=p
    key(dest,'value',f0,0);key(dest,'value',f1,1)
    gain(m,[(0,0),(f0,0),(f0+9,5),(f1-20,3),(f1,0)])
    mod=ob.modifiers.new('Spark Instances','NODES')
    g=bpy.data.node_groups.new(name+' | Instancing','GeometryNodeTree');mod.node_group=g
    for x in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=x,socket_type='NodeSocketGeometry')
    def node(typ,x,y):
        n=g.nodes.new(typ);n.location=(x,y);return n
    ent=node('NodeGroupInput',-540,210);ico=node('GeometryNodeMeshIcoSphere',-540,-35)
    ico.inputs['Radius'].default_value=.034
    material=node('GeometryNodeSetMaterial',-285,-35);material.inputs['Material'].default_value=m
    inst=node('GeometryNodeInstanceOnPoints',10,210);inst.inputs['Scale'].default_value=(1,1,2.2)
    end=node('NodeGroupOutput',300,210)
    for a,b in [(ent.outputs[0],inst.inputs[0]),(ico.outputs[0],material.inputs[0]),(material.outputs[0],inst.inputs['Instance']),(inst.outputs[0],end.inputs[0])]:g.links.new(a,b)
def cloud(n,r,z,h):
    a=[(rng.random()*tau,rng.uniform(.18,r)) for _ in range(n)]
    return [(sin(p)*d,cos(p)*d,z+rng.random()**2*h) for p,d in a]
sparks('Draw In',mat('Gold Embers',colors[1]),cloud(410,10,11,14),cloud(410,.62,17,5),0,414)
sparks('Ground Spray',mat('Impact Embers',colors[1]),cloud(580,.42,.09,.37),cloud(580,17,.13,8),428,554)
sparks('Stardust',mat('Cold Ash',colors[3]),cloud(380,4.5,17,5),cloud(380,9,17,9),567,711)
# Signed displacement from a packed normalised screen field. The keyframed scalar gates refraction.

group=bpy.data.node_groups.new('Seven | Refraction and Glare','CompositorNodeTree')
s.compositing_node_group=group
group.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
def n(typ,x,y):
    node=group.nodes.new(typ);node.location=(x,y);return node
layer=n('CompositorNodeRLayers',-350,270);offset=n('CompositorNodeImage',-840,-200)
H,W=1920,1080;y,x=np.mgrid[0:H,0:W].astype('f');x=x/W-.5;y=y/H
vec=np.full((H,W,4),.5,'f');vec[:,:,3]=1
mask=np.exp(-((abs(x)-.074)/.036)**2)*np.exp(-((y-.47)/.328)**6)
field=np.exp(-((y-.13)/.054)**2)
vec[:,:,0]+=.33*mask*np.sin(y*73)+.14*field*np.sin(x*43+y*133)
vec[:,:,1]+=.14*mask*np.cos(y*48)
im=bpy.data.images.new('Optical Field',width=W,height=H,alpha=True)
im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(vec.ravel());im.filepath_raw='//Plates/Field.png';im.pack();im.packed_files[0].filepath=im.filepath
offset.image=im
sub=n('ShaderNodeVectorMath',-540,-180);sub.operation='SUBTRACT';sub.inputs[1].default_value=(.5,.5,.5)
scale=n('ShaderNodeVectorMath',-286,-180);scale.operation='SCALE'
for f,q in [(0,0),(385,7),(418,3),(429,31),(456,14),(570,11),(645,0)]:key(scale.inputs['Scale'],'default_value',f,q)
warp=n('CompositorNodeDisplace',30,250);glow=n('CompositorNodeGlare',276,242);glow.inputs['Type'].default_value='Fog Glow'
glow.inputs['Strength'].default_value=.49;out=n('NodeGroupOutput',557,237)
for a,b in [(offset.outputs[0],sub.inputs[0]),(sub.outputs[0],scale.inputs[0]),(scale.outputs[0],warp.inputs['Displacement']),(layer.outputs[0],warp.inputs[0]),(warp.outputs[0],glow.inputs[0]),(glow.outputs[0],out.inputs[0])]:group.links.new(a,b)
for f,k in [(408,'Hold'),(420,'Fire'),(429,'Impact'),(570,'Release')]:s.timeline_markers.new(k,frame=f+1)
for tree in [group]+list(bpy.data.node_groups)+[m.node_tree for m in bpy.data.materials if m.node_tree]:
    for node in tree.nodes:node.label=node.name
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
for screen in bpy.data.screens:
    for area in screen.areas:
        for sp in area.spaces:
            if sp.type=='FILE_BROWSER' and sp.params:
                sp.params.directory=b'//'+b'_'*512
                sp.params.directory=b'//'
s.frame_set(449)
bpy.data.orphans_purge(do_recursive=True)
(base/'Blender').mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(base/'Blender/CelestialJudgment.blend'),compress=False,copy=True,relative_remap=False)
# Interchange meshes. Strip all materials and animation in this in-memory copy only.
bpy.ops.object.select_all(action='DESELECT')
s.frame_set(445)
for name in ['Fire | Crown','Fire | Iris','Wave 0','Continuous Core','Origin | Flow']:
    o=bpy.data.objects[name];o.animation_data_clear();o.hide_viewport=False;o.hide_render=False;o.data.materials.clear();o.select_set(True)
bpy.ops.object.convert(target='MESH')
for fmt in ['GLB','FBX']:(base/'Exports'/fmt).mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(base/'Exports/GLB/SevenParts.glb'),use_selection=True,export_format='GLB',export_animations=False,export_materials='NONE')
bpy.ops.export_scene.fbx(filepath=str(base/'Exports/FBX/SevenParts.fbx'),use_selection=True,bake_anim=False,add_leaf_bones=False,path_mode='STRIP')
print('CJ_STAGE_EXPORTED')
