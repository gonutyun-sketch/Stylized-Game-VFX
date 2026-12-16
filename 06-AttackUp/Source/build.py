"""Build the four editable scenes. Run with Blender in background mode."""
import bpy as b, math, random, sys
from math import sin,cos,pi,radians,sqrt
from mathutils import Vector,Quaternion
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent.parent
temp=base/'renders'
temp.mkdir(exist_ok=True)

b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='01 Power Rise'
s.render.engine='CYCLES'
s.cycles.samples=96
s.cycles.use_denoising=False
s.cycles.max_bounces=6
s.cycles.diffuse_bounces=2
s.cycles.sample_clamp_indirect=3
s.cycles.use_animated_seed=False
s.render.resolution_x=540
s.render.resolution_y=960
s.render.resolution_percentage=100
s.render.fps=60
s.frame_end=240
s.render.filepath='//frames/'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=b.data.worlds.new('Slate studio')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.205,.245,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.34
def group(name):
 c=b.data.collections.new(name)
 s.collection.children.link(c)
 return c
def obj(name,data,p=(0,0,0)):
 o=b.data.objects.new(name,data)
 c.objects.link(o)
 o.location=p
 return o
def mat(name,color,r=.25,metal=0,coat=.24,em=0):
 m=b.data.materials.new(name)
 m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*color,1)),('Roughness',r),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.16),('IOR',1.47),('Emission Color',(*color,1)),('Emission Strength',em)]:
  p.inputs[k].default_value=v
 m.diffuse_color=(*color,1)
 return m
shell=mat('Satin grey',(.285,.289,.296),.34,.075,.14)
# Reusable material. Only generated coordinates and surface normals are required.
def add_aura(m):
 tr=m.node_tree
 bs=tr.nodes['Principled BSDF']
 bs.location=(1020,180);tr.nodes['Material Output'].location=(1340,180)
 def new(kind,x,y,label):
  a=tr.nodes.new('ShaderNode'+kind);a.location=(x,y);a.label=label
  return a
 def wire(u,v):
  if type(u) in (int,float):v.default_value=u
  else:tr.links.new(u,v)
 def op(tag,a,b,x,y,title):
  n=new('Math',x,y,title)
  n.operation=tag;wire(a,n.inputs[0]);wire(b,n.inputs[1])
  return n.outputs[0]
 def anim(label,x,y,stops):
  a=new('Value',x,y,label);a.name=label
  for f,v in stops:
   a.outputs[0].default_value=v;a.outputs[0].keyframe_insert('default_value',frame=f)
  return a.outputs[0]
 gain=anim('Aura strength',450,-185,[(1,0),(30,0),(49,.29),(75,.82),(100,.86),(132,1),(155,.51),(187,0),(240,0)])
 center=anim('Wave height',-760,-75,[(1,-.26),(30,-.26),(82,.39),(122,.82),(163,1.26),(240,1.26)])
 co=new('TexCoord',-1220,135,'Local height')
 sep=new('SeparateXYZ',-986,165,'Up')
 wire(co.outputs['Generated'],sep.inputs[0])
 dz=op('SUBTRACT',sep.outputs[2],center,-530,100,'Offset')
 dist=op('ABSOLUTE',dz,0,-345,100,'Distance')
 grad=op('MULTIPLY',dist,3.6,-146,100,'Width')
 line=op('SUBTRACT',1,grad,38,100,'Soft wave')
 line.node.use_clamp=True
 band=op('POWER',line,2,218,100,'Soft falloff')
 layer=new('LayerWeight',-761,500,'Grazing light')
 layer.inputs['Blend'].default_value=.5
 edge=op('POWER',layer.outputs['Facing'],2.08,-526,510,'Rim')
 rim=op('MULTIPLY',edge,1.05,-304,520,'Edge strength')
 base=op('ADD',rim,.065,-65,495,'Green veil')
 peak=op('MULTIPLY',band,.22,410,105,'Pulse')
 val=op('ADD',base,peak,444,475,'Rim and wave')
 output=op('MULTIPLY',val,gain,704,310,'Power')
 bs.inputs['Emission Color'].default_value=(1,.123,.006,1)
 wire(output,bs.inputs['Emission Strength'])
 m.name='Power Aura'
 m.asset_mark()
 m.asset_data.description='Animated amber rim and upward wash. Scrub frames 31 through 187. Uses generated Z.'
add_aura(shell)
stage=mat('Stage | viewport',(.061,.062,.064),.72,.04,0)
def mesh(name,V,F,m,loc=(0,0,0),sub=0,parent=None,smooth=True):
 d=b.data.meshes.new(name)
 d.from_pydata(V,[],F)
 d.materials.append(m)
 if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(F),dtype=bool))
 d.update()
 o=obj(name,d,loc)
 if sub:
  mod=o.modifiers.new('Smooth shell','SUBSURF')
  mod.levels=mod.render_levels=sub
 if parent:o.parent=parent
 return o
def pw(x,a):return math.copysign(abs(x)**a,x)
def lathe(name,rows,m=shell,loc=(0,0,0),power=1,parent=None,n=36,sub=2):
 V=[];F=[]
 for j,row in enumerate(rows):
  z,w,h,*delta=row
  for i in range(n):
   t=2*pi*i/n
   V.append((w*pw(cos(t),power),h*pw(sin(t),power)+(delta or [0])[0],z))
   if j:
    k=(j-1)*n+i; l=(j-1)*n+(i+1)%n
    F.append((k,l,l+n,k+n))
 F.extend([tuple(reversed(range(n))),tuple(range(len(V)-n,len(V)))])
 return mesh(name,V,F,m,loc,sub,parent)
def orb(name,p,scale,m,par=None,a=1,d=1,n=32,sub=1):
 rows=[]
 for i in range(1,24):
  t=pi*i/24-pi/2
  rows.append((scale[2]*pw(sin(t),a),scale[0]*pw(cos(t),a),scale[1]*pw(cos(t),a)))
 return lathe(name,rows,m,p,d,par,n,sub)
c=group('00_SHARED | Capsule and grid')
rad=.419
height=1.838
rows=[]
for i in range(1,34):
 a=-pi/2+pi*i/66
 rows.append((rad+rad*sin(a),rad*cos(a),rad*cos(a)))
for i in range(33):
 a=pi*i/66
 rows.append((height-rad+rad*sin(a),rad*cos(a),rad*cos(a)))
lathe('Capsule',rows,n=96,sub=1)
# World-space studio grid. Object rotation gives the familiar oblique view.
T=stage.node_tree
def node(kind,x,y):
 n=T.nodes.new(kind)
 n.location=(x,y)
 return n
def wire(src,dest):
 if isinstance(src,(float,int,tuple)):dest.default_value=src
 else:T.links.new(src,dest)
def mathnode(op,a,b,x,y):
 n=node('ShaderNodeMath',x,y)
 n.operation=op
 wire(a,n.inputs[0]);wire(b,n.inputs[1])
 return n.outputs[0]
tex=node('ShaderNodeTexCoord',-1830,380)
sep=node('ShaderNodeSeparateXYZ',-1620,380)
wire(tex.outputs['Object'],sep.inputs[0])
def band(x,w,base,y):
 a=mathnode('ABSOLUTE',x,0,base,y)
 return mathnode('LESS_THAN',a,w,base+170,y)
def grid(src,y):
 a=mathnode('PINGPONG',src,.25,-1390,y)
 return band(a,.0044,-1210,y)
g=mathnode('MAXIMUM',grid(sep.outputs[0],790),grid(sep.outputs[1],565),-800,735)
r=band(sep.outputs[1],.009,-1180,290)
v=band(sep.outputs[0],.007,-1180,70)
def mix(a,b,f,x,y):
 n=node('ShaderNodeMixRGB',x,y)
 wire(f,n.inputs[0]);wire(a,n.inputs[1]);wire(b,n.inputs[2])
 return n.outputs[0]
color=mix((.038,.04,.044,1),(.078,.081,.086,1),g,-600,700)
color=mix(color,(.31,.036,.055,1),r,-400,620)
color=mix(color,(.065,.234,.046,1),v,-200,520)
p=T.nodes['Principled BSDF']
p.location=(480,490);T.nodes['Material Output'].location=(850,500)
wire(color,p.inputs['Base Color'])
wire(color,p.inputs['Emission Color'])
p.inputs['Emission Strength'].default_value=.68
p.inputs['Specular IOR Level'].default_value=.12
floor=mesh('Viewport floor',[(-50,-50,0),(50,-50,0),(50,50,0),(-50,50,0)],[(0,1,2,3)],stage)
floor.rotation_euler.z=radians(-32)
c=group('06_CAMERAS')
cam=obj('Portrait 19 deg',b.data.cameras.new('Ortho'))
e=radians(19)
cam.location=(0,-10*cos(e),.993+10*sin(e))
cam.rotation_euler=(pi/2-e,0,0)
cam.data.type='ORTHO'
cam.data.ortho_scale=3.52
s.camera=cam
c=group('05_LIGHTING')
def soft(name,xyz,w,h,power,col,at=(0,0,1)):
 l=obj(name,b.data.lights.new(name,'AREA'),xyz)
 l.data.shape='RECTANGLE'
 l.data.size=w;l.data.size_y=h
 l.data.energy=power;l.data.color=col
 l.rotation_euler=(Vector(at)-l.location).to_track_quat('-Z','Y').to_euler()
 return l
soft('Tall key',(-3,-3,4),2.3,3.8,232,(1,.985,.972))
soft('Soft fill',(3,-1.5,2.6),1.25,2.9,68,(.85,.91,1))
soft('Pearl rim',(1.5,2,3.5),1,2.5,177,(.815,.91,1))
soft('Hair strip',(-1,1.4,4.2),3,.5,95,(1,.99,.92))
soft('Back wall',(-1,4,5),5,4,58,(.69,.8,1),(0,3.5,0))
def render(name,pct,samples):
 s.render.resolution_percentage=pct
 s.cycles.samples=samples
 s.cycles.use_adaptive_sampling=False
 s.render.filepath=str(temp/(name+'.png'))
 b.ops.render.render(write_still=True)
if 'plate' in sys.argv:
 render('plate',100,256)
elif 'look' in sys.argv:
 render('look',100,12)
if 'plate' in sys.argv or 'look' in sys.argv:sys.exit(0)
random.seed(912)
def sat(x):return min(1,max(0,x))
def sm(x):
 x=sat(x)
 return x*x*(3-2*x)
def env(f,a,b,t=14):return sm((f-a)/t)*sm((b-f)/t)
def energy(name,tint,light,kind,trans=.26):
 m=mat(name,tint,.16,.1,.45,light)
 m['pass']=kind
 tree=m.node_tree
 p=tree.nodes['Principled BSDF']
 p.inputs['Transmission Weight'].default_value=trans
 p.inputs['IOR'].default_value=1.36
 if kind in (1,2,3,4):
  ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.location=(-360,180)
  ramp.color_ramp.elements[0].color=(1,.67,.17,1)
  ramp.color_ramp.elements[1].color=(*tint,1)
  ramp.color_ramp.elements.new(.45).color=(.56,.048,.002,1)
  weight=tree.nodes.new('ShaderNodeLayerWeight');weight.location=(-610,160)
  tree.links.new(weight.outputs['Facing'],ramp.inputs[0])
  tree.links.new(ramp.outputs[0],p.inputs['Emission Color'])
  p.inputs['Alpha'].default_value=.78
 return m
gem=energy('Ember | facet',(1,.19,.008),1.5,1)
wave=energy('Ember | pulse',(1,.32,.008),1.4,2)
drop=energy('Ember | wisp',(1,.29,.012),2.8,3)
veil=energy('Ember | flowing film',(1,.14,.002),1.1,4)
hot=energy('Gold | filament',(1,.62,.12),4,5,.05)
spark=energy('Opal | pollen',(1,.32,.018),4,6,.03)
star=energy('Opal | glint',(1,.86,.57),6,7,.03)
aura=energy('Ember | wake',(1,.18,.002),1,8,.05)
aura.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.42
frames=range(30,193,2)
def key(o,k,v,f):
 setattr(o,k,v);o.keyframe_insert(k,frame=f)
def move(o,func,fs=frames):
 for f in fs:
  pos,r,*ang=func(f)
  key(o,'location',pos,f)
  key(o,'scale',(max(r,1e-6),)*3 if type(r) in (float,int) else r,f)
  if ang:key(o,'rotation_euler',ang[0],f)
 return o
def light(name,func,size=.22):
 l=obj(name,b.data.lights.new(name,'POINT'))
 l.data.color=(1,.147,.006);l.data.shadow_soft_size=size
 for f in frames:
  p,pow=func(f)
  key(l,'location',p,f);key(l.data,'energy',pow,f)
 return l
def sphere(name,m=spark):
 return orb(name,(0,0,0),(1,1,1),m,None,1,1,16 if m!=drop else 28,0)
def twinkle(name):
 v=[(0,-.08,0),(0,.08,0)]
 for i in range(8):
  a=i*pi/4;r=.16 if i%2 else 1
  v.append((r*.72*cos(a),0,r*sin(a)))
 return mesh(name,v,[(j,i+2,2+(i+1)%8) for i in range(8) for j in [0,1]],star)
def flecks(count,path):
 for i in range(count):
  a=random.random()*2*pi
  start,end,size,func=path(i,a)
  gleam=i%6==0
  part=twinkle('Glint') if gleam else sphere('Mote')
  def pose(f):
   u=sat((f-start)/(end-start))
   r=size*env(u,0,1,.28)*(.78+.22*cos(9*u+a))
   return func(u),r*(3.4 if gleam else 1),(-.31,.22*sin(4*u+a),0)
  move(part,pose,range(2*int(start/2)-2,2*int(end/2)+6,2))
def dynamic(name,m,n,k,func,start=30,end=192,step=3):
 # Morph a closed cross-section along a moving curve
 F=[]
 for j in range(n):
  for h in range(k):
   a=j*k+h;d=j*k+(h+1)%k
   F.append((a,d,d+k,a+k))
 o=mesh(name,func(start),F,m)
 o.shape_key_add(name='Rest')
 for f in range(start,end+1,step):
  block=o.shape_key_add(name='Flow %03d'%f,from_mix=False)
  block.data.foreach_set('co',np.array(func(f),dtype=np.float32).ravel())
  for frame,val in [(f-step,0),(f,1),(f+step,0)]:key(block,'value',val,frame)
 keys=o.data.shape_keys
 if hasattr(keys.animation_data.action,'fcurves'):
  for fc in keys.animation_data.action.fcurves:
   for p in fc.keyframe_points:p.interpolation='LINEAR'
 return o
def torus(name,minor,m,flat=1):
 n=160;k=12
 V=[];F=[]
 for i in range(n):
  a=i*2*pi/n
  for j in range(k):
   t=j*2*pi/k;r=1+minor*cos(t)
   V.append((r*cos(a),r*sin(a),minor*sin(t)*flat))
   g=i*k+j;h=i*k+(j+1)%k
   F.append((g,(g+k)%(k*n),(h+k)%(k*n),h))
 return mesh(name,V,F,m)
def init(label):
 global s,c
 if label[0:2]!='01':
  s=b.data.scenes[0].copy()
  s.name=label
  b.context.window.scene=s
  for grp in list(s.collection.children):
   if grp.name[:2]=='01':s.collection.children.unlink(grp)
 c=group(label.upper().replace(' ','_'))
 for title,frame in [('Charge',31),('Release',66),('Empower',121),('Dissolve',156),('Rest',191)]:
  if title not in s.timeline_markers:s.timeline_markers.new(title,frame=frame)
 light('Charge | soles',lambda f:((0,-.08,.125),8*env(f,30,107,28)),.38)
 # a common, restrained confirmation light
 light('Empower | heart',lambda f:((0,-.54,1.08),2.1*env(f,106,164,25)),.25)
 s.frame_set(94)
def motes(n):
 for i in range(n):
  a=random.random()*2*pi;r=random.uniform(.5,.86)
  start=random.randint(32,131);stop=start+random.randint(24,54)
  w=random.uniform(.004,.013);h=random.uniform(.56,2.12)
  def fly(f):
   u=sat((f-start)/(stop-start));l=w*env(u,0,1,.22)
   return (r*cos(a+.14*u),r*sin(a+.14*u),.068+h*(1-(1-u)**1.6)),(l,l,l*(2.3+4*(1-u))),(.1,.12*sin(a),0)
  move(sphere('Cinder',spark if i%3 else hot),fly,range(start-1,stop+3,2))
def prism(name,pts,m,thickness=.13):
 n=len(pts)
 o=mesh(name,[(x,y,z) for y in (-thickness,thickness) for x,z in pts],[tuple(range(n)),tuple(reversed(range(n,n*2)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m,smooth=False)
 mod=o.modifiers.new('Facet','BEVEL');mod.width=.055;mod.segments=3;mod.harden_normals=True
 return o
def chevron(m):
 return prism('Chevron',[(0,.61),(-1,.02),(-1,-.45),(0,.035),(1,-.45),(1,.02)],m)
init('01 Power Rise')
for x,y,t,h,w in [(0,-.55,35,1.48,.245),(-.655,.01,44,1.92,.155),(.655,.01,49,1.83,.155)]:
 for j in range(3):
  def pose(f):
   u=f-t-j*5
   size=w*env(u,0,124,14)*(1-.115*j)
   z=.1+(h-.1)*sm(u/33)-j*w*.94+.16*sm((u-42)/13)+.055*sin(.105*u)+.58*sm((u-91)/36)
   return (x,y,max(.065,z)),size,(-.31,0,-x*.28)
  move(chevron(gem if j!=1 else wave),pose)
  light('Rise',lambda f:(pose(f)[0],2.8*(pose(f)[1]/w)**2))
motes(56)
init('02 Overdrive')
for i in range(17):
 a=2*pi*i/17
 delay=random.randint(0,20)
 length=random.uniform(.72,1.65) if sin(a)>-.6 else random.uniform(.32,.74)
 def flame(f):
  V=[]
  u=(f-32-delay)
  k=env(u,0,130,18)
  phase=u*.156+i*2.2
  for j in range(21):
   t=j/20
   angle=a+.25*t+.19*t*sin(6*t-phase)
   R=.47+.21*t+.062*sin(t*pi)*cos(phase*.7)
   z=.048+k*length*t*(.77+.19*sin(phase)+.08*sin(phase*2+t))
   w=.098*k*(1-t)**.72*(.73+.32*sin(t*6-phase))
   for l in range(6):
    b=l*pi/3
    r=R+w*cos(b)*.58
    V.append((r*cos(angle)-w*sin(b)*sin(angle),r*sin(angle)+w*sin(b)*cos(angle),z))
  return V
 dynamic('Flare',veil if i%3 else gem,20,6,flame)
 light('Flare glow',lambda f:((.56*cos(a),.56*sin(a),.35+.1*sin(f*.14+i)),1.7*env(f,32+delay,162+delay,20)),.2)
for j in range(2):
 move(torus('Ignition',.012 if j else .024,hot if j else wave),lambda f:((0,0,.047),(.51+j*.12+.036*sin(f*.16))*env(f,32,173,19)))
motes(88)
init('03 Surge')
for i in range(8):
 a=i*pi/4+.24
 def bolt(f):
  V=[]
  k=env(f,31+i*2,177-i,16)
  for j in range(19):
   u=j/18
   angle=a+.017*f+.72*sin(u*5+f*.065)+.148*sin(j*34+i+f*.42)
   r=.595+.128*sin(j*2.2+i*7+f*.22)+.057*cos(j*17)
   z=.08+u*(1.88+.18*sin(i+f*.11))
   w=(.004+.013*(.5+.5*sin(i*5+f*.28))**2)*k*sin(u*pi)**.48
   for l in range(5):
    b=l*2*pi/5
    V.append((r*cos(angle)+w*cos(b),r*sin(angle)+w*sin(b),z))
  return V
 dynamic('Arc',hot if i%2==0 else spark,18,5,bolt,step=2)
 light('Surge',lambda f:((.57*cos(a+.03*f),.57*sin(a+.03*f),.99+.61*sin(f*.108+i)),4.5*env(f,32,176,16)*(.61+.38*cos(f*.28+i))))
for i in range(3):
 def sigil(f):
  u=f-36-i*7
  return ((i-1)*.60,-.61 if i==1 else -.28,.24+(.95 if i==1 else 1.31)*sm(u/24)+.088*sin(u*.12)),(.235 if i==1 else .128)*env(u,0,123,13),(-.32,0,0)
 move(prism('Volt',[(.14,1.22),(-.63,-.12),(-.055,-.06),(-.29,-1.14),(.68,.32),(.105,.22),(.55,1.22)],gem),sigil)
motes(38)
init('04 Twin Rush')
for i in range(2):
 def crescent(f):
  vtx=[]
  u=f-32-i*7;k=env(u,0,138,20);sign=1-2*i
  for j in range(65):
   v=j/64
   a=sign*(u*.091+.84*sm((u-49)/9)+v*4.62)+i*pi
   r=.735+.046*cos(3*v+u*.086)
   z=.145+(.81+sign*.56*cos(a+.74)+.15*sin(u*.091))*sm(u/22)+.39*sm((u-98)/37)
   w=.084*k*sin(v*pi)**.68*(.37+v)
   for l in range(8):
    b=l*pi/4
    R=r+w*.39*cos(b)
    vtx.append((R*cos(a),R*sin(a),z+w*sin(b)))
  return vtx
 dynamic('Crescent',veil,64,8,crescent,step=2)
 for offset in [-1,1]:
  def edge(f):
   v=crescent(f);out=[]
   for j in range(65):
    p=Vector(v[j*8+(2 if offset==1 else 6)])
    w=.008*env(f,32+i*7,170+i*7,20)*sin(j*pi/64)**.62
    for h in range(4):out.append(p+Vector((w*cos(h*pi/2),0,w*sin(h*pi/2))))
   return out
  dynamic('Edge',hot,64,4,edge,step=2)
 for ix in range(4):
  def bounce(f):
   p=crescent(f)[8*(15+ix*13)]
   return p,3.9*env(f,32+i*7,170+i*7,20)
  light('Rush',bounce)
motes(64)
for pack in b.data.collections:
 if pack.name[:2] in ('01','02','03','04'):
  pack.asset_mark()
  pack.asset_data.description='Standalone animated attack buff VFX with local lights. Origin at ground level. Frames 1 to 240 at 60 fps.'
for scene in b.data.scenes:
 scene.frame_set(94)
 scene.use_fake_user=True
 scene.render.filepath='//frames/'+scene.name[:2]+'/'
 scene.use_nodes=True
 tree=scene.node_tree
 out=tree.nodes.get('Composite')
 src=tree.nodes.get('Render Layers')
 if src and out:
  src.scene=scene
  gl=tree.nodes.new('CompositorNodeGlare')
  gl.glare_type='FOG_GLOW';gl.quality='HIGH';gl.size=7;gl.threshold=1.2;gl.mix=-.67
  gl.location=(220,200);out.location=(490,200)
  tree.links.new(src.outputs['Image'],gl.inputs[0]);tree.links.new(gl.outputs[0],out.inputs[0])
b.context.window.scene=b.data.scenes[0]
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA'
  area.spaces.active.overlay.show_overlays=False
  area.spaces.active.shading.color_type='MATERIAL'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(base/'AttackUp.blend'),compress=True)
for scene in b.data.scenes:print(scene.name,len(scene.objects),[k.name for k in scene.collection.children])
