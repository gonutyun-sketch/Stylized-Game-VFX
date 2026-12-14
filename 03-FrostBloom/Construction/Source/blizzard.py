"""Frost Bloom / dynamic ice sheet, painted curls, air, secondary fracture and impact response."""
import bpy,math,random
from math import cos,sin,pi,radians,exp
from mathutils import Vector
import materials as M
def art(context):
    globals().update({k:v for k,v in context.items() if k in ['P','shot','sc','floor','lights','hero','axis','field','chain','ice','parts','chips','surface','pull','burst','flecks','coll','key','gate','scale','scalar','arc','bright','frost','forms','ground','Z','xy','eye','strip','nodes']})
    floor.hide_render=True
    for ob in lights.objects:
        if ob.name.startswith(('03','06')):ob.hide_render=True
        else:ob.data.color=M.rgb('e3f4ff')[:3] if not ob.name.startswith('02') else M.rgb('b7eafa')[:3]
    # Slight widening impulse, then overshoot and recovery. No constant movement.
    base=shot.location.copy()
    for f,w,dx,dz in [(0,10.12,0,0),(17,9.90,0,0),(20,9.90,0,0),(21,10.24,.051,-.037),(22,10.35,.064,-.041),(24,10.08,-.024,.016),(28,10.18,0,0),(65,10.12,0,0),(68,9.95,0,0),(70,9.95,0,0),(76,9.875,0,0),(78,10.39,-.041,-.112),(80,10.52,-.01,-.084),(84,10.01,.014,.034),(91,10.12,0,0),(126,10.06,0,0),(135,9.98,0,0),(137,9.98,0,0),(138,10.33,.066,-.014),(140,10.12,-.033,.02),(143,10.21,.016,-.007),(147,10.12,0,0),(329,10.12,0,0)]:
        key(shot.data,'ortho_scale',f,w)
        key(shot,'location',f,base+ground(dx,0)+Z*dz)
    def local_light(name,source,power,colour,radius):
        lamp=bpy.data.lights.new(name,'POINT');lamp.color=M.rgb(colour)[:3];lamp.shadow_soft_size=radius
        ob=bpy.data.objects.new(name,lamp);field.objects.link(ob)
        ob.location=source
        scalar(lamp,'energy',power)
        return ob
    lamp=local_light('Nova  /  Core',(0,0,.44),[(0,0),(12,111),(18,64),(20,64),(21,721),(24,330),(35,24),(60,32),(67,112),(70,112),(78,607),(87,81),(104,38),(126,64),(135,194),(137,194),(139,628),(145,217),(160,69),(217,46),(276,0)],'8feeff',.895)
    for f,z in [(0,.44),(70,.44),(78,1.36),(89,.532),(125,.57),(135,2.29),(139,2.38),(162,.63)]:
        key(lamp,'location',f,(.077,-.784,z))
    for j in (0,3,5,6,9,11):
        x,y,t,h,_=nodes[j]
        pos=ground(x,y)
        local_light('Spray  /  '+str(j),pos+Z*.46,[(t-4,0),(t+1,55),(t+8,6),(t+15,0),(77,0),(81+j%3,21),(95,0),(143,0),(150,16),(167,0)],'bcf8ff',.61)
    tex={}
    for im in ('RimeWash','Dendrites'):
        img=bpy.data.images.load(str(P/'Textures'/(im+'.png')))
        img.colorspace_settings.name='Non-Color';img.pack();tex[im]=img
    def wind(name,color,power,opacity,ch):
        m=M.newmat(name);g=M.Graph(m.node_tree);N=g.node;A=g.math
        sam=N('TexImage',-892,328,'Dry wash');sam.image=tex['RimeWash']
        r,gc,b=N('SeparateXYZ',-608,344,args={0:sam.outputs[0]}).outputs
        a=A('MULTIPLY',-317,473,[r,gc,b][ch],opacity,clamp=True)
        col=g.mix(-333,215,A('MULTIPLY',-560,52,gc,.718),M.rgb(color),M.rgb('edffff'),'Broken crest')
        emit=N('Emission',-78,149,args={0:col,1:power})
        trans=N('BsdfTransparent',-58,381)
        m1=N('MixShader',195,364,args={0:a,1:trans.outputs[0],2:emit.outputs[0]})
        N('OutputMaterial',438,353,args={0:m1.outputs[0]})
        m.cycles.emission_sampling='NONE'
        return m
    gale=wind('Gale   /   luminous ice','20c1e6',1.68,1.035,0)
    curl=wind('Gale   /   rime','51b3d4',1.07,.74,0)
    fog=wind('Gale   /   ground mist','769aba',.85,.34,2)
    edge=wind('Gale   /   split tips','baf9ff',2.9,1.15,1)
    iceplate=M.newmat('Tundra  /  dendritic growth')
    g=M.Graph(iceplate.node_tree);N=g.node;A=g.math
    geo=N('NewGeometry',-1660,220).outputs['Position']
    def dot(v,y):
        n=N('VectorMath',-1430,y,args={0:geo,1:v});n.operation='DOT_PRODUCT';return n.outputs['Value']
    uv=N('CombineXYZ',-1000,663,args={0:A('MULTIPLY_ADD',-1210,691,dot(ground(1,0),743),1/11,.5),1:A('MULTIPLY_ADD',-1210,483,dot(ground(0,1),410),1/11,.5)})
    src=N('TexImage',-802,649,'Dendrites  /  contact and hoar',{0:uv.outputs[0]});src.image=tex['Dendrites']
    tone,lacing,thick=N('SeparateXYZ',-492,633,args={0:src.outputs[0]}).outputs
    prog=N('SeparateXYZ',-722,83,args={0:N('TexCoord',-952,80).outputs['UV']}).outputs[0]
    speck=A('MULTIPLY_ADD',-487,134,lacing,-.236,.128)
    r=A('ADD',-278,128,prog,speck)
    # Ragged rim comes from the brush atlas, not a uniform ring.
    rim=A('MULTIPLY_ADD',-34,290,r,7.2,-5.5,clamp=True)
    shore=A('MULTIPLY_ADD',-34,77,r,-15,14.86,clamp=True)
    dist=N('VectorMath',-1420,-255,args={0:geo});dist.operation='LENGTH'
    dist=A('MULTIPLY',-1215,-258,dist.outputs['Value'],.205)
    wave=N('Value',-1193,-489,'Radial impulse').outputs[0]
    scalar(wave,'default_value',[(0,-.65),(20,-.65),(21,.01),(26,.49),(34,.91),(48,1.5),(63,1.5),(65,-.36),(70,-.36),(77,.016),(83,.59),(92,1.4),(125,1.4),(126,-.42),(137,-.42),(138,0),(144,.52),(154,1.37),(329,1.37)])
    wav=A('SUBTRACT',-971,-279,dist,wave)
    offset=A('MULTIPLY_ADD',-963,-475,lacing,.165,-.09)
    front=A('ABSOLUTE',-538,-316,A('ADD',-752,-293,wav,offset))
    pulse=A('MULTIPLY_ADD',-317,-315,front,-5.91,1.,clamp=True)
    amp=N('Value',-55,-506,'Thaw').outputs[0]
    scalar(amp,'default_value',[(0,0),(2,.38),(11,.74),(18,.59),(20,.59),(21,1),(233,1),(264,.85),(286,.56),(312,.0)])
    cover=A('MULTIPLY',380,94,A('MULTIPLY',182,106,shore,thick),amp,clamp=True)
    q=A('MULTIPLY_ADD',168,526,rim,.183,A('MULTIPLY_ADD',-154,705,tone,.722,-.048))
    q=A('MULTIPLY_ADD',377,484,pulse,.412,q)
    pal=g.ramp(570,538,q,[(.05,'0c223e'),(.22,'142f51'),(.377,'255677'),(.51,'4a9dbc'),(.68,'9adce9'),(.85,'edffff')],'Permafrost')
    strength=A('MULTIPLY_ADD',517,-280,pulse,.881,.104)
    # Low relief and a genuine shadow-receiving surface.
    bump=N('Bump',568,25,'Granular frost',{'Height':tone,'Strength':.197,'Distance':.017})
    body=N('BsdfPrincipled',905,428,'Thin ice',{'Base Color':pal,'Roughness':.464,'IOR':1.27,'Specular IOR Level':.17,'Emission Color':pal,'Emission Strength':strength,'Normal':bump.outputs[0]})
    transparent=N('BsdfTransparent',935,673)
    mix=N('MixShader',1266,533,args={0:cover,1:transparent.outputs[0],2:body.outputs[0]})
    N('OutputMaterial',1497,538,args={0:mix.outputs[0]})
    iceplate.cycles.emission_sampling='NONE'
    rnd=random.Random(553);u=rnd.uniform
    # The sheet grows in lobes toward each spur. Additional front after the split.
    radii=[];count=144;vs=[(0,0,.012)];uvs=[(0,0)];fs=[]
    for i in range(count):
        a=i/count*2*pi
        m=3.08+.23*cos(7*a+2)+.22*cos(12*a+1)
        reach=0
        for x,y,t,_,_ in nodes:
            diff=math.atan2(sin(a-math.atan2(y,x)),cos(a-math.atan2(y,x)))
            length=math.hypot(x,y)
            m=max(m,(length+.961)*exp(-diff**2/.082))
            reach=max(reach,3.56*exp(-diff**2/.014))
        m=min(4.89,m+u(-.107,.207))
        radii.append((a,m,reach))
    for j,scale0 in enumerate([.32,.71,.915,1.]):
        for i,(a,m,_) in enumerate(radii):
            vs.append(tuple(ground(cos(a),sin(a))*m*scale0+Z*(.01+u(.001,.013))))
            uvs.append((scale0,i/count))
            k=1+j*count+i;l=1+j*count+(i+1)%count
            fs.append((0,k,l) if j==0 else (k-count,k,l,l-count))
    me=bpy.data.meshes.new('Frozen ground  /  growth bands');me.from_pydata(vs,[],fs);me.materials.append(iceplate);me.update()
    uv=me.uv_layers.new(name='Perimeter')
    for lp in me.loops:uv.data[lp.index].uv=uvs[lp.vertex_index]
    ob=bpy.data.objects.new('Dendrites   /   three fronts',me);surface.objects.link(ob);gate(ob,1,311)
    basis=ob.shape_key_add(name='Aftershock')
    ref=[v.co.copy() for v in basis.data]
    ks=[(1,.33,.0),(10,1.32,.28),(16,.858,.14),(18,.432,.04),(21,.779,.64),(23,1.785,1.31),(27,2.584,1.15),(31,2.96,1.04),(41,3.678,.603),(51,4.106,.414),(61,4.31,.34),(77,4.31,.34),(84,4.51,.291),(134,4.51,.291),(138,4.51,.291),(148,5.4,0),(218,5.4,0),(247,4.197,.18),(272,3.25,.46),(288,2.05,.46),(309,.279,.11)]
    for idx,(time,span,jag) in enumerate(ks):
        sh=ob.shape_key_add(name='Wave %03d'%time)
        for i,pt in enumerate(sh.data):
            if not i:continue
            a,m,reach=radii[(i-1)%count]
            noise=.37*cos(4*a-1)+.24*sin(a*13)+.34*sin(9*a+1)+.13*sin(29*a)
            limit=m*(.914 if time<80 else (.943 if time<140 else 1))
            sz=max(.104,min(limit,span+jag*(noise+reach*.212)))
            pt.co=Vector((ref[i].x*sz/m,ref[i].y*sz/m,ref[i].z))
        scalar(sh,'value',[(ks[idx-1][0] if idx else 0,0),(time,1),(ks[idx+1][0] if idx+1<len(ks) else 312,0)])
    motion(gale,curl,fog,edge)

def motion(gale,curl,fog,edge):
    air=coll('06    Glacier wind',field);snow=coll('07    Powder',field)
    rng=random.Random(713);u=rng.uniform
    def brush(name,points,width,normal,paint):
        n=len(points)-1
        obj=strip(air,name,points,[max(.001,width*(.16+sin(pi*i/n)**.655)*u(.84,1.18)) for i in range(n+1)],normal,paint)
        uv=obj.data.uv_layers.new(name='Brush')
        for lp in obj.data.loops:
            k=lp.vertex_index;uv.data[lp.index].uv=(k//2/n,k%2)
        obj.visible_glossy=False;obj.visible_transmission=False;obj.visible_diffuse=False
        return obj
    def pose(obj,keys):
        gate(obj,keys[0][0],keys[-1][0])
        for t,p,s,a in keys:
            key(obj,'location',t,p);scale(obj,t,s);key(obj,'rotation_euler',t,(0,0,a))
    # Incoming brush streams travel along independent rising and diving arcs.
    for j in range(15):
        a=j*2.399;d=xy(a);side=Z.cross(d);lift=u(.29,1.3);bend=u(.11,.71)
        radius=u(2.1,4.27);h=u(.119,.372)
        pts=[d*(radius*t)+side*(bend*t*sin(4*t+j*.264))+Z*(.025+lift*t*t+.14*sin(t*pi)) for t in [i/12 for i in range(13)]]
        b=brush('Undertow',pts,h,eye if j%3 else Z,gale if j%4==0 else curl)
        st=j%7+1
        pose(b,[(st,d*.78,.014,0),(st+3,d*.437,.689,.092),(11,d*.31,.944,.174),(14,d*.28,.784,.276),(17,d*.109,.34,.415),(18,d*.025,.14,.577),(20,d*.025,.14,.577),(21,d*.03,.011,.66)])
    # Two attack waves; moments of force are separated by long gliding tails.
    def wake(count,frame,duration,extent,origin,kind):
        for j in range(count):
            a=j*2.399+u(-.185,.185);d=xy(a);l=Z.cross(d)
            g=kind=='floor';split=kind=='split'
            h=u(.081,.61) if g else (u(-.31,.29) if split else u(.39,1.01))
            v=d+Z*h;bias=u(-.79,.79);rad=u(.65,1.08)*extent;w=u(.109,.367)
            pts=[-v*t*rad*.64+l*(bias*t*(1-t)*3)+Z*(.26*sin(pi*t)) for t in [i/9 for i in range(10)]]
            b=brush('Raking spray',pts,w,eye if j%3 else Z,[curl,gale,edge,gale,fog][j%5])
            start=frame+j%4;duration1=duration+j%6
            pose(b,[(start,origin,.008,0),(start+2,origin+v*rad*.39,.596,0),
                (start+5,origin+v*rad*.816,1.023,.015),(start+8,origin+v*rad*.963,.779,.033),
                (start+duration1-3,origin+v*rad*1.049,.093,.061),(start+duration1,origin+v*rad*1.078,.014,.079)])
    wake(21,21,16,4.46,Z*.073,'floor')
    wake(18,74,18,3.69,Z*.08,'tower')
    wake(18,78,22,4.09,Z*.04,'floor')
    wake(23,138,18,3.16,Vector((.53,-.183,2.365)),'split')
    wake(15,141,24,4.4,Z*.069,'floor')
    # Torn fronts of frost with outward lip. They leave intervening gaps.
    for t0,push,n in [(21,1.,8),(78,.861,6),(138,1.055,8)]:
        for j in range(n):
            a=2*pi*j/n+u(-.19,.19)
            rad=u(3.11,4.26)*push;phi=u(.263,.531);rise=u(.146,.455)
            pts=[xy(a+t*phi)*(rad*(1-.141*t*t+.017*sin(t*6)))+Z*(.137+rise*math.exp(-3*t*t)) for t in [(i-7)/7 for i in range(15)]]
            b=brush('Shearing lip',pts,u(.142,.339),eye if j%2 else Z,gale if j%3 else curl)
            f=t0+j%3
            pose(b,[(f,Z*.01,.061,0),(f+4,Z*.01,.697,.043),(f+8,Z*.01,.961,.099),(f+11,-Z*.061,1.052,.115),(f+17,-Z*.86,1.083,.181)])
            thin=b.shape_key_add(name='Sweep');thin=b.shape_key_add(name='Fade')
            for i,v in enumerate(thin.data):v.co=pts[i//2]
            scalar(thin,'value',[(f,1),(f+3,.03),(f+8,.406),(f+14,1)])
    # Re-compress the center for a second wind-up before the large cut.
    for j in range(12):
        a=j*2.4;d=xy(a)
        pts=[xy(a+t*.94)*(.77+1.29*t)+Z*(.06+t*.53+.25*sin(t*pi)) for t in [k/10 for k in range(11)]]
        b=brush('Intake',pts,u(.109,.214),eye,curl if j%3 else gale)
        f=55+j%6
        pose(b,[(f,d*.32,.04,0),(f+4,d*.18,1.,.12),(65,d*.079,.731,.61),(68,Z*.081,.211,1.21),(71,Z*.294,.019,1.35)])
    # Slow vapor stays below the facets and drifts across the elongated frozen channels.
    for j in range(54):
        a=j*2.399;d=xy(a);s=Z.cross(d)
        f=[6,24,44,77,96,117,145,162,199,241,265,278][j%12]+j%8
        end=min(328,f+int(u(43,83)));dist=u(.51,3.1) if f>22 else u(.31,1.04)
        height=u(.14,.54);span=u(.73,1.596)
        pts=[s*t*span+d*.323*(1-t*t)+Z*(.115+.116*sin(4*t+a)) for t in [(i-6)/6 for i in range(13)]]
        b=brush('Low spindrift',pts,height,eye,fog if j%5 else curl)
        pose(b,[(f,d*dist,.01,0),(f+(end-f)*.22,d*(dist+.176)+Z*.14,.633,.043),(f+(end-f)*.57,d*(dist+.463)+s*.284+Z*.165,1.02,.221),(end-6,d*(dist+.712)+s*.44,.337,.32),(end,d*(dist+.752)+s*.51,.011,.432)])
    # Crystal luminosity and real vertex seams. Only the three removable pieces flare.
    for j,shell in enumerate(chips[1:]):
        glowing=ice.copy();glowing.name='Boreal Glaze   /   charged band '+str(j+1)
        shell.data.materials[0]=glowing
        strength=glowing.node_tree.nodes['02   Painted body'].inputs['Emission Strength']
        scalar(strength,'default_value',[(120,.146),(126+j,.16),(131+j,.994),(135,3.18),(137,3.18),(139,6.8),(144,.77),(153,.146)])
        # Branch along adjacent actual surface vertices.
        loc=Vector((.14,-.022,0))
        for k in (3,6,9):
            pts=[loc+shell.data.vertices[i].co+Vector((.004,-.016,.007)) for i in (k-2,k-1,k,14+k+1,14+k+2)]
            b=strip(burst,'Spreading fracture',pts,[.001,.009,.013,.015,.002],eye,bright)
            gate(b,126+j,138)
            b.shape_key_add(name='Fault');th=b.shape_key_add(name='Closed')
            for z,v in enumerate(th.data):v.co=pts[z//2]
            scalar(th,'value',[(126+j,1),(130+j,.865),(135,.05),(138,.02)])
    for j,o in enumerate(chain.objects):
        if 'strike' not in o:continue
        om=o.data.shape_keys.key_blocks['Impulse']
        for f in (78+j%5,143+j%6):
            scalar(om,'value',[(f-2,0),(f,1),(f+4,.0)])
    for o in parts[:4]:
        scalar(o.data.shape_keys.key_blocks['Impulse'],'value',[(137,0),(139,.524),(143,0)])
    # Contact-launched powder. Variations in gravity separate chunks from slow scintillation.
    for i in range(163):
        event=i%6;a=i*2.399;d=xy(a);r=u(.012,.042)
        if event==0:
            begin=i%9+1;end=20;pos=d*u(1.26,3.763)+Z*u(.04,.51)
        elif event==1:
            x,y,f,_,_=nodes[i%len(nodes)];pos=ground(x,y);begin=f+i%5;end=begin+int(u(18,38))
        elif event==2:
            begin=76+i%6;end=begin+int(u(23,51));pos=xy(a)*u(.22,1.34)+Z*.12
        elif event==3:
            piece=chips[1+i%3];pos=piece.data.vertices[i%len(piece.data.vertices)].co+Vector((.14,-.022,0));begin=138;end=begin+int(u(35,72))
        elif event==4:
            src=parts[i%len(parts)]
            if src==parts[4]:src=parts[0]
            begin=int(src['recede']);end=min(322,begin+int(u(41,81)))
            pos=src.location+src.data.vertices[-1].co
        else:
            x,y,f,_,_=nodes[i%len(nodes)]
            begin=96+i%89;end=begin+int(u(35,67));pos=ground(x,y)+Z*.16
        o=forms.mount(snow,arc if i%4 else bright,'Ice dust %03d'%i,('flake',0,0,r*1.456,r*.43,0,r*.54,r*.582,18,1),330+i)
        gate(o,begin,end)
        reach=u(.5,1.8) if event!=3 else u(1.13,3.77)
        lift=u(.13,.693) if event in (4,5) else u(.718,2.24)
        for t in (0,.19,.44,.72,.9,1):
            tm=begin+(end-begin)*t
            p=pos+d*reach*(1-(1-t)**1.845);p.z=max(.022,pos.z*(1-t*t)+lift*(4*t*(1-t)))
            if not event:p=pos*(1-t**2.4)+Z*.316*t+d.cross(Z)*sin(pi*t)*.22
            key(o,'location',tm,p);key(o,'rotation_euler',tm,(4*t,a+3*t,j+t*5))
            scale(o,tm,.024+.98*max(0,sin(t*pi))**.487)
