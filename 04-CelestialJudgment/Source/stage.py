"""Scene, camera, grade and bloom shared by every render.
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy,math
from mathutils import Vector
from nodes import G,V,layout
import materials as MT

BG=(.0475,.0475,.0475)   # calibrated so the graded floor equals the native viewport backdrop

LIGHT=(1.,.64,.27)      # warm enough that gold light on a dark floor does not turn green

def coll(name,parent=None):
    c=bpy.data.collections.new(name);(parent or bpy.context.scene.collection).children.link(c);return c

def scene(name='Celestial Judgment',w=540,h=480,samples=32):
    s=bpy.context.scene;s.name=name
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):bpy.data.collections.remove(c)
    s.render.engine='BLENDER_EEVEE';s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.render.fps=60;s.frame_start=0;s.frame_end=359
    e=s.eevee;e.taa_render_samples=samples;e.use_raytracing=True;e.ray_tracing_method='SCREEN'
    e.ray_tracing_options.resolution_scale='2';e.ray_tracing_options.trace_max_roughness=.5
    e.use_shadows=True;e.shadow_pool_size='1024';e.shadow_ray_count=1;e.shadow_step_count=6;e.use_fast_gi=False
    s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None'
    s.render.film_transparent=False
    w_=bpy.data.worlds.new('CJ World');s.world=w_;t=w_.node_tree
    if t is None:w_.use_nodes=True;t=w_.node_tree
    t.nodes.clear();g=G(t);lp=g.node('ShaderNodeLightPath')
    c=g.mix((0,0,0,1),(*BG,1),V(g,lp.outputs['Is Camera Ray']))
    b=g.node('ShaderNodeBackground');b.name='Backdrop';g.put(b.inputs[0],c);o=g.node('ShaderNodeOutputWorld');g.links.new(b.outputs[0],o.inputs[0])
    return s

def bloom(s,threshold=1.15,strength=.34,size=.42):
    """Restrained compositor bloom. Forms must survive with this node muted."""
    t=bpy.data.node_groups.new('CJ Grade','CompositorNodeTree')
    t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    r=t.nodes.new('CompositorNodeRLayers');gl=t.nodes.new('CompositorNodeGlare');o=t.nodes.new('NodeGroupOutput')
    gl.inputs['Type'].default_value='Bloom'
    for k,v in (('Threshold',threshold),('Smoothness',.35),('Strength',strength),('Size',size),('Maximum',8.),('Saturation',1.05)):gl.inputs[k].default_value=v
    gl.inputs['Clamp'].default_value=True
    t.links.new(r.outputs[0],gl.inputs['Image']);t.links.new(gl.outputs[0],o.inputs[0])
    for i,n in enumerate((r,gl,o)):n.location=(i*300,0)
    s.compositing_node_group=t;s.render.use_compositing=True;s.render.compositor_device='GPU'
    return gl

def camera(s,loc,target,lens=50,name='Camera',c=None):
    d=bpy.data.cameras.new(name);d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=24;d.clip_end=200
    o=bpy.data.objects.new(name,d);(c or s.collection).objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();s.camera=o;return o

def floor(c,size=70):
    me=bpy.data.meshes.new('Ground');v=[(-size,-size,0),(size,-size,0),(size,size,0),(-size,size,0)]
    me.from_pydata(v,[],[(0,1,2,3)]);o=bpy.data.objects.new('Ground',me);c.objects.link(o);me.materials.append(MT.floor(BG));return o

def light(c,name,kind,loc,energy,color,size=.3,**k):
    d=bpy.data.lights.new(name,kind);d.energy=energy;d.color=color[:3]
    if kind=='AREA':d.size=size
    else:d.shadow_soft_size=size
    for a,v in k.items():setattr(d,a,v)
    o=bpy.data.objects.new(name,d);c.objects.link(o);o.location=loc;return o
