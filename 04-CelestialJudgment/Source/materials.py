"""Celestial Judgment shaders. Form first: density, depth and shading carry the look, bloom does not.
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy
from nodes import G,V,layout,lin,PAL

# Each family owns its colours
IVORY='#FFF6D6';GOLD='#F5CB68';AMBER='#D99A35';BRONZE='#93622C';SKY='#B9D5F5';WHITE='#FFFDF4';UMBER='#3B2412';DUSK='#4E6F99';NIGHT='#1B2A44'

def new(name,shadow=True):
    m=bpy.data.materials.new(name);m.surface_render_method='DITHERED';m.use_transparent_shadow=shadow;m.node_tree.nodes.clear();return m,G(m.node_tree)
def out(m,g,col,strength,alpha,gloss=0.,rough=.2):
    e=g.node('ShaderNodeEmission');g.put(e.inputs[0],col);g.put(e.inputs[1],strength);t=g.node('ShaderNodeBsdfTransparent');o=g.node('ShaderNodeOutputMaterial');b=e
    if gloss:
        q=g.node('ShaderNodeBsdfGlossy');q.inputs['Roughness'].default_value=rough;q.inputs['Color'].default_value=(gloss,gloss,gloss,1);b=g.node('ShaderNodeAddShader');g.links.new(e.outputs[0],b.inputs[0]);g.links.new(q.outputs[0],b.inputs[1])
    x=g.node('ShaderNodeMixShader');g.put(x.inputs[0],g.sat(alpha));g.links.new(t.outputs[0],x.inputs[1]);g.links.new(b.outputs[0],x.inputs[2]);g.links.new(x.outputs[0],o.inputs[0]);layout(m.node_tree);return m
def obj(g):return V(g,g.node('ShaderNodeTexCoord').outputs['Object'])
def geo(g):
    n=g.node('ShaderNodeNewGeometry');return V(g,n.outputs['Position']),V(g,n.outputs['Normal']),V(g,n.outputs['Incoming'])
def local(g,v):
    n=g.node('ShaderNodeVectorTransform',vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT');g.put(n.inputs[0],v);return V(g,n.outputs[0])
def grazing(g,N,I,k=1.):return g.sat(1-g.abs(g.vm('DOT_PRODUCT',N,I)))**k
def gone(g,P,scale=2.2,soft=.05,order=None):
    """dissolve 0..1 with a bright consuming border."""
    d=g.prop('dissolve');f=(g.noise(P,scale,3.,.55)-.5)*1.5+.5
    if order is not None:f=(1-order)*.60+f*.40       # condenses from guard to tip and leaves the other way
    th=d*1.5-.25;c=g.ss(th,th+soft,f);return c,c*(1-g.ss(th+soft*.5,th+soft+(.02 if order is not None else .15),f))*g.ss(0.,.06,d)*(.55 if order is not None else 1.)
def sheen(g,N,I):
    """Two soft cards reflected by every plane. This is what makes facets read without a light rig."""
    r=g.vm('REFLECT',g.vm('SCALE',I,scale=-1.),N);x,y,z=g.xyz(r);return g.ss(.15,.62,z*.8-x*.55)*.75+g.ss(.50,.90,x*.75+z*.25)*.45

def blade():
    """Crystal of light: flow sampled at three depths behind the surface, cool where it is thin, ivory where it is dense."""
    m,g=new('CJ2 Divine Blade');P=obj(g);W,N,I=geo(g);t=g.time();e=g.attr('edge');a=g.attr('along');ch=g.prop('charge');Il=local(g,I)
    def deep(d,w):
        x,y,z=g.xyz(g.vm('SUBTRACT',P,g.vm('SCALE',Il,scale=d)));return g.noise(g.vec(x*3.1,y*3.1,z*.62+t*(.55+d*2.)),1.75,4.,.58,dist=.5)*w
    n=deep(.0,.42)+deep(.16,.34)+deep(.36,.24);dens=g.ss(.30,.68,n+(1-e)*.12+ch*.05)
    s=sheen(g,N,I);f=grazing(g,N,I,2.2)
    col=g.ramp(dens,[(0,NIGHT),(.28,DUSK),(.52,'#9FB2C6'),(.76,'#E9DDBB'),(1,WHITE)])
    bev=g.ss(.70,.82,e);col=g.mix(col,g.ramp(s,[(0,BRONZE),(.45,GOLD),(1,WHITE)]),bev*.72)        # cutting bevel is gold, body is not
    c,b=gone(g,P,order=a);col=g.mix(col,g.rgb(WHITE),g.sat(b+g.ss(.10,.0,e)*.8));col=g.mix(col,g.rgb(SKY),f*.45*(1-bev))
    st=(.26+dens*.55+s*.40+bev*.22+g.ss(.10,.0,e)*.40+f*.12)*(1+ch*.25)*g.prop('gain')+b*1.8
    return out(m,g,col,st,(.80+dens*.18+bev*.15+s*.1)*c)
def core():
    m,g=new('CJ2 Core');P=obj(g);W,N,I=geo(g);c,b=gone(g,P,2.2,.12,g.attr('along'));return out(m,g,g.mix(g.rgb(WHITE),g.rgb(SKY),grazing(g,N,I,1.6)*.6),(1.7+g.prop('charge')*1.3)*g.prop('gain'),c)
def plane():
    """The great blade: light poured into a thin sheet. Dense against the crystal, clear in the middle, held by a bright hem."""
    m,g=new('CJ2 Light Plane',False);P=obj(g);W,N,I=geo(g);t=g.time();e=g.attr('edge');a=g.attr('along');f=grazing(g,N,I,1.5);ch=g.prop('charge');x,y,z=g.xyz(P);ax=g.abs(x)
    fib=g.noise(g.vec(ax*5.5+z*.55,3.,z*.50+t*1.1),2.1,4.,.60,dist=.25);big=g.noise(g.vec(ax*1.6,7.,z*.55+t*.7),1.7,3.,.5,dist=.6)
    hem=g.ss(.955,.99,e);root=g.ss(.40,.0,e);out_=g.ss(.45,1.,e);dens=g.sat(root*.50+out_*.46+g.ss(.40,.68,fib)*.34+g.ss(.40,.70,big)*.28-.06+ch*.10)
    col=g.mix(g.ramp(dens,[(0,UMBER),(.22,BRONZE),(.48,AMBER),(.74,GOLD),(1,IVORY)]),g.ramp(dens,[(0,NIGHT),(.45,DUSK),(1,SKY)]),g.ss(.75,.15,g.abs(e-.42)*2.4)*.55)
    c,b=gone(g,P,1.6,.16,a);col=g.mix(col,g.rgb(WHITE),g.sat(hem*.55+b*.7))
    return out(m,g,col,(.42+dens*.72+hem*.40)*g.prop('gain')+b*.9,(dens*.80+.20+hem*.45+f*.12)*g.ss(0.,.035,a)*c)
def mantle():
    """Guard planes: old gold with an ivory leading edge; the upper side dissolves into cool fibres."""
    m,g=new('CJ2 Mantle');P=obj(g);W,N,I=geo(g);t=g.time();e=g.attr('edge');a=g.attr('along');tn=g.attr('tint')
    fib=g.noise(g.vec(a*1.5-t*.22,e*6.5,tn*5.),2.2,4.,.6);s=sheen(g,N,I);f=grazing(g,N,I,1.8);lead=g.ss(.10,.035,e);
    tone=g.sat(s*.42+g.ss(.30,.72,fib)*.45+(1-e)*.34-.16)
    warm=g.ramp(tone,[(0,UMBER),(.26,BRONZE),(.54,AMBER),(.80,GOLD),(1,IVORY)]);cool=g.ramp(tone,[(0,NIGHT),(.45,DUSK),(.9,SKY),(1,WHITE)])
    col=g.mix(warm,cool,g.sat(tn+g.ss(.60,1.,e)*.75));c,b=gone(g,P,2.2,.12,a);col=g.mix(col,g.rgb(WHITE),g.sat(lead*.9+b))
    al=g.ss(1.02,.50,e+(fib-.5)*.9)*g.lerp(.98,.72,tn)+lead;return out(m,g,col,(.34+tone*.74+lead*.75+f*.10)*g.prop('gain')+b*.5,al*c)
def grip():
    m,g=new('CJ2 Grip');P=obj(g);W,N,I=geo(g);s=sheen(g,N,I);x,y,z=g.xyz(P);c,b=gone(g,P);tw=g.ss(.86,.95,g.sin(z*38.+g.m('ARCTAN2',y,x)))
    return out(m,g,g.mix(g.ramp(s,[(0,UMBER),(.4,BRONZE),(.9,GOLD)]),g.rgb(IVORY),g.sat(tw*.7+b)),(.40+s*.6+tw*.4)*g.prop('gain'),c)
def shell():
    m,g=new('CJ2 Blade Body',False);P=obj(g);W,N,I=geo(g);t=g.time();a=g.attr('along');x,y,z=g.xyz(P);f=grazing(g,N,I,2.6)
    n=g.noise(g.vec(x*1.2,y*1.2,z*.40-t*.9),1.9,4.,.6,dist=.8);d=g.ss(.46,.70,n+f*.12)
    return out(m,g,g.mix(g.rgb(SKY),g.rgb(GOLD),g.ss(.5,.75,n)),.65,(f*.30+d*f*.35)*g.ss(0.,.16,a)*g.ss(1.,.72,a)*g.prop('gain'))

def veil():
    """Sheet of light. Folds seen edge-on gather density; the hem is hard, the far side tears open."""
    m,g=new('CJ2 Veil',False);W,N,I=geo(g);t=g.time();e=g.attr('edge');a=g.attr('along');w=g.attr('win');tn=g.attr('tint');f=grazing(g,N,I,1.3);sd=g.prop('seed')
    fib=g.noise(g.vec(a*1.5-t*.7,e*5.5,sd),1.9,2.,.5);big=g.noise(g.vec(a*3.0-t*.55,e*1.7,sd+4.),1.7,3.,.55,dist=.7)
    dens=g.sat(f*.50+g.ss(.36,.70,big)*.52+g.ss(.44,.72,fib)*.34+.02)
    hem=g.ss(.045,.008,e);tear=g.ss(1.02,.48,e+(big-.5)*1.0+(fib-.5)*.5)
    body=g.ramp(dens,[(0,DUSK),(.26,SKY),(.50,IVORY),(.74,GOLD),(1,AMBER)]);gold=g.ramp(dens,[(0,UMBER),(.25,BRONZE),(.50,AMBER),(.75,GOLD),(1,IVORY)])
    al=(dens*.82+.16+hem*.6)*tear*g.ss(.0,.30,w)*g.ss(1.,.86,w)*g.prop('gain')
    return out(m,g,g.mix(g.mix(body,gold,tn),g.rgb(WHITE),hem*.8),.46+dens*.50+hem*.6,al)

def crown():
    """Crown of force: every tongue is a lit plane. Gold is packed at the foot, the middle clears, the hem stays sharp."""
    m,g=new('CJ2 Crown',False);W,N,I=geo(g);t=g.time();e=g.attr('edge');a=g.attr('along');id=g.attr('tint');f=grazing(g,N,I,1.6);er=g.prop('erode')
    x,y,z=g.xyz(obj(g));fib=g.noise(g.vec(e*2.2+id*40.,id*17.,a*1.15-t*1.6),2.1,4.,.62,dist=.3);big=g.noise(g.vec(x*1.2,y*1.2,a*1.5-t*.9),1.6,3.)
    hem=g.ss(.90,.985,e)*g.ss(0.,.18,a);spine=g.ss(.10,.0,e)*g.ss(1.,.3,a);foot=g.ss(.62,.0,a);dens=g.sat(foot*.42+g.ss(.36,.68,fib)*.44+g.ss(.38,.70,big)*.26+f*.12+spine*.16+e*.10-.06)
    warm=g.ramp(dens,[(0,UMBER),(.24,BRONZE),(.48,AMBER),(.74,GOLD),(1,IVORY)]);cool=g.ramp(dens,[(0,NIGHT),(.40,DUSK),(.80,SKY),(1,WHITE)])
    col=g.mix(warm,cool,g.sat(g.ss(.42,.95,a)*.80+g.prop('cool')));col=g.mix(col,g.rgb(WHITE),g.sat(hem*.60+foot*foot*.30));th=er*1.3-.2;hold=g.ss(th,th+.14,fib*.55+big*.35+(1-a)*.22)
    burn=hold*(1-g.ss(th+.14,th+.26,fib*.55+big*.35+(1-a)*.22))*g.ss(.0,.15,er);al=(dens*.80+.22+hem*.50)*hold*g.prop('gain')
    return out(m,g,g.mix(col,g.rgb(IVORY),burn*.6),.44+dens*.80+hem*.40+burn*.6,al)
def dome():
    """Only the silhouette of the pressure shell is visible; its face stays clear."""
    m,g=new('CJ2 Pressure Dome',False);P=obj(g);W,N,I=geo(g);x,y,z=g.xyz(P);f=grazing(g,N,I,2.4);n=g.noise(g.vec(x*2.4,y*2.4,z*2.4),1.6,3.);er=g.prop('erode');h=g.ss(er,er+.25,n*.7+f*.35)
    return out(m,g,g.mix(g.ramp(f,[(0,AMBER),(.4,GOLD),(.8,IVORY),(1,WHITE)]),g.rgb(SKY),g.ss(.15,.9,z)*.6),.6+f*.9,(f*.95+.05)*h*g.ss(0.,.06,z)*g.prop('gain'))

def crystal(inst=False):
    """Clear light crystal. Colour lives in planes: cool body, warm root, white ridge."""
    m,g=new('CJ2 Crystal'+(' Airborne' if inst else ''));P=obj(g);W,N,I=geo(g);a=g.attr('along');Il=local(g,I);t=g.time()
    life=g.attr('f_life','INSTANCER') if inst else None;sd=g.attr('f_seed','INSTANCER') if inst else g.prop('seed')
    q=g.vm('SUBTRACT',P,g.vm('SCALE',Il,scale=.16));x,y,z=g.xyz(q);n=g.noise(g.vec(x*2.6,y*2.6+sd*9.,z*1.1-t*.10),1.9,3.,.55,dist=1.1);vein=g.ss(.055,.0,g.abs(n-.5))
    s=sheen(g,N,I);f=grazing(g,N,I,1.6);plane=g.fract(g.vm('DOT_PRODUCT',N,(2.3,3.7,4.1))+sd*3.)
    tone=g.sat(plane*.42+s*.55+f*.25);cool=g.ramp(tone,[(0,NIGHT),(.30,DUSK),(.62,SKY),(1,WHITE)]);warm=g.ramp(tone,[(0,BRONZE),(.30,AMBER),(.6,GOLD),(1,WHITE)])
    col=g.mix(cool,warm,g.ss(.62,.05,a+(sd-.5)*.5));col=g.mix(col,g.rgb(WHITE),vein*.55)
    if inst:
        gn=g.ss(.58,1.,life);nn=g.noise(P,3.5,2.);c=g.ss(gn*1.2-.2,gn*1.2-.1,nn);b=c*g.ss(gn*1.2+.05,gn*1.2-.1,nn)*g.ss(.58,.7,life);k=1.+g.exp(life*-10.)*.8
    else:c,b=gone(g,P,2.6,.10,a);b=b*.35;k=g.prop('gain')
    col=g.mix(col,g.rgb(WHITE),b);return out(m,g,col,(.28+tone*.95+vein*.50+g.ss(.40,.0,a)*.55)*k+b*1.5,(.52+tone*.40+vein*.3+f*.2)*c,.22,.12)

def inlay():
    """Ground panels: light fills each plane from the root, like glass set into the floor."""
    m,g=new('CJ2 Ground Inlay',False);W,N,I=geo(g);t=g.time();e=g.attr('edge');a=g.attr('along');d=g.attr('draw');age=g.attr('age');tn=g.attr('tint');x,y,z=g.xyz(W)
    n=g.noise(g.vec(x,y,t*.22),1.5,3.,.55,dist=.6);rim=g.ss(.80,.95,e);fill=g.ss(.0,.35,age);pulse=g.exp(g.abs(d-g.prop('pulse'))*-9.)
    tone=g.sat(n*.60+(1-a)*.28+pulse*.55-.10);col=g.mix(g.ramp(tone,[(0,UMBER),(.35,BRONZE),(.62,AMBER),(.88,GOLD),(1,IVORY)]),g.ramp(tone,[(0,NIGHT),(.5,DUSK),(1,SKY)]),tn*.8)
    c,b=gone(g,W,1.3,.10);return out(m,g,g.mix(col,g.rgb(IVORY),rim*.45),.32+tone*.60+rim*.25+pulse*.35,(.18+tone*.55+rim*.35+pulse*.3)*fill*c*g.prop('gain'))
def mote():
    m,g=new('CJ2 Mote',False);life=g.attr('f_life','INSTANCER');k=g.attr('f_tint','INSTANCER');return out(m,g,g.mix(g.rgb(GOLD),g.rgb(SKY),k),1.25,g.ss(1.,.6,life))

def atmosphere():
    """One volume: a thin haze that catches real lamps, and the column of rising light."""
    m=bpy.data.materials.new('CJ2 Atmosphere');m.node_tree.nodes.clear();g=G(m.node_tree);W=V(g,g.node('ShaderNodeNewGeometry').outputs['Position']);x,y,z=g.xyz(W);t=g.time();r=g.vm('LENGTH',g.vec(x,y,0.))
    n=g.noise(g.vec(x*.55,y*.55,z*.40-t*.12),1.2,3.,.55);haze=g.ss(6.6,1.5,r)*g.ss(7.5,1.,z)*(.35+n)*g.prop('haze')
    s=g.node('ShaderNodeVolumeScatter');s.inputs['Color'].default_value=(.86,.90,1.,1);g.put(s.inputs['Density'],haze);s.inputs['Anisotropy'].default_value=.25
    R=g.prop('radius');top=g.prop('height');q=g.noise(g.vec(x*2.4+g.sin(z*.8+t*2.)*.35,y*2.4+g.cos(z*.8+t*2.)*.35,z*.42-t*2.3),1.5,4.,.6,dist=.4)
    rr=(r-g.prop('ring'))/.42;swl=g.noise(g.vec(x*1.5,y*1.5,z*1.1-t*1.4),1.5,4.,.62,dist=.8);ring=g.exp(rr*rr*-1.)*g.ss(.36,.66,swl)*g.ss(1.,.1,z/g.prop('ringh'))*g.prop('ringp')
    col=g.exp((r/R)*(r/R)*-1.9)*g.ss(.40,.66,q+g.exp((r/R)*-3.)*.12)*g.ss(1.02,.35,z/top)*g.prop('column')
    e=g.node('ShaderNodeEmission');g.put(e.inputs[0],g.mix(g.rgb(GOLD),g.rgb(IVORY),g.exp((r/R)*-1.2)));g.put(e.inputs[1],col+ring)
    a=g.node('ShaderNodeAddShader');o=g.node('ShaderNodeOutputMaterial');g.links.new(s.outputs[0],a.inputs[0]);g.links.new(e.outputs[0],a.inputs[1]);g.links.new(a.outputs[0],o.inputs['Volume']);layout(m.node_tree);return m

def floor(bg):
    """Viewport backdrop plus a real, slightly polished surface."""
    m,g=new('CJ2 Ground');W,N,I=geo(g);x,y,z=g.xyz(W);n=g.noise(W,.8,4.,.55);k=g.noise(W,7.,3.,.6);line=lambda c,w:g.ss(w,w*.35,g.abs(g.fract(c+.5)-.5));far=g.ss(46.,6.,g.vm('LENGTH',g.vec(x,y,0.)))
    c=g.node('ShaderNodeRGB',label='Viewport backdrop');c.outputs[0].default_value=(*bg,1);col=g.mix(V(g,c.outputs[0]),(.135,.135,.135,1),g.max(line(x,.016),line(y,.016))*far*.42)
    col=g.mix(col,(.48,.021,.055,1),g.ss(.020,.007,g.abs(y))*far*.65);col=g.mix(col,(.16,.42,.006,1),g.ss(.020,.007,g.abs(x))*far*.65)
    # the floor answers the script: grain and scratches light up along the rays, cool light pools between them
    import energy as E;r=g.vm('LENGTH',g.vec(x,y,0.));th=g.m('ARCTAN2',y,x);lobe=g.ss(.10,1.,g.cos((th-E.PHASE)*E.RAYS));rq=g.max(r,.05);grit=g.noise(g.vec(x/rq*26.,y/rq*26.,r*.9),1.,4.,.65);fr=g.prop('front');reach=g.ss(fr+.15,fr-.9,r)*g.exp(r*-.30);edge=g.exp(g.abs(r-fr)*-1.3)*g.ss(0.,.8,fr)
    warm=(lobe*.75+.18)*reach+edge*.16;coolp=(1-lobe)*reach*.40;tex=.10+g.ss(.44,.70,grit)*1.0;k_=g.prop('energy')
    glow=g.node('ShaderNodeEmission');g.put(glow.inputs[0],g.mix(g.rgb('#FFD384'),g.rgb(SKY),coolp/(warm+coolp+.001)));g.put(glow.inputs[1],(warm+coolp)*tex*k_)
    e=g.node('ShaderNodeEmission');g.put(e.inputs[0],col);g.put(e.inputs[1],1-g.prop('dim'));b=g.node('ShaderNodeBsdfPrincipled');g.put(b.inputs['Base Color'],g.mix((.055,.057,.064,1),(.115,.115,.12,1),n*.7+k*.3));g.put(b.inputs['Roughness'],.20+n*.22+k*.08);b.inputs['Specular IOR Level'].default_value=.55
    a=g.node('ShaderNodeAddShader');o=g.node('ShaderNodeOutputMaterial');a2=g.node('ShaderNodeAddShader');g.links.new(e.outputs[0],a2.inputs[0]);g.links.new(glow.outputs[0],a2.inputs[1]);g.links.new(a2.outputs[0],a.inputs[0]);g.links.new(b.outputs[0],a.inputs[1]);g.links.new(a.outputs[0],o.inputs[0]);layout(m.node_tree);return m
