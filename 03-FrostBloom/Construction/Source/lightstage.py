"""Run in Blender: blender -b -t 5 --factory-startup --python-exit-code 1 -P studio.py -- <folder> <size> <samples> <views> <letters>"""
import sys,os,math, time, json
from pathlib import Path
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,radians
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Source'))
import forms,materials as mat
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def pick(i,d):return args[i] if len(args)>i else d
target=Path(pick(0,str(P/'Renders'))).resolve();target.mkdir(exist_ok=True,parents=True)
size=int(pick(1,720)); samples=int(pick(2,16)); views=pick(3,'portrait').split(','); letters=pick(4,'ABC')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.name='FROST BLOOM   /   Crystal studies'
def coll(name,parent=None):
    c=bpy.data.collections.new(name);(parent or sc.collection).children.link(c)
    return c
studio=coll('00    LIGHT STAGE')
lights=coll('Strip lights',studio)
cams=coll('Comparison cameras',studio)
sc.world=bpy.data.worlds.new('Studio   /   twilight')
sc.world.use_nodes=True
world=sc.world.node_tree.nodes.get('Background');world.inputs['Color'].default_value=mat.rgb('8795b5');world.inputs['Strength'].default_value=.183
sc.render.engine='CYCLES'
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.resolution_x=size;sc.render.resolution_y=size
sc.render.use_persistent_data=True
sc.render.fps=60
sc.cycles.samples=samples;sc.cycles.use_denoising=True
sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.max_bounces=7;sc.cycles.transmission_bounces=5
sc.cycles.glossy_bounces=3;sc.cycles.diffuse_bounces=2
sc.cycles.sample_clamp_indirect=4.
sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.023
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=0
prefs=bpy.context.preferences.addons['cycles'].preferences
device=os.environ.get('FN_DEVICE','OPTIX')
if device!='CPU':
    try:
        prefs.compute_device_type=device;prefs.refresh_devices()
        for dev in prefs.devices:dev.use=dev.type==device
        if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
    except Exception as e:print('device',e)
print('DEVICE',sc.cycles.device,[(d.name,d.type) for d in prefs.devices if d.use],flush=True)
def point(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def panel(name,pos,pointAt,color,power,w,h,spread=145):
    l=bpy.data.lights.new(name,'AREA')
    l.color=mat.rgb(color)[:3]; l.energy=power;l.shape='ELLIPSE' if name[:2] in ('01','05','02') else 'RECTANGLE';l.size=w;l.size_y=h;l.spread=radians(spread)
    o=bpy.data.objects.new(name,l);lights.objects.link(o);o.location=pos;point(o,pointAt)
    return o
panel('01   Key • winter daylight',(-3.9,-3.6,5.85),(0,0,1.58),'e7f3ff',369,2.5,4.0)
panel('02   Edge • arctic',(2.1,2.7,4.45),(0,0,1.8),'aff8ff',635,.935,3.68,120)
panel('03   Strip • periwinkle',(-3.3,1.9,2.6),(0,0,1.2),'acacff',272,.64,3.8)
panel('04   Flag • near',(4.82,-1.64,2.32),(0,0,1.65),'b6d9f9',89,.29,3.65)
panel('05   Roof • silver',(.45,-.12,6.7),(0,0,1.2),'ffffff',192,4.1,1.76)
panel('06   Bounce • glacial',(-.11,1.32,.49),(0,0,.38),'6bebe9',9,1.7,.42,95).visible_glossy=False
for o in lights.objects:
    if o.name.startswith('06'): o.visible_transmission=False
mesh=bpy.data.meshes.new('Shadow receiver');mesh.from_pydata([(-140,-140,0),(140,-140,0),(140,140,0),(-140,140,0)],[],[(0,1,2,3)])
floor=bpy.data.objects.new('Graphite cyclorama',mesh);studio.objects.link(floor);floor.location.z=.00045
floor.data.materials.append(mat.ground())
def camera(name,angle,pitch,scale,at):
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=scale;data.lens=64
    o=bpy.data.objects.new(name,data);cams.objects.link(o)
    a=radians(angle);p=radians(pitch)
    o.location=Vector(at)+Vector((sin(a)*cos(p),-cos(a)*cos(p),sin(p)))*13
    point(o,at);data.passepartout_alpha=1
    return o
cam={'portrait':camera('01    Three-quarter',18,13,4.12,(0,0,1.51)),
    'front':camera('02    Front',0,6,3.99,(0,0,1.53)),
    'side':camera('03    Profile',90,6,3.99,(0,0,1.53)),
    'close':camera('04    Section',18,13,1.86,(0,0,1.875)),
    'over':camera('05    High angle',32,44,4.33,(0,0,1.28))}
ice=mat.shader()
