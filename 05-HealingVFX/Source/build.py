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
s.name='01 Rising Cross'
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
 output=op('MULTIPLY',val,gain,704,310,'Healing')
 bs.inputs['Emission Color'].default_value=(.012,1,.32,1)
 wire(output,bs.inputs['Emission Strength'])
 m.name='Healing Aura'
 m.asset_mark()
 m.asset_data.description='Animated green rim and upward wash. Scrub frames 31 through 187. Uses generated Z.'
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
  ramp.color_ramp.elements[0].color=(.38,1,.75,1)
  ramp.color_ramp.elements[1].color=(*tint,1)
  ramp.color_ramp.elements.new(.45).color=(.002,.32,.15,1)
  weight=tree.nodes.new('ShaderNodeLayerWeight');weight.location=(-610,160)
  tree.links.new(weight.outputs['Facing'],ramp.inputs[0])
  tree.links.new(ramp.outputs[0],p.inputs['Emission Color'])
  p.inputs['Alpha'].default_value=.78
 return m
gem=energy('Jade | polished cross',(.008,.92,.43),1.5,1)
wave=energy('Jade | pulse',(.004,.8,.37),1.4,2)
drop=energy('Jade | wisp',(.015,.85,.4),2.8,3)
veil=energy('Jade | flowing film',(.004,.69,.28),1.1,4)
hot=energy('Mint | filament',(.29,1,.64),4,5,.05)
spark=energy('Opal | pollen',(.13,1,.55),4,6,.03)
star=energy('Opal | glint',(.62,1,.83),6,7,.03)
aura=energy('Jade | wake',(.004,.69,.32),1,8,.05)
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
 l.data.color=(.008,1,.433);l.data.shadow_soft_size=size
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
 for title,frame in [('Charge',31),('Release',66),('Restore',121),('Dissolve',156),('Rest',191)]:
  if title not in s.timeline_markers:s.timeline_markers.new(title,frame=frame)
 light('Charge | soles',lambda f:((0,-.08,.125),8*env(f,30,107,28)),.38)
 # a common, restrained confirmation light
 light('Restore | heart',lambda f:((0,-.54,1.08),2.1*env(f,106,164,25)),.25)
 s.frame_set(94)
init('01 Rising Cross')
def plus(name):
 p=[(-.35,1),(-.35,.35),(-1,.35),(-1,-.35),(-.35,-.35),(-.35,-1),(.35,-1),(.35,-.35),(1,-.35),(1,.35),(.35,.35),(.35,1)]
 V=[(x,y,z) for y in (-.235,.235) for x,z in p]
 o=mesh(name,V,[tuple(range(12)),tuple(reversed(range(12,24)))]+[(i,i+12,(i+1)%12+12,(i+1)%12) for i in range(12)],gem,smooth=False)
 mod=o.modifiers.new('Rolled edges','BEVEL');mod.width=.125;mod.segments=5;mod.harden_normals=True
 return o
for i,(x,y,h,start,dur,rad) in enumerate([(-.65,-.15,2.22,35,105,.13),(.66,-.22,1.94,47,109,.145),(-.34,-.57,1.56,53,103,.107),(.135,-.566,1.07,62,111,.126),(.531,.17,2.39,32,118,.097),(-.722,-.02,1.24,68,112,.085),(.73,.03,1.2,72,107,.082)]):
 def cross(f):
  u=sat((f-start)/dur); v=1-(1-u)**1.52
  pos=(x+.048*sin(5*u+i*2),y+.053*sin(i+u*4),.055+h*v)
  r=rad*env(u,0,1,.255)*(1+.06*sin(8*u))
  return pos,r,(-.32+.17*cos(4*u+i),.24*sin(i+4*u),.54*sin(i*1.4+u*5))
 move(plus('Cross %d'%(i+1)),cross)
 light('Cross bounce',lambda f:(cross(f)[0],4.2*(cross(f)[1]/.12)**2))
 for j in range(4):
  def wake(f):
   pos,r,rot=cross(f-2-j*1.65)
   w=r*(.095-.017*j)*env(f,30,188)
   return (pos[0],pos[1],pos[2]-r*.96),(w,w,w*2)
  move(sphere('Trailing pearl'),wake)
def rise(i,a):
 start=random.uniform(34,119)
 x=random.uniform(.35,.83)*cos(a);y=-.18-.51*abs(sin(a))
 h=random.uniform(.5,1.65)
 return start,min(189,start+random.uniform(38,88)),random.uniform(.006,.016),lambda u:(x+.042*sin(u*4+a),y,.03+h*(1-(1-u)**1.36))
flecks(49,rise)
init('02 Vital Pulse')
for j,(t,stop,limit) in enumerate([(32,152,.858),(62,183,.716)]):
 def ring(f):
  u=sat((f-t)/(stop-t));w=env(u,0,1,.235)
  return .34+(limit-.295)*(1-(1-u)**2.45),w,.041+(.128 if j else .092)*sin(pi*u)**2
 for name,dr,dz,minor,material,flat in [('Wavefront',0,0,.027,wave,2.35),('Crest',.009,.057,.0055,hot,1.4),('Foot',.015,-.041,.007,hot,1),('Echo',-.073,-.031,.005,spark,1.2),('Echo fine',-.104,-.041,.0028,aura,1)]:
  def pulse(f):
   r,w,z=ring(f)
   rr=r*(1+dr)
   return (0,0,z+dz*r*w),(max(.00001,rr),)*2+(max(.00001,w*r),)
  hoop=torus(name,minor,material,flat)
  move(hoop,pulse)
  hoop.shape_key_add(name='Open')
  thin=hoop.shape_key_add(name='Dissipate')
  for ix,pt in enumerate(thin.data):
   a=2*pi*(ix//12)/160
   pt.co=(cos(a),sin(a),0)
  for f in frames:
   key(thin,'value',1-ring(f)[1],f)
   key(hoop,'color',(1,1,1,ring(f)[1]),f)
 for k in range(10):
  a=k*2*pi/10
  light('Wave bounce',lambda f:((ring(f)[0]*cos(a),ring(f)[0]*sin(a),ring(f)[2]),1.14*ring(f)[1]*ring(f)[0]),.19)
 def drift(i,a):
  start=random.uniform(t+19,t+80);r=ring(start)[0];z=ring(start)[2]
  h=random.uniform(.08,.59);dx=random.uniform(-.12,.037)
  return start,min(stop+4,start+random.uniform(29,54)),random.uniform(.006,.016),lambda u:((r+dx*u)*cos(a+.13*u),(r+dx*u)*sin(a+.13*u),z+h*(1-(1-u)**2))
 flecks(44,drift)
init('03 Life Convergence')
heart=Vector((0,-.425,1.073))
for i in range(11):
 a=2*pi*(i+.15)/11
 start=31+i%4*5;stop=101+(i*11)%39
 origin=Vector((.82*cos(a),-.21-.115*cos(2*a),1.105+(.995+.035*cos(i))*sin(a)))
 mid=Vector((.71*cos(a+.89),-.84,1.05+.86*sin(a+.89)))
 radius=.05+.018*(.5+.5*cos(i*7))
 def flow(f):
  q=sat((f-start)/(stop-start))
  u=q*q*(1.24-.24*q)
  p=(1-u)**2*origin+2*u*(1-u)*mid+u*u*heart
  p.z+=.052*sin(7*q+i)*(1-u)
  return p
 def dropPose(f):
  p=flow(f);v=flow(f+.25)-flow(f-.25)
  r=radius*env(f,start,stop+1,15)
  return p,(r,r,r*(1.05+min(.52,v.length*29))),v.to_track_quat('Z','Y').to_euler()
 move(sphere('Wisp %02d'%i,drop),dropPose)
 light('Wisp glow',lambda f:(flow(f),2.25*env(f,start,stop,21)),.21)
 def stream(f):
  V=[]
  for j in range(17):
   v=j/16;g=f-21*v
   p=flow(g);d=flow(g+.5)-flow(g-.5)
   w=.014*(1-v)**.86*env(f,start+3,stop+12,20)*sm((g-start)/20)
   if f>stop:p=p.lerp(heart,sm((f-stop)/12))
   n=d.to_track_quat('Z','Y')
   for k in range(6):
    t=pi*k/3
    V.append(p+n@Vector((w*cos(t),w*sin(t),0)))
  return V
 dynamic('Wisp tail',aura,16,6,stream)
 for j in range(3):
  def pix(f):
   p=flow(f-6-j*6)
   p.z+=.054*cos(i+j*2+f*.055);p.x+=.043*sin(i*3+j)
   return p,.009*env(f,start+7,stop+4,17)
  move(sphere('Satellite'),pix)
move(sphere('Bloom',drop),lambda f:(heart+Vector((0,-.034,0)),.088*env(f,109,157,24)))
light('Bloom light',lambda f:((0,-.57,1.08),6*env(f,107,160,24)),.29)
def burst(i,a):
 start=random.uniform(110,141)
 x=random.uniform(-.39,.39);h=random.uniform(.26,.95)
 return start,start+random.uniform(26,49),random.uniform(.005,.013),lambda u:(x*sin(u*1.7),-.49-.08*sin(u*pi),1.09+h*u)
flecks(24,burst)
init('04 Emerald Spiral')
for arm in [0,1]:
 def path(f,v,offset=0):
  head=sm((f-31)/113);tail=sm((f-76)/99)
  u=tail+v*(head-tail)
  a=pi*arm+u*2*pi*1.72+(f-54)*.027
  r=.667+.074*sin(u*4.7)-.22*sm((u-.805)/.195)
  h=.05+2.236*u
  p=Vector((r*cos(a),r*sin(a),h))
  width=.078*(sin(pi*v)**.67)*env(f,31,175,29)*(.86+.14*sin(8*v+f*.102))
  b1=Vector((.35*cos(a),.35*sin(a),1)).normalized()
  b2=Vector((cos(a),sin(a),-.35)).normalized()
  return p+b1*width*offset,width,b1,b2
 for off,fac,m,name in [(0,1,veil,'Silk'),(.98,.079,hot,'Silk rim'),(-.94,.048,spark,'Silk edge'),(1.5,.037,spark,'Thread')]:
  def strip(f):
   V=[]
   for j in range(97):
    p,w,b1,b2=path(f,j/96,off)
    for k in range(8):
     t=pi*k/4
     V.append(p+w*fac*(b1*cos(t)+b2*sin(t)*(.196 if not off else .91)))
   return V
  dynamic(name,m,96,8,strip)
 for i in range(6):
  light('Silk bounce',lambda f:(path(f,(i+.5)/6)[0],2.85*path(f,(i+.5)/6)[1]/.088),.27)
 def dust(i,a):
  start=random.uniform(46,150);v=random.uniform(.2,1)
  p=path(start,v)[0];h=random.uniform(.04,.32)
  return start,min(188,start+random.uniform(21,46)),random.uniform(.005,.014),lambda u:(p.x+.103*u*cos(a),p.y+.098*u*sin(a),p.z+h*u)
 flecks(38,dust)
for pack in b.data.collections:
 if pack.name[:2] in ('01','02','03','04'):
  pack.asset_mark()
  pack.asset_data.description='Standalone animated healing VFX with local lights. Origin at ground level. Frames 1 to 240 at 60 fps.'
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
b.ops.wm.save_as_mainfile(filepath=str(base/'HealingVFX.blend'),compress=True)
for scene in b.data.scenes:print(scene.name,len(scene.objects),[k.name for k in scene.collection.children])
