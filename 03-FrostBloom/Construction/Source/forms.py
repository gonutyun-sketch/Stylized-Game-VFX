"""Frost Bloom / independent crystal cuts, Blender 5.2. Axis Z up. Units in metres."""
import bpy, bmesh
from math import sin,cos,radians,pi
import random
from mathutils import Vector
# rings = height, centre offset in half widths, half width, half depth,
#         cut rise at +X, rotation of the section (degrees)
cuts={
 'sabre':[(0,0,.48,.63,0,0),(.13,-.26,.77,.84,.035,-6),(.35,-.64,.95,1,-.057,-8),
          (.58,-.76,1,.86,.078,-2),(.76,-.56,.78,.66,.044,5),(.884,-.272,.409,.418,.035,12),
          (.957,-.09,.161,.161,.011,18),(1,.082,.009,.012,.001,20)],
 'lance':[(0,0,.45,.68,0,0),(.18,-.1,.78,.9,-.048,2),(.53,-.25,1,1,-.075,-6),
          (.715,-.2,.93,.87,.05,-4),(.89,-.13,.395,.476,.048,7),(1,0,.014,.016,.001,10)],
 'shield':[(0,0,.66,.67,0,0),(.19,.08,.92,.92,.043,2),(.48,.05,1,1,-.064,4),
           (.704,-.02,.99,.94,-.039,3),(.842,-.024,.87,.78,.047,1),(.928,.089,.67,.51,.07,-1)],
 'step':[(0,0,.62,.61,0,0),(.26,-.115,.96,.98,-.096,-3),(.57,-.13,1,1,.072,1),
         (.754,-.11,.89,.82,-.018,5),(.894,.09,.67,.6,.101,8)],
 'tooth':[(0,0,.69,.58,0,0),(.37,-.13,1,1,-.088,-2),(.736,-.087,.89,.84,.098,2),
          (.92,.055,.48,.57,.07,9),(1,.32,.06,.075,.008,8)],
 'petal':[(0,0,.25,.43,0,0),(.16,.21,.53,.6,-.062,-9),(.385,.58,.84,.84,.044,-15),
          (.598,.78,1,1,.068,-10),(.772,.71,.9,.85,.053,-2),(.895,.47,.485,.552,.042,8),
          (.964,.174,.158,.184,.011,16),(1,0,.012,.017,.001,19)],
 'bud':[(0,0,.44,.56,0,0),(.29,.14,.78,.79,.076,6),(.557,.24,1,1,-.041,11),
        (.815,.23,.69,.8,.093,17),(1,0,.04,.05,.003,26)],
 'flake':[(0,0,.63,.68,0,0),(.54,-.08,1,1,-.14,5),(.96,.09,.33,.42,.04,-4)]
}
# Convex but irregular perimeters. Seam on rear ridge.
facets={
 'steel':[(0,1),(-.75,.66),(-1,.22),(-.91,-.22),(-.64,-.68),(.09,-1),(.63,-.58),(.96,-.24),(1,.18),(.43,.85)],
 'crag':[(.1,1),(-.68,.82),(-.98,.37),(-1,-.32),(-.72,-.76),(-.38,-.87),(.42,-1),(.89,-.59),(1,.04),(.84,.63)],
 'leaf':[(0,1),(-.68,.62),(-1,.1),(-.78,-.42),(-.21,-.96),(.23,-.84),(.78,-.36),(1,.08),(.6,.71)],
 'small':[(.1,1),(-1,.21),(-.64,-.68),(.23,-1),(1,-.02)]}
# kind, base X Y, vertical span, tip delta X Y, half-width, half-depth, azimuth, mirror
A=[
 ('sabre',-.16,.03,3.17,1.25,.25,.491,.351,-10,1),
 ('sabre',-.21,.24,2.48,.04,.39,.221,.178,19,1),
 ('lance',.015,.08,2.05,1.32,.062,.225,.176,12,1),
 ('lance',-.27,-.11,1.28,-.722,-.31,.103,.164,-18,-1),
 ('sabre',-.04,-.22,1.79,.58,-.39,.203,.172,-6,1),
 ('tooth',-.19,-.31,.89,.01,-.25,.228,.157,12,-1),
 ('lance',.205,-.056,1.045,1.172,-.46,.126,.152,27,1),
 ('sabre',-.26,.2,1.43,-.59,.527,.111,.093,5,-1),
 ('tooth',.22,.25,.74,.55,.55,.235,.17,64,1),
 ('lance',-.49,-.03,.65,-.51,-.18,.135,.094,-16,1),
 ('step',.16,-.29,.63,.24,-.212,.146,.117,-7,1),
 ('lance',.33,-.24,.57,.58,-.17,.114,.075,-32,1)]
B=[
 ('shield',-.088,.112,3.15,-.28,.13,.742,.475,-9,1),
 ('step',.26,.234,2.59,.36,.255,.49,.408,15,1),
 ('shield',-.36,.16,2.39,-.56,.29,.364,.43,-19,-1),
 ('step',-.32,-.25,2.24,-.41,-.137,.379,.225,24,1),
 ('shield',.087,-.25,1.54,.18,-.293,.462,.243,-21,-1),
 ('tooth',.28,-.141,2.25,.709,-.238,.266,.25,11,1),
 ('step',.49,-.08,1.44,.621,.077,.277,.361,29,1),
 ('step',-.57,.06,1.27,-.73,-.147,.279,.243,14,-1),
 ('shield',-.44,-.37,1.175,-.41,-.239,.346,.25,-13,1),
 ('tooth',-.187,-.43,1.19,-.128,-.432,.164,.136,-34,-1),
 ('step',.34,-.443,.98,.38,-.296,.326,.192,12,-1),
 ('step',.638,.197,.8,.764,.39,.236,.174,33,1),
 ('shield',.757,-.17,.656,.431,-.337,.21,.254,-8,-1),
 ('tooth',-.78,-.185,.75,-.44,-.3,.194,.148,-24,1)]
C=[
 ('petal',.04,.08,3.06,.079,.44,.348,.201,-11,-1),
 ('petal',-.078,.092,2.49,-1.18,.33,.288,.168,11,-1),
 ('sabre',.14,.015,2.06,1.38,-.007,.273,.158,-14,1),
 ('petal',-.095,-.09,1.936,-.465,-.645,.241,.152,-29,-1),
 ('petal',.01,.21,2.54,.61,.87,.218,.126,33,1),
 ('bud',-.21,.12,1.56,-1.58,.18,.216,.117,-5,1),
 ('petal',.16,-.12,1.195,1.60,-.35,.182,.109,-9,1),
 ('petal',-.11,-.207,1.048,-1.087,-.581,.25,.135,32,-1),
 ('sabre',.042,-.14,1.66,.78,-.941,.206,.156,34,1),
 ('petal',-.03,-.2,1.066,-.079,-1.075,.206,.149,62,1),
 ('petal',.035,-.167,1.10,1.238,-.96,.177,.139,-20,1),
 ('bud',.02,.37,2.045,-1.159,.932,.159,.144,76,1),
 ('bud',-.24,.05,.652,-1.27,-.19,.144,.109,2,-1),
 ('lance',.14,.19,1.25,1.29,.84,.088,.118,21,1),
 ('lance',-.134,-.153,1.338,-.71,-.802,.111,.096,-8,-1),
 ('lance',.27,-.186,.765,1.093,-.502,.104,.091,-14,1)]
names={'A':'Glacial Blade','B':'Ancient Glacier','C':'Frost Blossom'}
def mount(coll,mat,label,recipe,seed,base_z=0):
    rnd=random.Random(seed)
    kind,x,y,h,dx,dy,w,d,theta,s=recipe
    table=cuts[kind]
    key='crag' if kind in ('shield','step','tooth','crown','shell') else ('leaf' if kind in ('petal','bud') else ('small' if kind=='flake' else 'steel'))
    # Taper the chamfer with each section so the narrow tips never fold over.
    contour=[];wall=[];perim=[]
    cross=facets[key];n=len(cross)
    polish={'steel':(2,5,8),'leaf':(2,4,7),'crag':(3,6,7,9),'small':()}[key] if h>.56 else ()
    for i,(xx,yy) in enumerate(cross):
        for k in ((-.072,.072) if i in polish else (0,)):
            px,py=cross[(i+(1 if k>0 else -1))%n]
            contour.append((xx+(px-xx)*abs(k),yy+(py-yy)*abs(k)))
            wall.append(i if k>=0 else -1)
            perim.append((i+k)/n)
    perim.append(1.)
    m=len(contour)
    # Mirror cut rake and bend. Keep winding CCW.
    rings=[]; verts=[]; faces=[]; coords=[]; attrs=[]; uv0=[]
    asym=rnd.uniform(-.061,.061)
    for j,(t,shift,width,depth,slope,twist) in enumerate(table):
        rot=radians(theta+s*twist)
        ring=[]
        for i,(a,b) in enumerate(contour):
            f=a*width*w; g=b*depth*d
            rise=(s*slope*a+(abs(slope)*.27*b)) * (1.0 if kind in ('step','shield','crown','shell') else .72)
            z=h*(t+rise)
            u=dx*(t+rise)+s*shift*w+sin(t*pi)*w*asym
            v=dy*(t+rise)+sin(t*pi)*d*asym
            ring.append(len(verts))
            verts.append((u+f*cos(rot)-g*sin(rot),v+g*cos(rot)+f*sin(rot),z))
            # R growth, G optical density proxy, B surface exposure of perimeter ridges
            attrs.append((max(0,min(1,t+rise)),min(1,(depth*d*.7+width*w*.3)/.49),abs(a)**4,1))
        rings.append(ring)
    # Ordered contour as UV strips, separate cap islands. Painterly variation per object via shader.
    for j,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for i in range(m):
            k=(i+1)%m
            face=(lo[i],lo[k],hi[k],hi[i])
            faces.append(face)
            uv0.append([(.015+.97*perim[i+a],.02+attrs[idx][0]*.775) for a,idx in zip([0,1,1,0],face)])
    for j,ring in enumerate((rings[0],rings[-1])):
        face=tuple(reversed(ring)) if j==0 else tuple(ring)
        faces.append(face)
        uv0.append([(.25+.50*j+.16*(1 if j else -1)*contour[idx%m][0],.9+.082*contour[idx%m][1]) for idx in face])
    me=bpy.data.meshes.new(label+' | base')
    me.from_pydata(verts,[],faces);me.update()
    uv=me.uv_layers.new(name='Growth')
    for p,pts in zip(me.polygons,uv0):
        for n,co in zip(p.loop_indices,pts): uv.data[n].uv=co
    ch=me.color_attributes.new(name='Section',type='FLOAT_COLOR',domain='POINT')
    for a,v in zip(ch.data,attrs): a.color=v
    for e in me.edges:
        v1,v2=e.vertices
        e.use_seam=(v1%m==0 and v2%m==0) or (v1//m==v2//m and v1//m in (0,len(rings)-1))
    facet=me.attributes.new('Plane light','FLOAT','FACE')
    for p,v in zip(me.polygons,facet.data):
        i=wall[p.index%m]
        v.value=(.35+(.5,.28,.32,-.18,.23,-.19,.16,-.27,.14,.19,.411)[i]+rnd.uniform(-.07,.07)) if p.index<len(me.polygons)-2 else .85
    # Partial smoothing only along each growth wall, never across the cuts.
    if kind!='flake':
        custom=[]
        for p in me.polygons:
            cap=p.index>=len(me.polygons)-2
            p.use_smooth=not cap
            for q,idx in enumerate(p.loop_indices):
                j=p.index+(-m if q<2 else m)
                val=p.normal.copy()
                if not cap and j>=0 and j<len(me.polygons)-2:
                    val=val.lerp(me.polygons[j].normal,.14 if key=='crag' else .315).normalized()
                custom.append(val)
        me.normals_split_custom_set(custom)
    me.materials.append(mat)
    obj=bpy.data.objects.new(label,me); coll.objects.link(obj)
    obj.location=(x,y,base_z);obj.pass_index=1+seed%997
    obj['cut']=kind; obj['height_m']=h; obj['pattern_offset']=seed%997
    return obj
def plant(letter,body,garnish,mat):
    data={'A':A,'B':B,'C':C}[letter]
    seq=100*(1+ord(letter)-65)
    for i,r in enumerate(data):
        label=f'{letter}.{i+1:02}  '+r[0].capitalize()
        mount(body,mat,label,r,seq+i)
    rng=random.Random(seq+819);u=rng.uniform
    # Small satellite growth in broken fans. Asymmetric islands with space between them.
    blocks={'A':[(-.47,.02,191,6),(.38,-.03,-10,5),(-.08,-.33,-89,4)],
            'B':[(-.88,-.21,192,6),(.74,-.35,-23,6),(.06,-.65,-78,5),(-.42,.39,128,4)],
            'C':[(-.48,-.24,203,5),(.42,-.31,-38,5),(-.1,-.49,-108,4),(.1,.46,82,5)]}
    count=0
    for xx,yy,ang,n in blocks[letter]:
        for i in range(n):
            a=radians(ang+u(-40,40)); t=u(.08,.4)
            h=u(.135,.55)*(1.19-t); w=u(.046,.135)
            k=rng.choice(['bud','lance','tooth']) if letter!='B' else rng.choice(['step','shield','tooth'])
            reach=u(.11,.54)
            spec=(k,xx+t*cos(a),yy+t*sin(a),h,reach*cos(a),reach*sin(a),w,w*u(.47,.95),ang+u(-25,25),rng.choice([-1,1]))
            count+=1;mount(garnish,mat,f'{letter}.R{count:02}  Rime',spec,seq+30+count)
    # Low intergrown plates tie the raised strata into one frozen foot.
    for i in range(17):
        a=(i+u(-.4,.4))/17*2*pi
        t=u(.4,.73) if letter!='B' else u(.77,1.09)
        w=u(.118,.233)
        h=u(.059,.207)
        dx,dy=cos(a),sin(a)
        spec=('flake',t*dx,t*.71*dy,h,w*dx,w*dy,w,w*u(.71,1.18),a*180/pi+u(-24,24),1)
        mount(garnish,mat,f'{letter}.P{i+1:02}  Plate',spec,481+seq+i)
    for i in range(64):
        a=u(0,2*pi); t=u(.63,1.315)
        if letter=='B': t*=1.28
        h=u(.028,.21)*max(.19,1.37-t);w=u(.015,.10)*max(.32,1.43-t)
        v=u(.015,.110)
        spec=('flake',t*cos(a),.74*t*sin(a),h,v*cos(a),v*sin(a),w,w*u(.5,1),u(-90,90),1)
        mount(garnish,mat,f'{letter}.F{i+1:02}  Chip',spec,seq+60+i)
