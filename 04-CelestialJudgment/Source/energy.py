"""Celestial Judgment energy: meshes, moving wave geometry and additive light shaders.
Energy adds light and only partly covers what is behind it, so it never reads as film, glass or cloth.
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy,math
import numpy as np
from math import pi,tau,sin,cos
import forms as F,rigs as R,materials as MT
from materials import geo,obj,grazing,IVORY,GOLD,AMBER,BRONZE,SKY,WHITE,UMBER,DUSK,NIGHT
from nodes import G,V,layout,lin

WARM=[(0,'#2E2210'),(.16,'#7E602C'),(.36,'#CBA556'),(.60,'#F0D592'),(.82,IVORY),(1,WHITE)]   # added light sums toward ivory, not toward orange
COOL=[(0,'#14233D'),(.30,'#5580B8'),(.62,SKY),(1,WHITE)]

# ------------------------------------------------------------------ output
def lit(name,cull=False):
    m=bpy.data.materials.new(name);m.surface_render_method='BLENDED';m.use_transparent_shadow=False;m.use_transparency_overlap=True;m.use_backface_culling=cull;m.node_tree.nodes.clear();return m,G(m.node_tree)
def add(m,g,col,strength,cover=0.):
    """Premultiplied light: emission is added, `cover` is how much of the scene behind is held back."""
    e=g.node('ShaderNodeEmission');g.put(e.inputs[0],col);g.put(e.inputs[1],g.max(strength,0.) if isinstance(strength,V) else strength);t=g.node('ShaderNodeBsdfTransparent');k=g.sat(1-cover) if isinstance(cover,V) else 1-cover
    if isinstance(k,V):g.put(t.inputs[0],g.vec(k,k,k))
    else:t.inputs[0].default_value=(k,k,k,1)
    a=g.node('ShaderNodeAddShader');o=g.node('ShaderNodeOutputMaterial');g.links.new(e.outputs[0],a.inputs[0]);g.links.new(t.outputs[0],a.inputs[1]);g.links.new(a.outputs[0],o.inputs[0]);layout(m.node_tree);return m
def ridge(g,n,w=.07):return g.ss(w,0.,g.abs(n-.5))

# ------------------------------------------------------------------ meshes
def disc(n=288,m=40):
    """Unit wave: direction on the circle, edge 0 front > 1 tail. Geometry Nodes gives it radius, height and breakup."""
    M=F.Mesh();U=np.linspace(0,1,m)**1.5;A=[[(cos(tau*k/n),sin(tau*k/n),0) for k in range(n+1)] for u in U];F.grid(M,A);M.a=[(float(U[i//(n+1)]),float(U[i//(n+1)]),float(U[i//(n+1)]),0.) for i in range(len(M.v))];return M
def curtain(seed,n=168,m=30,flare=.55,fold=.10,twist=.5):
    """Folded wall of force, unit radius and height."""
    f=F.noise1(seed,9,.5);h=F.noise1(seed+1,7,.6);M=F.Mesh();A=[]
    for i in range(m):
        t=i/(m-1);A.append([(lambda a,b:((1+flare*t**2.2+fold*f(a)*(.4+t))*cos(b),(1+flare*t**2.2+fold*f(a)*(.4+t))*sin(b),t*(1+.12*h(a))))(tau*k/n,tau*k/n+twist*t*t) for k in range(n+1)])
    return F.grid(M,A)
def tube(seed,n=72,m=40,fold=.13,twist=1.5,foot=.9):
    """Pillar sheet: folds spiral upward, the foot spreads on the ground."""
    f=F.noise1(seed,6,.5);M=F.Mesh();A=[]
    for i in range(m):
        t=i/(m-1);w=1+foot*math.exp(-t*30);A.append([(w*(1+fold*f(tau*k/n+twist*t))*cos(tau*k/n),w*(1+fold*f(tau*k/n+twist*t))*sin(tau*k/n),t) for k in range(n+1)])
    return F.grid(M,A)
def hemisphere(n=96,m=30):
    M=F.Mesh();A=[[(cos(tau*k/n)*cos(q),sin(tau*k/n)*cos(q),sin(q)) for k in range(n+1)] for q in np.linspace(0,pi/2-.01,m)];return F.grid(M,A)
def splinter(h=1.,w=.16,bend=.22,seed=0,pair=True):
    """Condensed light: a bowed lens-section blade with a smaller one held beside it, the same split idea as the sword.
    edge 0 hot inner side > 1 thin outer side."""
    r=np.random.default_rng(seed);M=F.Mesh()
    def leaf(h0,h1,wd,off,bd,sk):
        A=[];n=15
        for i in range(n):
            t=i/(n-1);s=min(t/.30,1)**.75*max(1-max(t-.30,0)/.70,0)**.86;x=bd*(1-(2*t-1)**2)+off;z=h0+(h1-h0)*t;hw=wd*s+.0015;d=hw*.42
            A.append([(x-hw*.42,0,z),(x-hw*.10,-d,z),(x+hw*.45,-d*.55,z),(x+hw,0,z),(x+hw*.45,d*.55,z),(x-hw*.10,d,z),(x-hw*.42,0,z)])
        b=len(M.v);F.grid(M,A,flip=True);E=(0,.28,.66,1,.66,.28,0);M.a[b:]=[(E[j%7],a[1],a[2],0.) for j,a in enumerate(M.a[b:])]
    leaf(0,h,w,0,bend,0)
    if pair:leaf(h*r.uniform(.18,.30),h*r.uniform(.66,.80),w*.42,-w*.72,bend*.74,0)
    c=h*.0
    return M

RAYS=7;PHASE=math.radians(-64.3)     # seven rays with a clear gap toward the camera
def motif():
    """Ground script: split blades of light running out from the contact, each with barbs peeling away. No circle closes it."""
    M=F.Mesh();r=np.random.default_rng(4)
    def stroke(P,W,tint,r_):
        P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.c_[-T[:,1],T[:,0]];b=len(M.v);F.grid(M,[[(*(p+n*w*v),0.) for v in(-1,-.5,0,.5,1)] for p,n,w in zip(P,N,W)],True);M.a[b:]=[(e,a,math.hypot(*M.v[b+i][:2])/r_,tint) for i,(e,a,_,_) in enumerate(M.a[b:])]
    def at(a,R,off):R=np.asarray(R,float);return np.c_[R*cos(a)-off*sin(a),R*sin(a)+off*cos(a)]
    for k in range(RAYS):
        a=PHASE+tau*k/RAYS;L=4.75 if k%2==0 else 4.25;s=np.linspace(0,1,30);R=.62+(L-.62)*s;w=np.interp(s,[0,.08,.20,.60,1],[.05,.13,.235,.135,.0])
        for sd in(-1,1):stroke(at(a,R,sd*(w*.5+.022)),w*.5+.002,0.,4.8)               # the two halves of the blade, slit between
        for R0,ln,op in((1.75,1.10,.44),(2.75,.85,.36)):
            for sd in(-1,1):t=np.linspace(0,1,14);x=R0+ln*t;o=sd*(.34+op*t**1.2*ln);stroke(at(a,x,o),.085*(1-t)**.7*np.minimum(1,t*6+.25)+.001,1.,4.8)
        b=a+tau/RAYS/2;L=2.55+.35*(k%3==1);s=np.linspace(0,1,18);stroke(at(b,.95+(L-.95)*s,0*s),np.interp(s,[0,.3,1],[.0,.150,.0])+.001,1.,4.8)
        t=np.linspace(0,1,9);stroke(at(b,L+.22+.46*t,0*t),.085*np.sin(pi*t)+.001,0.,4.8)
    return M
def fins():
    """Vertical planes of light standing on the rays: tall at the blade, gone before the tip."""
    M=F.Mesh()
    for k in range(RAYS*2):
        major=k%2==0;a=PHASE+tau*k/RAYS/2;L=3.3 if major else 1.9;H=4.4 if major else 2.6;A=[]
        for s in np.linspace(0,1,34):R=.95+L*s;h=H*((1-s)**1.25*.9+.02)*(.55+.45*min(1,s*7));A.append([((R+.22*h*v*v)*cos(a),(R+.22*h*v*v)*sin(a),h*v) for v in np.linspace(0,1,12)])
        b=len(M.v);F.grid(M,A);M.a[b:]=[(e,al,d,k/(RAYS*2)) for e,al,d,_ in M.a[b:]]
    return M

def comet(seed,n=56,m=64,fold=.07):
    """Wake of the fall: splits at the point, widest behind the guard, drawn out to nothing above. A meteor, not a bell."""
    f=F.noise1(seed,7,.5);M=F.Mesh();A=[]
    for i in range(m):
        t=(i/(m-1))**1.25;w=(t**.95*(1-t)**1.75)/.2807+.010;A.append([(w*(1+fold*f(tau*k/n+t*2.2))*cos(tau*k/n),w*(1+fold*f(tau*k/n+t*2.2))*sin(tau*k/n),t) for k in range(n+1)])
    return F.grid(M,A)
def bow(n=56,m=30):
    """Air and light compressed ahead of the point."""
    M=F.Mesh();A=[[((1.0*s**.52+.015)*cos(tau*k/n),(1.0*s**.52+.015)*sin(tau*k/n),s) for k in range(n+1)] for s in np.linspace(0,1,m)**1.4];return F.grid(M,A)

# ------------------------------------------------------------------ moving geometry
def wave():
    """Travelling front. Radius, crest and overhang all vary around the circle and keep changing while it runs."""
    t,g,i,o,ids=R.tree('CJ5 Wave',dict(Radius=('Float',1.),Width=('Float',1.),Height=('Float',1.),Seed=('Float',0.),Breakup=('Float',.12)))
    Rd,Wd,H,S,B=(V(g,i.outputs[k]) for k in('Radius','Width','Height','Seed','Breakup'));u=R.named(g,'edge');x,y,_=g.xyz(V(g,g.node('GeometryNodeInputPosition').outputs[0]));tm=V(g,g.node('GeometryNodeInputSceneTime').outputs[0])
    big=g.noise(g.vec(x*1.5+S,y*1.5,tm*.55),1.,2.,.5)-.5;mid=g.noise(g.vec(x*4.2,y*4.2+S,tm*1.0+u*.7),1.,2.5,.55)-.5;fine=g.noise(g.vec(x*9.,y*9.-S,u*2.2-tm*1.7),1.,2.,.5)-.5
    front=Rd*(1+big*B*3.+mid*B*1.1);prof=g.ss(0.,.13,u)*g.exp(u*-3.0)*1.45;crest=g.max(H*prof*(.70+big*1.7+mid*.75),0.)
    back=g.max(front-u*Wd*(1+mid*.7)+crest*.85*g.ss(.36,.06,u),.04);z=crest+g.abs(fine)*H*.55*g.ss(.05,.3,u)*g.ss(1.,.5,u)+.015
    sp=g.node('GeometryNodeSetPosition');g.links.new(i.outputs[0],sp.inputs[0]);g.put(sp.inputs['Position'],g.vec(x*back,y*back,z));g.links.new(R.store(g,sp.outputs[0],'lift',prof*(.70+big*1.7+mid*.75)),o.inputs[0]);layout(t);return t,ids
def swell():
    """Uneven expansion of the pressure shell."""
    t,g,i,o,ids=R.tree('CJ5 Swell',dict(Amount=('Float',.1),Seed=('Float',0.)));P=V(g,g.node('GeometryNodeInputPosition').outputs[0]);tm=V(g,g.node('GeometryNodeInputSceneTime').outputs[0])
    n=g.noise(g.vm('ADD',P,g.vec(V(g,i.outputs['Seed']),0.,tm*-1.3)),1.6,2.5,.55)-.5;sp=g.node('GeometryNodeSetPosition');g.links.new(i.outputs[0],sp.inputs[0]);g.put(sp.inputs['Offset'],g.vm('SCALE',P,scale=n*V(g,i.outputs['Amount'])*2.));g.links.new(sp.outputs[0],o.inputs[0]);layout(t);return t,ids

# ------------------------------------------------------------------ shaders
def polar(g,P):
    x,y,z=g.xyz(P);r=g.max(g.vm('LENGTH',g.vec(x,y,0.)),.05);return x/r,y/r,z,r
def view(g,W):
    """Offset from the vertical axis of the spell as seen by the camera: sideways and in depth (positive = behind)."""
    x,y,z=g.xyz(W);n=g.node('ShaderNodeVectorTransform',vector_type='VECTOR',convert_from='WORLD',convert_to='CAMERA');g.put(n.inputs[0],g.vec(x,y,0.));a,b,c=g.xyz(V(g,n.outputs[0]));return a,c
def void(g,W,half=1.24,soft=.42):
    """Clear air around the blade. Below the guard light passes on both sides; above it the pillar is whole."""
    _,_,z=g.xyz(W);x,_=view(g,W);k=g.ss(5.8,8.,z);return g.lerp(g.ss(half,half+soft,g.abs(x)),1.,k)
def wave_mat():
    """Ground front: gold combed straight outward, a broken crest, nothing that curls like water."""
    m,g=lit('CJ5 Ground Wave');P=obj(g);t=g.time();cx,cy,z,r=polar(g,P);u=g.attr('edge');lf=g.attr('lift');sd=g.prop('seed');er=g.prop('erode')
    a=g.noise(g.vec(cx*13.,cy*13.+sd,u*.55-t*.55),1.,3.,.6);b=g.noise(g.vec(cx*34.,cy*34.-sd,u*.8-t*.9),1.,2.,.55);big=g.noise(g.vec(cx*2.4,cy*2.4,sd+t*.2),1.,2.)
    comb=g.ss(.50,.68,a);fine=g.ss(.52,.66,b);tail=g.ss(1.,.22,u);face=g.ss(0.,.12,u);th=er*1.25-.25;hold=g.ss(th,th+.30,a*.55+b*.20+(1-u)*.40)
    lip=(1-g.prop('calm')*.85)*(g.exp(g.abs(u-.13)*-42.)*1.2+g.exp(g.abs(u-.17)*-9.)*.42)*g.ss(.20,.95,lf)*(.30+g.ss(.42,.58,a*.5+big*.5)*1.0);e=(lip+(comb*.75+fine*comb*1.05+fine*.16)*tail*g.ss(.05,.26,u))*face
    k=g.sat(e*.60);col=g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.sat(g.prop('cool')+g.ss(.35,.9,u)*g.prop('coolback')));return add(m,g,col,e*hold*g.prop('gain'),g.sat(comb*tail*.25+lip*.35)*face*hold*g.sat(g.prop('gain')))
def fin_mat():
    """Straight fibres rising from the script, each with its own height."""
    m,g=lit('CJ5 Ray Fins');W,N,I=geo(g);x,y,z=g.xyz(W);t=g.time();v=g.attr('edge');s=g.attr('along');id=g.attr('tint')
    a=g.noise(g.vec(s*15.+id*61.,id*23.,v*.35-t*1.5),1.,3.,.55);b=g.noise(g.vec(s*44.+id*37.,id*11.,v*.5-t*2.4),1.,2.);h=g.noise(g.vec(s*9.+id*29.,id*7.,t*.8),1.,2.);top=g.ss(.30,.70,h)*.85+.12;env=g.ss(top,top*.15,v)
    e=(g.exp(v*-7.)*.80+g.ss(.48,.66,a)*.80+g.ss(.54,.68,b)*.65)*env*g.ss(0.,.06,s)*g.ss(1.,.65,s);k=g.sat(e*.62);col=g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.sat(g.ss(.25,.85,v)*.75))
    return add(m,g,col,e*g.prop('gain')*g.lerp(.35,1.,g.ss(-1.4,.4,view(g,W)[1]))*g.lerp(1.,void(g,W,.75,.5),.95),0.)
def pillar_mat():
    """Pillar sheet: long straight fibres with packets of light driven along them. Direction first, no billowing."""
    m,g=lit('CJ5 Pillar');P=obj(g);W,N,I=geo(g);t=g.time();cx,cy,_,r=polar(g,P);u=g.attr('along');sd=g.prop('seed');v=g.prop('speed');_,_,wz=g.xyz(W);wx,wy=view(g,W);f=g.abs(g.vm('DOT_PRODUCT',N,I))
    an=u*g.prop('twist');c,s=g.cos(an),g.sin(an);dx,dy=cx*c-cy*s,cx*s+cy*c
    a=g.noise(g.vec(dx*5.5,dy*5.5+sd,wz*.030-t*v*.16),1.,3.,.55);b=g.noise(g.vec(dx*19.,dy*19.+sd,wz*.040-t*v*.30),1.,2.5,.6);pk=g.noise(g.vec(dx*7.,dy*7.-sd,wz*.34-t*v*1.35),1.,2.,.5)
    st=g.ss(.47,.66,a);hair=g.ss(.56,.70,b);drive=.30+g.ss(.48,.68,pk)*1.15;fz=g.ss(.46,.64,g.noise(g.vec(dx*44.,dy*44.+sd,wz*.05-t*v*.42),1.,2.,.6));near=g.exp(g.max(g.abs(wx)-1.35,0.)*-1.2);e=(.07+st*.26+hair*(.34+st*.70)+fz*(.16+st*.34)+g.ss(.60,.72,a)*.22)*drive*(.55+near*.95)
    soft=g.ss(.03,.55,f);head=g.prop('head');win=g.ss(head,head-2.4,wz)*g.ss(g.prop('tail')-.01,g.prop('tail')+3.,wz);fade=g.ss(34.,9.,wz)*.75+.25;front=g.lerp(g.prop('front'),1.,g.ss(-.7,.5,wy))*g.ss(-2.2,-.8,wy);air=g.max(void(g,W),g.prop('open'))
    k=g.sat(e*.55+g.prop('heat')+near*.22);col=g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.prop('cool'));q=soft*win*fade*front*air;return add(m,g,col,e*q*g.prop('gain'),g.sat(e*.45)*q*g.sat(g.prop('gain')))
def comet_mat():
    """Streaks torn upward by the fall. Hot behind the guard, splitting into gold and sky toward the end."""
    m,g=lit('CJ5 Descent Wake');P=obj(g);W,N,I=geo(g);t=g.time();cx,cy,z,r=polar(g,P);u=g.attr('along');sd=g.prop('seed');f=g.abs(g.vm('DOT_PRODUCT',N,I));v=g.prop('speed')
    a=g.noise(g.vec(cx*4.5,cy*4.5+sd,u*1.6-t*v),1.,3.,.55);b=g.noise(g.vec(cx*15.,cy*15.+sd,u*2.2-t*v*1.5),1.,2.5,.6);c=g.noise(g.vec(cx*34.,cy*34.-sd,u*2.6-t*v*2.),1.,2.,.6)
    st=g.ss(.45,.64,a);hair=g.ss(.48,.66,b);fz=g.ss(.48,.64,c);e=(.05+st*.34+hair*(.28+st*.60)+fz*(.14+st*.35))*g.ss(1.02,.12,u+(a-.5)*.55)*g.ss(0.,.16,u)*(.50+g.exp(g.abs(u-.30)*-4.5)*1.25)
    k=g.sat(e*.55+g.prop('heat'));front=g.lerp(g.prop('front'),1.,g.ss(-.5,.4,view(g,W)[1]));clear=g.lerp(g.ss(.55,1.5,g.abs(view(g,W)[0]))*.85+.15,1.,g.ss(.36,.56,u));q=g.ss(.04,.55,f)*front*clear*g.prop('gain');return add(m,g,g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.sat(g.prop('cool')+g.ss(.30,.95,u)*g.prop('coolback'))),e*q,g.sat(e*.35)*g.sat(q))
def bow_mat():
    m,g=lit('CJ5 Bow Shock');P=obj(g);W,N,I=geo(g);t=g.time();cx,cy,z,r=polar(g,P);u=g.attr('along');f=grazing(g,N,I,1.);a=g.noise(g.vec(cx*9.,cy*9.,u*1.8-t*5.),1.,3.,.6);b=g.noise(g.vec(cx*28.,cy*28.,u*2.2-t*7.),1.,2.,.6);h=g.ss(.46,.66,a)*.6+g.ss(.50,.66,b)*.5
    e=(g.ss(.35,.97,f)*(.30+h*1.1)+h*.22)*g.ss(1.,.12,u+(a-.5)*.5)+g.exp(u*-16.)*.8;k=g.sat(e*.62);return add(m,g,g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.sat(g.ss(.05,.5,u)*.95)),e*g.prop('gain'),0.)
def wall_mat():
    """Wall of force driven along the ground: white-hot foot, gold body, torn sky-blue crest, every fibre leaning outward."""
    m,g=lit('CJ5 Blast Wall');P=obj(g);W,N,I=geo(g);t=g.time();cx,cy,z,r=polar(g,P);sd=g.prop('seed');er=g.prop('erode');f=g.abs(g.vm('DOT_PRODUCT',N,I))
    a=g.noise(g.vec(cx*11.,cy*11.+sd,z*.45-t*1.6),1.,3.,.6);b=g.noise(g.vec(cx*38.,cy*38.-sd,z*.6-t*2.6),1.,2.5,.6);big=g.noise(g.vec(cx*2.6+sd,cy*2.6,t*.5),1.,2.)
    top=g.ss(.28,.72,a*.55+big*.45)*.85+.15;env=g.ss(top,top*.25,z);st=g.ss(.46,.64,a);hair=g.ss(.50,.66,b);th=er*1.2-.2;hold=g.ss(th,th+.22,a*.45+b*.25+(1-z)*.45)
    gap=g.ss(.36,.66,big*.6+a*.4);e=(g.exp(z*-13.)*(.10+gap*(.55+st*.95))+g.exp(z*-4.5)*.35*gap+(st*.62+hair*(.25+st*.80))*(.35+gap*.8))*env*hold;k=g.sat(e*.55);depth=g.lerp(.42,1.,g.ss(-2.5,1.5,view(g,W)[1]))
    return add(m,g,g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.sat(g.ss(.16,.62,z)*.95+g.prop('cool'))),e*g.ss(.02,.35,f)*depth*g.prop('gain'),g.sat(e*.22)*depth*g.sat(g.prop('gain')))
def air_mat():
    """Flat pressure ring in the air: a hard leading line and combed light behind it."""
    m,g=lit('CJ5 Air Ring');P=obj(g);t=g.time();cx,cy,z,r=polar(g,P);u=g.attr('edge');sd=g.prop('seed');er=g.prop('erode')
    a=g.noise(g.vec(cx*9.,cy*9.+sd,u*.5-t*.8),1.,3.,.6);b=g.noise(g.vec(cx*36.,cy*36.-sd,u*.7-t*1.2),1.,2.,.6);hold=g.ss(er*1.2-.2,er*1.2,a*.6+b*.2+(1-u)*.3)
    big=g.noise(g.vec(cx*2.2+sd,cy*2.2,t*.6),1.,2.);gap=g.ss(.40,.64,big*.65+a*.35);e=(g.exp(u*-24.)*gap*.8+(g.ss(.46,.66,a)*.60+g.ss(.50,.66,b)*.60)*g.ss(1.,.1,u)*g.ss(0.,.10,u)*(.25+gap*.9))*hold;k=g.sat(e*.62)
    return add(m,g,g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.prop('cool')),e*g.prop('gain'),0.)
def dome_mat():
    """Pressure shell: fibres run from the ground to the crown, a pulse climbs through them, the rim is a hard double line."""
    m,g=lit('CJ5 Pressure Shell');P=obj(g);W,N,I=geo(g);t=g.time();cx,cy,z,r=polar(g,P);f=grazing(g,N,I,1.);er=g.prop('erode');sd=g.prop('seed');an=z*.55;c,s=g.cos(an),g.sin(an);dx,dy=cx*c-cy*s,cx*s+cy*c
    a=g.noise(g.vec(dx*8.,dy*8.+sd,z*.50-t*.9),1.,3.,.58);b=g.noise(g.vec(dx*30.,dy*30.+sd,z*.65-t*1.5),1.,2.5,.6);st=g.ss(.46,.66,a);hair=g.ss(.53,.68,b)
    th=er*1.2-.2;keep=a*.50+b*.28+(1-z)*.40;hold=g.ss(th,th+.10,keep);burn=hold*g.ss(th+.17,th+.05,keep)
    rim=g.ss(.70,.985,f)**2.;line=g.ss(.935,.985,f);inner=g.ss(.045,.0,g.abs(f-.86));band=g.exp(g.abs(z-g.prop('sweep'))*-11.);foot=g.exp(z*-22.)
    e=line*(.30+st*.75+hair*.65)+inner*(.10+hair*.40)+rim*(.20+st*.45)+(st*.30+hair*(.20+st*.60))*(.16+f*.95)+band*(.18+hair*.75+st*.35)+foot*.55+burn*.40
    k=g.sat(e*.60);col=g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.sat(g.ss(.06,.42,z)*.92*(1-g.prop('warm')*.9)));return add(m,g,col,e*hold*g.ss(-.005,.02,z)*g.prop('gain'),g.sat(line*.55+rim*.25+hair*f*.20)*hold*g.sat(g.prop('gain')))
def motif_mat():
    """Cut into the floor: dim channels while it is written, then light runs outward from the contact and stays in the edges."""
    m,g=lit('CJ5 Ground Script');W,N,I=geo(g);x,y,z=g.xyz(W);t=g.time();e=g.attr('edge');a=g.attr('along');d=g.attr('draw');tn=g.attr('tint');fr=g.prop('front');wr=g.prop('written')
    n=g.noise(g.vec(x*2.2,y*2.2,t*.5),1.3,3.,.55);run=g.noise(g.vec(x*.9,y*.9,d*5.-t*2.6),1.,2.);rim=g.ss(.62,.93,e);shown=g.ss(wr,wr-.06,d);pen=g.exp(g.abs(d-wr+.04)*-30.)*shown*g.prop('pen');lit_=g.ss(fr,fr-.05,d);hot=g.exp(g.max(fr-d,0.)*-5.)*lit_;th=g.prop('dissolve')*1.3-.15;hold=g.ss(th,th+.15,n*.45+(1-d)*.55)
    v=shown*(.10+rim*.26)*g.prop('idle')+pen*.9+lit_*g.prop('gain')*(.24+rim*.50+g.ss(.44,.66,run)*.60)+hot*g.prop('gain')*1.3
    k=g.sat(v*.62);return add(m,g,g.mix(g.ramp(k,WARM),g.ramp(k,COOL),tn*.88),v*hold,0.)
def veil_mat():
    """Broad current. Density runs along the sheet, the leading hem is crisp, the rest falls off into the dark."""
    m,g=lit('CJ5 Current');W,N,I=geo(g);t=g.time();e=g.attr('edge');a=g.attr('along');w=g.attr('win');tn=g.attr('tint');sd=g.prop('seed');f=grazing(g,N,I,1.4)
    wp=g.noise(g.vec(a*2.0-t*.4,e*1.3,sd),1.3,2.,.5)-.5;n=g.noise(g.vec(a*1.8-t*.75,e*4.2+wp*2.6,sd),1.5,3.,.52);q=g.noise(g.vec(a*2.6-t*1.1,e*10.+wp*5.,sd+7.),1.2,2.)
    fall=g.ss(1.,.04,e+(n-.5)*.55);hem=g.exp(e*-42.);d=g.ss(.36,.72,n);v=(hem*.85+fall*(.07+d*.50+ridge(g,q,.05)*.26)+f*fall*.22)*g.ss(0.,.34,w)*g.ss(1.,.80,w)*g.ss(0.,.22,a)
    k=g.sat(v*.80+.04);return add(m,g,g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.sat(g.lerp(g.ss(.25,.85,e)*.75,1.-g.ss(.30,.0,e)*.5,tn))),v*g.prop('gain'),v*.30)
def phantom_mat():
    """Afterimage of the blade: outline and inner streams only."""
    m,g=lit('CJ5 Afterimage');P=obj(g);W,N,I=geo(g);x,y,z=g.xyz(P);t=g.time();e=g.attr('edge');a=g.attr('along');er=g.prop('erode')
    n=g.noise(g.vec(x*3.2,y*3.,z*.42+t*1.2),1.5,4.,.6);hold=g.ss(er*1.2-.2,er*1.2,n);v=(g.ss(.80,1.,e)*.30+g.ss(.40,.72,n)*.55*g.ss(.0,.7,e)+.05)*hold*g.ss(0.,.06,a)*g.ss(1.,.80,a)
    k=g.sat(v*.75);return add(m,g,g.mix(g.ramp(k,WARM),g.ramp(k,COOL),g.prop('cool')),v*g.prop('gain'),0.)
def splinter_mat(inst=False):
    """Light that has set: hot along the inner side, honeyed through the body, clear and cool where it thins."""
    m,g=lit('CJ5 Light Splinter'+(' Airborne' if inst else ''),True);P=obj(g);W,N,I=geo(g);x,y,z=g.xyz(P);t=g.time();e=g.attr('edge');a=g.attr('along');sd=g.attr('f_seed','INSTANCER') if inst else g.prop('seed');f=grazing(g,N,I,1.4);s=MT.sheen(g,N,I)
    n=g.noise(g.vec(x*3.+sd*9.,y*3.,z*1.3-t*.22),1.5,3.,.5,dist=.5);hot=g.exp((e+(n-.5)*.35)*-5.5);d=g.sat(hot*.80+g.ss(.40,.72,n)*.30+s*.30+.06)
    warm=g.ramp(d,[(0,'#A8701C'),(.20,'#E0A83E'),(.46,'#FFD67A'),(.74,IVORY),(1,WHITE)]);cool=g.ramp(g.sat(d*.8+f*.30),[(0,'#3F6FB0'),(.35,'#8DB6EA'),(.68,'#DCEBFF'),(1,WHITE)]);c0=g.sat(g.ss(.45,1.,a)*.70+g.ss(.58,.66,sd)*.9);col=g.mix(warm,cool,c0);hem=g.ss(.90,1.,e);seam=g.ss(.10,.02,e)*g.ss(0.,.12,a)*g.ss(1.,.7,a)
    if inst:life=g.attr('f_life','INSTANCER');k=g.ss(1.,.55,life)*(1+g.exp(life*-9.)*1.2);hold=1.
    else:dz=g.prop('dissolve');hold=g.ss(dz*1.3-.25,dz*1.3,n);k=g.prop('gain')
    b=g.fract(sd*7.3)*.55+.55;em=(.10+d*1.05+hem*.75+f*.15+s*.45+seam*2.4)*k*b*hold;return add(m,g,col,em,g.sat(.10+d*.40+f*.10)*g.sat(k)*hold*g.lerp(.65,1.,g.fract(sd*3.7)))
def pillar_volume():
    """Two bodies of light in one volume: a dense platinum heart and a separate golden sheath, with darkness between them."""
    m=bpy.data.materials.new('CJ5 Atmosphere');m.node_tree.nodes.clear();g=G(m.node_tree);W=V(g,g.node('ShaderNodeNewGeometry').outputs['Position']);x,y,z=g.xyz(W);t=g.time();r=g.vm('LENGTH',g.vec(x,y,0.))
    n=g.noise(g.vec(x*.55,y*.55,z*.40-t*.12),1.2,3.,.55);haze=g.ss(7.4,1.5,r)*g.ss(8.,1.,z)*(.35+n)*g.prop('haze');s=g.node('ShaderNodeVolumeScatter');s.inputs['Color'].default_value=(.86,.90,1.,1);g.put(s.inputs['Density'],haze);s.inputs['Anisotropy'].default_value=.25
    Rr=g.prop('radius');q=r/Rr;st=g.noise(g.vec(x*4.6,y*4.6,z*.035-t*.35),1.2,4.,.62);pk=g.noise(g.vec(x*1.6,y*1.6,z*.30-t*2.6),1.1,2.);shaft=g.ss(.48,.62,st);drive=.45+g.ss(.45,.66,pk)*.9
    up=g.ss(6.,8.6,z);vx,vy=view(g,W);gap=g.lerp(g.ss(1.24,1.68,g.abs(vx)),1.,up);back=g.lerp(g.prop('front'),1.,g.ss(-.55,.55,vy))
    fs=g.ss(.46,.62,g.noise(g.vec(x*9.5,y*9.5,z*.04-t*.6),1.1,3.,.6));heart=g.exp(q*q*-7.)*(.10+shaft*.75+fs*shaft*1.3)*2.1*up;sh=(q-1.)/.20;sheath=(g.exp(sh*sh*-1.)*.30+g.exp(q*q*-1.8)*.42)*(.12+shaft*.55+fs*shaft*.9)*drive;top=g.prop('height');win=g.ss(top+.5,top-2.5,z)*g.prop('column')*back*gap
    e=g.node('ShaderNodeEmission');g.put(e.inputs[0],g.mix(g.mix(g.rgb(GOLD),g.rgb(IVORY),g.ss(.52,.68,st)),g.rgb(WHITE),g.ss(1.0,.40,q)));g.put(e.inputs[1],(heart+sheath)*win)
    a=g.node('ShaderNodeAddShader');o=g.node('ShaderNodeOutputMaterial');g.links.new(s.outputs[0],a.inputs[0]);g.links.new(e.outputs[0],a.inputs[1]);g.links.new(a.outputs[0],o.inputs['Volume']);layout(m.node_tree);return m

# ------------------------------------------------------------------ screen-space distortion
def grade(s,threshold=1.3,strength=.15,size=.45):
    """Render > spatial distortion > small bloom. The ring follows the pressure shell; the shimmer lives around the pillar.
    Returns keyable value nodes: cx, cy contact on screen, ring radius, ring push, heat."""
    t=bpy.data.node_groups.new('CJ5 Grade','CompositorNodeTree');t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');g=G(t);r=g.node('CompositorNodeRLayers');o=g.node('NodeGroupOutput');im=r.outputs[0]
    ic=g.node('CompositorNodeImageCoordinates');g.links.new(im,ic.inputs[0]);info=g.node('CompositorNodeImageInfo');g.links.new(im,info.inputs[0]);w,h,_=g.xyz(V(g,info.outputs['Dimensions']));px,py,_=g.xyz(V(g,ic.outputs['Pixel']))
    val={}
    for k,d in dict(cx=.5,cy=.2,ring=.0,push=0.,heat=0.).items():n=g.node('ShaderNodeValue',name=k,label=k);n.outputs[0].default_value=d;val[k]=V(g,n.outputs[0])
    x,y=(px-val['cx']*w)/h,(py-val['cy']*h)/h;d=g.max(g.vm('LENGTH',g.vec(x,y,0.)),.001);q=(d-val['ring'])/(val['ring']*.16+.018);bell=q*g.exp(q*q*-1.)*g.ss(-.10,.03,y)*g.ss(0.,.22,px/w)*g.ss(1.,.78,px/w)*g.ss(1.,.90,py/h)
    tm=g.node('ShaderNodeValue',name='seconds',label='Time (frame / 60)');tm.outputs[0].driver_add('default_value').driver.expression='frame/60';T=V(g,tm.outputs[0])
    n1=g.noise(g.vec(x*9.,y*4.5-T*2.2,T*.7),1.,2.,.5)-.5;n2=g.noise(g.vec(x*9.+5.,y*4.5-T*2.2,T*.7+9.),1.,2.,.5)-.5;mask=g.ss(.40,.06,y)*g.exp(x*x*-16.)*g.ss(.09,.17,g.abs(x))*g.ss(-.12,.05,y)*g.ss(1.,.90,py/h)*val['heat']
    dx,dy=(x/d*bell*val['push']+n1*mask)*h,(y/d*bell*val['push']+n2*mask*.6)*h;ch=[]
    sep=[]
    for k in(1.,1.,1.):
        dn=g.node('CompositorNodeDisplace');g.links.new(im,dn.inputs['Image']);g.put(dn.inputs['Displacement'],g.vec(dx*k,dy*k,0.));sp=g.node('CompositorNodeSeparateColor');g.links.new(dn.outputs[0],sp.inputs[0]);sep.append(sp)
    cb=g.node('CompositorNodeCombineColor')
    for i in range(3):g.links.new(sep[i].outputs[i],cb.inputs[i])
    gl=g.node('CompositorNodeGlare');gl.inputs['Type'].default_value='Bloom'
    for k,v in(('Threshold',threshold),('Smoothness',.35),('Strength',strength),('Size',size),('Maximum',8.),('Saturation',1.05)):gl.inputs[k].default_value=v
    gl.inputs['Clamp'].default_value=True
    print('DISPLACE',[(i.name,i.type) for i in dn.inputs]);g.links.new(cb.outputs[0],gl.inputs['Image']);g.links.new(gl.outputs[0],o.inputs[0]);layout(t);s.compositing_node_group=t;s.render.use_compositing=True;s.render.compositor_device='GPU';return t
def keynode(t,name,keys):
    ad=t.animation_data or t.animation_data_create()
    if ad.action is None:ad.action=bpy.data.actions.new('CJ5 Grade Action')
    fc=ad.action.fcurve_ensure_for_datablock(t,f'nodes["{name}"].outputs[0].default_value')
    for k in keys:p=fc.keyframe_points.insert(k[0],k[1]);p.interpolation=k[2] if len(k)>2 else 'LINEAR';p.easing=k[3] if len(k)>3 else 'AUTO'
