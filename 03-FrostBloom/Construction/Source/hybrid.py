from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from lightstage import *
from math import pi
import random,viewport,validate
from mathutils import Euler
mode=pick(3,'test')
# Each wall and summit is designed around the negative spaces of the two outer fans.
forms.cuts['crown']=[(0,0,.55,.61,0,0),(.18,-.052,.77,.91,-.029,-4),(.40,-.12,.969,1,.046,-7),
    (.636,-.185,1,.941,-.073,-3),(.799,-.139,.899,.85,.061,3),(.896,-.013,.628,.686,.069,7),(.958,.161,.323,.427,.041,11)]
forms.cuts['keel']=[(0,0,.37,.55,0,0),(.25,.12,.74,.78,-.06,7),(.492,.27,1,1,.074,11),
    (.719,.33,.795,.92,-.044,7),(.91,.35,.471,.492,.077,4),(1,.26,.026,.033,.002,-6)]
forms.cuts['wing']=[(0,0,.449,.646,0,0),(.24,-.39,.737,.874,-.041,-6),(.503,-.564,1,1,.074,-11),
    (.721,-.489,.848,.89,.029,-3),(.892,-.22,.405,.521,.063,7),(.999,.17,.023,.025,.001,13)]
forms.cuts['shell']=[(0,0,.46,.56,0,0),(.32,.045,.91,.974,-.032,3),(.61,.17,1,1,.041,8),
    (.764,.119,.94,.852,-.032,7),(.88,.059,.793,.71,.034,3),(.94,-.05,.581,.43,.054,-2)]
hero=coll('D    /    HYBRID CRYSTAL')
axis=coll('01    Spine & cut faces',hero)
outer=coll('02    Swept lamellae',hero)
foot=coll('03    Rime & broken plates',hero)
pieces=coll('04    Separating shell',hero)
D=[ # cut, base, height, tip delta, two half widths, turn, handedness
('crown',-.09,.04,3.43,.186,.08,.613,.482,-13,1),
('shield',-.169,.11,2.72,-.386,.212,.281,.298,14,-1),
('keel',.101,-.26,2.18,.285,-.283,.295,.243,-23,-1),
('step',-.156,-.232,1.57,-.395,-.339,.291,.284,16,1),
('shell',.14,-.022,2.895,.488,-.162,.234,.315,-12,1),
('wing',-.165,.17,2.762,-1.707,.123,.241,.179,16,-1),
('sabre',.218,.047,2.019,1.548,.089,.285,.171,-18,1),
('petal',-.124,-.17,1.573,-1.037,-.451,.165,.152,-27,-1),
('lance',.038,.21,2.44,1.013,.77,.148,.135,8,1),
('petal',-.143,.144,1.24,-1.72,.212,.158,.122,9,1),
('keel',.139,-.167,1.14,1.428,-.631,.167,.139,-10,-1),
('sabre',.19,-.039,.794,1.48,-.21,.139,.138,-18,1),
('lance',-.128,.267,1.831,-1.62,1.14,.112,.103,11,-1),
('bud',.011,-.244,1.083,.034,-.95,.206,.15,32,1),
('lance',-.213,-.046,.857,-1.059,-.74,.125,.104,8,-1),
('wing',.162,.264,1.215,.647,1.31,.191,.135,52,-1),
('tooth',.234,-.155,.84,.625,-.662,.158,.165,-11,1),
('lance',.264,.081,1.266,1.246,.873,.095,.083,-8,1)]
parts=[]
for i,spec in enumerate(D):
    o=forms.mount(axis if i<5 else outer,ice,f'D.{i+1:02}   '+spec[0].title(),spec,201 if i==0 else 459+i)
    parts.append(o)
rng=random.Random(720);u=rng.uniform
for i in range(48):
    a=radians([199,12,238,305,160,77,270][i%7]+u(-18,18))
    short=i>=17
    t=u(.42,1.03) if short else u(.26,.72)
    w=u(.037,.148) if short else u(.064,.144)
    v=u(.038,.184) if short else u(.144,.542)
    h=u(.033,.21) if short else u(.156,.637)
    k='flake' if short else ['bud','tooth','lance','step','keel'][i%5]
    forms.mount(foot,ice,f'D.R{i:02}   Rime',(k,t*cos(a),t*.77*sin(a),h,v*cos(a),v*sin(a),w,w*u(.65,1.01),u(-62,62),(-1)**i),640+i)
cam['portrait'].data.ortho_scale=4.46
cam['portrait'].location.z+=.092
cam['close'].data.ortho_scale=2.08
cam['close'].location.z+=.29
# Preserve local coordinates and UVs on the detachable outer layer.
def split_shell(obj):
    import bmesh
    chunks=[]
    for j,(lo,hi) in enumerate([(0,2),(2,3),(3,4),(4,5)]):
        me=obj.data.copy();me.name='Shell band '+str(j)
        bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not lo<=v.index//14<=hi],context='VERTS')
        edges=[e for e in bm.edges if e.is_boundary]
        for face in bmesh.ops.holes_fill(bm,edges=edges,sides=14)['faces']:
            uv=bm.loops.layers.uv.active
            for lp in face.loops:
                a=lp.vert.co
                lp[uv].uv=(.54+.31*(a.x-.15),.925+.12*a.y)
            face[bm.faces.layers.float.get('Plane light')]=.81
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(me);bm.free();me.update()
        for p in me.polygons:
            if p.loop_total==14:
                uv=me.uv_layers.active.data
                for li in p.loop_indices:
                    v=me.vertices[me.loops[li].vertex_index].co
                    uv[li].uv=((.74 if p.normal.z>0 else .24)+(.346 if p.normal.z>0 else -.346)*(v.x-.48),.913+.11*(v.y+.10))
        ob=bpy.data.objects.new('D.05   Shell  /  '+str(j),me);pieces.objects.link(ob)
        ob.location=obj.location;ob.pass_index=obj.pass_index
        chunks.append(ob)
    bpy.data.objects.remove(obj,do_unlink=True)
    return chunks
chips=split_shell(parts[4]);parts[4]=chips[0]
sc.camera=cam['portrait']
def shoot(n,c):
    sc.camera=c;sc.render.filepath=str(target/(n+'.png'))
    bpy.ops.render.render(write_still=True)
if mode in ('test','hero'):
    validate.report({'D':hero},lambda k:bpy.context.view_layer.update(),P/'Validation'/'D.json')
    if mode=='hero':
        sc.render.resolution_y=1280
    shoot('D',cam['portrait'])
    if mode=='hero':
        sc.render.resolution_x=sc.render.resolution_y=1280;sc.cycles.samples=28
        shoot('Close',cam['close'])
    sys.exit(0)

# Two scenes share the studio and material. Keep a static master separate from the rig.
import math
sc.name='02  /  Frost Bloom   •   Cast'
sc.collection.children.unlink(hero)
study=sc.copy();study.name='01  /  D   •   Hybrid Crystal';study.use_fake_user=True
master=coll('D    /    Sculpt');sc.collection.children.unlink(master);study.collection.children.link(master)
for c in hero.children:
    static=coll('D    '+c.name,master)
    for obj in c.objects:
        copy=obj.copy(); copy.data=obj.data.copy();static.objects.link(copy)
sc.collection.children.link(hero)
study.render.resolution_x=1440;study.render.resolution_y=1280
study.render.filepath='//Still/D_';study.cycles.samples=32
sc.render.filepath='//Cast/';sc.render.fps=60; sc.frame_start=0;sc.frame_end=329
shot=camera('06    Cast • reaction',18,42,10.35,(0,0,.682))
sc.camera=shot;study.camera=cam['portrait']
sc.render.resolution_x=1080;sc.render.resolution_y=960;sc.cycles.samples=12;sc.cycles.denoiser='OPTIX';sc.cycles.use_denoising=True;sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
sc.cycles.max_bounces=5;sc.cycles.transmission_bounces=4
sc.cycles.use_animated_seed=False
sc.cycles.transparent_max_bounces=12;sc.render.use_persistent_data=True;sc.cycles.adaptive_threshold=.05
field=coll('E    /    Sequence')
chain=coll('01    Travelling ice',field);surface=coll('02    Forked frost',field)
pull=coll('03    Inhale',field);burst=coll('04    Impact accents',field)
flecks=coll('05    Fracture',field)
for f,tag in [(0,'DRAW'),(18,'LOCK'),(21,'SURGE'),(30,'GROW I'),(38,'GROW II'),(44,'GROW III'),(57,'OUTER'),(66,'TENSION'),(68,'LOCK II'),(71,'ASCEND'),(78,'STRIKE'),(86,'CREST'),(126,'CHARGE'),(135,'LOCK III'),(138,'BREAK'),(168,'SCATTER'),(210,'THAW'),(288,'ECHO'),(329,'END')]:
    sc.timeline_markers.new(tag,frame=f)
def key(o,prop,f,value):
    setattr(o,prop,value);o.keyframe_insert(data_path=prop,frame=f)
def scalar(o,prop,pairs):
    for f,v in pairs:key(o,prop,f,v)
def scale(o,f,value):key(o,'scale',f,(value,)*3 if isinstance(value,(float,int)) else value)
def gate(o,start,end):
    for name in ('hide_render','hide_viewport'):
        for f,off in [(start-1,True),(start,False),(end,False),(end+1,True)]:key(o,name,f,off)
def morph(o,begin,duration,hold,decay,big=False,fly=False):
    # Same growth coordinates on every cut band. Accelerated front compresses unformed sections.
    gate(o,begin,hold+decay)
    basis=o.shape_key_add(name='Full')
    vtx=[v.co.copy() for v in basis.data];ranks=[v.color[0] for v in o.data.color_attributes['Section'].data]
    head=Vector((0,0,0))
    for phase,nm in [(.025,'Seed'),(.33,'Breaking ground'),(.71,'Unfurl')]:
        k=o.shape_key_add(name=nm)
        for i,co in enumerate(vtx):
            h=ranks[i];fade=min(1,max(0,(h-phase*.7)/max(.12,1-phase*.7)))
            q=1. if h<=phase else (phase+(h-phase)*.055)/max(h,.0001)
            k.data[i].co=(co.x*q*(1-fade*.68)*(.41+.59*phase**.4),co.y*q*(1-fade*.68)*(.41+.59*phase**.4),co.z*q)
        t1=begin+duration*(.48 if big else .20);t2=begin+duration*(.688 if big else .46);peak=begin+duration
        keys={'Seed':[(begin,1),(t1,0)],'Breaking ground':[(begin,0),(t1,1),(t2,0)],'Unfurl':[(t1,0),(t2,1),(peak,0)]}[nm]
        if not fly:
            keys+= {'Unfurl':[(hold,0),(hold+.38*decay,1),(hold+.76*decay,0)],'Breaking ground':[(hold+.38*decay,0),(hold+.76*decay,1),(hold+decay,0)],'Seed':[(hold+.76*decay,0),(hold+decay,1)]}[nm]
        scalar(k,'value',keys)
    over=o.shape_key_add(name='Impulse')
    for i,co in enumerate(vtx):
        over.data[i].co=co*(1+(.083 if big else .049)*ranks[i])
    scalar(over,'value',[(t2,0),(peak,1),(peak+2,.12),(peak+4,0)])
    if not fly:
        scale(o,hold+decay-2,1.);scale(o,hold+decay,.06)
    o['arrival']=begin;o['strike']=peak;o['recede']=hold
for i,o in enumerate(parts):
    a,d=[(71,7),(72,7),(73,6),(74,5),(71,7),(71,6),(72,6),(74,6),(72,6),(74,5),(75,5),(73,6),(72,6),(75,6),(73,5),(73,6),(74,5),(74,6)][i]
    morph(o,a,d,(245 if i==0 else 221+(i*7)%22),39 if i==0 else 30+i%8,True)
for i,o in enumerate(foot.objects):morph(o,71+i%9,3+i%4,243+i%18,18+i%10)
for j,o in enumerate(chips[1:]):
    morph(o,71,7,175,23,True,True)
    # Centroid is fitted to the detached band. Keep exact rest pose at contact.
    center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
    loc=o.location.copy()
    spin=Vector((-.095,.127,-.082))*(.88+.24*j)
    for dt in range(0,62):
        t=dt/60;rot=Euler(spin*dt);fade=1.-min(1,max(0,(dt-18)/42))**1.34
        motion=Vector(((1-math.exp(-t*3.4))*(2.58+j*.74),(1-math.exp(-t*3.8))*(-2.91+j*2.35),max(-center.z+.085,(1.76+j*1.26)*t-12.04*t*t)))
        key(o,'location',138+dt,loc+center+motion-rot.to_matrix()@(center*fade))
        key(o,'rotation_euler',138+dt,rot);scale(o,138+dt,fade)
    gate(o,71,197)
# Painted, tapering slivers in world space, no screen effects.
arc=mat.basic('Flow   /   turquoise','72ebf0',2.15,True)
bright=mat.basic('Flow   /   accent','cefaff',4.15,True)
frost=mat.basic('Flow   /   rime','8cb9d9',.75,True)
for m in (arc,bright,frost):m.cycles.emission_sampling='NONE'
def strip(c,name,pts,widths,normal,mt):
    vs=[];fs=[]
    for i,p in enumerate(pts):
        tang=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        s=tang.cross(normal).normalized()*widths[i]
        vs.extend([p-s,p+s])
        if i:fs.append((2*i-2,2*i-1,2*i+1,2*i))
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.materials.append(mt);me.update()
    o=bpy.data.objects.new(name,me);c.objects.link(o);o.visible_shadow=False
    return o
def xy(a):return Vector((cos(a),sin(a),0))
def ground(x,y):return xy(radians(18))*x+xy(radians(108))*y
Z=Vector((0,0,1));eye=Vector((.264,-.818,.51))
nodes=[(-1.52,-.63,30,1.18,4),(1.64,1.01,31,1.11,6),(-.66,1.98,34,.83,4),
       (-2.74,1.47,38,1.63,6),(1.99,-1.33,39,1.01,4),(-1.5,-2.25,44,.85,4),
       (3.05,.16,45,1.56,5),(-3.22,-.55,47,1.16,6),(.46,-3.57,51,.64,4),
       (1.5,3.05,52,1.39,6),(-1.85,3.04,55,1.124,5),(2.9,-2.33,56,1.18,5),
       (-2.96,-2.62,58,1.03,4),(.42,3.65,59,.76,4)]
for j,(x,y,f,h,dur) in enumerate(nodes):
    dest=ground(x,y);rad=dest.normalized();tang=Z.cross(rad);ang=math.atan2(rad.y,rad.x)
    for k in range(5 if j%3 else 6):
        ht=h*([1.,.655,.47,.36,.194,.289][k])*u(.929,1.073)
        ht=max(ht,.138)
        if k==1 and j in (0,3,6,7,9,11,12):ht*=1.29
        offset=dest+rad*u(-.14,.14)+tang*u(-.225,.225) if k else dest
        if k==1 and j in (0,3,6,7,9,11,12):offset=dest*.79+tang*.265
        tip=xy(ang+[.036,-.72,.733,-1.103,.831,.43][k]+u(-.156,.156))*min(1.19,ht*u(.49,1.36))
        w=ht*u(.133,.225)
        kind=['sabre','wing','step','lance','bud','keel','petal','tooth'][(j*3+k*5)%8]
        spec=(kind,offset.x,offset.y,ht,tip.x,tip.y,w,w*u(.621,.954),math.degrees(ang)+u(-26,26),(-1)**j)
        ob=forms.mount(chain,ice,f'Spur {j+1:02}.{k+1}',spec,92+j*7+k)
        morph(ob,f+[0,1,2,0,3,2][k],max(3,dur-k%3),209+(j*7+k*3)%30,26+(j+k)%14)


    for i in range(7):
        # Small ground clutter and angled crystal splinters between feet.
        pr=random.Random(730*j+41*i)
        ang2=ang+pr.uniform(-1.64,1.64);offset=dest+xy(ang2)*pr.uniform(.13,.51)
        ht=pr.uniform(.078,.319);w=pr.uniform(.039,.114);tip=xy(ang2)*pr.uniform(.064,.251)
        ob=forms.mount(chain,ice,f'Heel {j:02}.{i:02}',('flake' if i%3 else 'bud',offset.x,offset.y,ht,tip.x,tip.y,w,w*.71,math.degrees(ang2),1),753+j*8+i)
        startchip=f+1+i%4;endchip=252+(i*2+j)%26
        gate(ob,startchip,endchip);scale(ob,startchip,.061);scale(ob,startchip+3,1.055);scale(ob,startchip+5,1)
        scale(ob,endchip-17,1);scale(ob,endchip-6,.62);scale(ob,endchip,.03)

for j in range(3):
    seed=forms.mount(pull,[arc,bright,ice][j],'Kernel '+str(j),('bud',0,0,.72,.035,.04,.225,.143,60*j,1),512+j)
    gate(seed,1,25)
    for f,s in [(0,.01),(6,.32),(14,1.02),(17,1.26),(18,.725),(20,.725),(21,1.66),(23,.48),(25,.01)]:
        scale(seed,f,s); key(seed,'rotation_euler',f,(0,.4*j,.89*j+s))
def streak(base,direction,start,span,length,width,mt):
    pts=[direction*t*length+Z*(length*.048*sin(pi*t)) for t in (0,.28,.81,1)]
    ob=strip(burst,'Accelerant '+str(start),pts,[.002,width,width*.46,.0003],eye,mt)
    gate(ob,start,start+span)
    for dt,scale1,shift in [(0,.054,0),(1,1,.032),(span-1,.29,.822),(span,.005,.94)]:
        scale(ob,start+dt,scale1);key(ob,'location',start+dt,base+direction*shift*length)
for j in range(14):
    v=xy(j*2.4)+Z*u(.009,.145)
    streak(Z*.072,v,21+j%3,5+j%3,u(1.715,4.15),u(.022,.053),bright if j%4==0 else arc)
for j in range(14):
    v=xy(j*2.4)*u(.21,1.24)+Z*u(.4,1.08)
    streak(Z*.042,v,75+j%4,4+j%3,u(1.508,3.67),u(.031,.074),arc if j%3 else bright)
for j in range(17):
    v=xy(j*2.4)+Z*u(-.6,.726)
    streak(Vector((.38,-.15,2.41)),v,138+j%3,5+j%5,u(.805,2.82),u(.012,.043),bright if j%2 else arc)
# Hairline pressure travels up actual loops of the outer shell just before it flies apart.
for band in chips[1:]:
    rim=[v for v in band.data.vertices][:14]
    loc=Vector((D[4][1],D[4][2],0))
    pth=[v.co+loc+Vector((.004,-.017,.009)) for v in rim];pth.append(pth[0])
    ob=strip(burst,'Stress seam',pth,[.012]*len(pth),eye,bright)
    gate(ob,126,139)
    ob.shape_key_add(name='White edge')
    sh=ob.shape_key_add(name='Hairline')
    for j,v in enumerate(sh.data):v.co=pth[j//2]
    scalar(sh,'value',[(126,1),(130,.81),(135,.13),(137,.13),(138,.02),(139,.87)])
# Chips begin on specific vertices of the split layer, or during breakup on the other spurs.
rnd=random.Random(914)
for j in range(81):
    large=j<46
    src=chips[1+j%3] if large else (parts[j%len(parts)] if j%3==0 else [o for o in chain.objects if 'recede' in o][(j*7)%75])
    if src==parts[4] and not large:src=parts[0]
    t0=(138) if large else int(src['recede'])
    p=max(rnd.sample([v.co.copy() for v in src.data.vertices],3),key=lambda v:v.z)
    origin=(Vector((D[4][1],D[4][2],0)) if large else src.location.copy())+p
    a=j*2.399;speed=u(1.51,6.13) if large else u(.411,2.035);lift=u(.924,5.45) if large else u(.21,2.817)
    radius=u(.028,.165) if large else u(.046,.194)
    spin=Vector([u(-.31,.31) for i in range(3)])
    o=forms.mount(flecks,ice if j%4 else arc,f'Spall {j:02}',('flake',0,0,radius*1.83,.54*radius,.132*radius,.51*radius,.344*radius,j*51,1),100+j)
    length=int(60*(lift+math.sqrt(lift*lift+2*18*origin.z))/18)
    length=min(length+14,289-t0)
    gate(o,t0,t0+length)
    for dt in sorted(set([0,2,*range(4,length,4),length])):
        t=dt/60;pos=origin+xy(a)*speed*(1-math.exp(-1.22*t))/.985
        pos.z=max(.021,origin.z+lift*t-9.*t*t)
        key(o,'location',t0+dt,pos);key(o,'rotation_euler',t0+dt,spin*dt)
    scale(o,t0,.187);scale(o,t0+2,1.);scale(o,t0+length*.64,.829);scale(o,t0+length,.008)
import blizzard
blizzard.art(globals())
# Exact key poses. Clamp between adjacent shape keys and prevent parabolic overshoot on hidden objects.
for action in bpy.data.actions:
    for layer in action.layers:
        for segment in layer.strips:
            for bag in segment.channelbags:
                for curve in bag.fcurves:
                    if 'hide_' in curve.data_path:continue
                    for pt in curve.keyframe_points:
                        pt.interpolation='LINEAR'
                    for lock in (18,68,135):
                        if curve.range()[0]>lock+2 or curve.range()[1]<lock:continue
                        start=curve.evaluate(lock)
                        if abs(curve.evaluate(lock+1)-start)+abs(curve.evaluate(lock+2)-start)<1.e-6:continue
                        for i in range(3):curve.keyframe_points.insert(lock+i,start,options={'FAST'}).interpolation='LINEAR'
                        curve.update()
sc.frame_set(104);bpy.context.view_layer.update()
for scene in (sc,study):
    floor.hide_set(True,view_layer=scene.view_layers[0])
    scene.unit_settings.system='METRIC'
for space in [a.spaces.active for scr in bpy.data.screens for a in scr.areas if a.type=='VIEW_3D']:
    viewport.configure(space);space.region_3d.view_camera_zoom=4
for im in bpy.data.images:
    if im.packed_file:im.filepath='//Textures/'+im.name
bpy.context.preferences.filepaths.save_version=0
o=bpy.data.texts.new('START HERE  •  FROST BLOOM')
o.write('FROST BLOOM   /   ATTACK ENHANCEMENT\n01 • Original sculpt. 02 • 330 frames at 60 fps.\nThe viewport shows solid mesh overlays. F12 produces the transparent ice pass.\nThe movie combines that pass with native, camera-matched Blender grid captures.\nUse the timeline markers for the three impacts. All animation data and masks are local.')
if mode=='build':
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'Blender'/'FrostBloom_ATTACK.blend'),compress=True,relative_remap=False)
else:
    sc.render.resolution_x=size;sc.render.resolution_y=size*8//9;sc.cycles.samples=samples
    for f in map(int,pick(4,'12,27,90,142').split(',')):
        sc.frame_set(f);shoot('%03d'%f,shot)
