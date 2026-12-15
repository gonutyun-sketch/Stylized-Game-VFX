"""Build CelestialJudgment.blend from nothing.
blender -b --factory-startup -P build.py -- <out.blend>
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy,sys,math
import numpy as np
from math import pi,tau,sin,cos,radians as rad
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import forms as F,materials as MT,stage as S,rigs as R,energy as E3
from anim import *
from mathutils import Vector as Vector_
from nodes import lin,PAL

BIG=1.50                                    # scale of sword and its sheets
HIT=141;DROP=127                            # contact at 2.35 s. DROP is the authoring beat for the fold; retime() moves it to FALL
FALL=117;SINK=.30;SKY=13.4                  # release at 2.0 s, contact 21 frames later, guard height while it forms (times BIG)
UP=SKY*BIG-6.16                          # how far the gathering is lifted
SHARD=1.35                                  # scale of the ground effects
HOVER,LIFT,REST=5.05,5.36,3.86              # height of the guard
LAYERS=('01 Divine Core','02 Blade Aura','03 Celestial Veils','04 Ground Seal','05 Energy Streams','06 Descent Trail','07 Impact Flash',
        '08 Light Pillar','09 Ground Shockwave','10 Divine Fragments','11 Residual Energy','12 Dynamic Lighting')

def sword(L):
    big=empty('Sword_Scale',L[0]);big.scale=one(BIG);root=empty('Sword_Root',L[0],big)
    key(root,'location',[(0,SKY-.35,*SO),(80,SKY,*IO),(FALL-3,SKY+.80,*SI),(FALL+3,SKY+.74,'QUAD','EASE_IN'),(HIT,REST+.10,*XO),(HIT+5,REST-SINK-.14,*IO),(HIT+15,REST-SINK+.03,*IO),(HIT+24,REST-SINK),(240,REST-SINK)],2)
    key(root,'scale',[(0,1.),(104,1.,*IO),(DROP,.965,*CI),(HIT-2,1.12,*LN),(HIT,1.07,*XO),(HIT+5,.965,*IO),(HIT+17,1.01,*IO),(HIT+30,1.)],2)
    xy(root,'scale',[(0,1.),(104,1.,*IO),(DROP,1.05,*CI),(HIT-2,.88,*LN),(HIT,.93,*XO),(HIT+5,1.07,*IO),(HIT+17,.99,*IO),(HIT+30,1.)])
    key(root,'rotation_euler',[(36,rad(-70),*CO),(104,rad(-9),*IO),(DROP,rad(-5),*IO),(320,rad(6))],2)
    ch=[(0,0.),(98,0.,*IO),(110,.4,*IO),(115,.2,*IO),(123,1.,*LN),(HIT,.9,*XO),(HIT+3,.35,*SO),(HIT+40,.1,*IO),(230,0.)]
    def piece(o,t0,t1,u0,u1,m):
        mat(o,m);o.parent=root;span(o,t0,u1);prop(o,charge=ch,gain=[(t0,1.3,*SO),(t1+10,1.)],dissolve=[(t0,1.,*IO),(t1,0.),(u0,0.,*SI),(u1-1,1.)]);return o
    bm=MT.blade();h=F.half_blade()
    for sd,m in((1,h),(-1,F.mirror(h))):
        o=piece(m.obj('Blade_'+'LR'[sd>0],L[0]),56,92,232,276,bm)
        key(o,'location',[(56,sd*.62,*CIO),(92,0.),(HIT,0.,*XO),(HIT+6,sd*.055,*IO),(HIT+34,0.),(232,0.,*SI),(276,sd*.10)],0)
        key(o,'rotation_euler',[(56,sd*rad(-15),*CIO),(92,0.),(232,0.,*SI),(276,sd*rad(-2))],1);key(o,'rotation_euler',[(56,sd*rad(48),*CIO),(94,0.)],2)
    o=piece(F.core().obj('Core',L[0],True),42,74,262,306,MT.core());key(o,'scale',[(42,.04,*CIO),(74,1.),(262,1.,*CI),(306,.1)],2)
    xy(o,'scale',[(42,.3,*IO),(74,.8,*IO),(112,.9,*IO),(123,1.5,*CI),(HIT,1.1,*XO),(HIT+4,1.7,*SO),(HIT+32,1.,*IO),(262,.9),(306,.1)])
    pm=MT.plane();h=F.wing_plane()
    for sd,m in((1,h),(-1,F.mirror(h))):
        o=piece(m.obj('LightPlane_'+'LR'[sd>0],L[0],True),74,112,222,280,pm);q=lambda d:sd*rad(d)
        key(o,'rotation_euler',[(74,q(58),*CO),(112,0.,*IO),(DROP,q(-6),*CI),(HIT-3,q(26),*LN),(HIT+1,q(26),*XO),(HIT+9,q(-24),*IO),(HIT+38,0.,*IO),(222,0.,*SI),(280,q(-34))],2)
        xy(o,'scale',[(74,.35,*CO),(112,1.,*IO),(122,.90,*CI),(HIT-2,.72,*LN),(HIT,.75,*XO),(HIT+8,1.16,*IO),(HIT+36,1.)])
    mm=MT.mantle()
    # Two planes per side: a broad gold one and a smaller cool one behind it
    for nm,args,t0,fold,flare in(('Mantle',dict(),66,38,-9),('Underwing',dict(L=1.12,chord=.24,rise=1.18,depth=.40,y0=.12,tint=1.,drop=0.),76,22,-13)):
        g=F.mantle(**args)
        for sd,m in((1,g),(-1,F.mirror(g))):
            o=piece(m.obj(f'{nm}_{"LR"[sd>0]}',L[0],True),t0,t0+28,206 if nm=='Underwing' else 216,258 if nm=='Underwing' else 272,mm);q=lambda d:-sd*rad(d)
            key(o,'rotation_euler',[(t0,q(fold*1.5),*BO),(t0+34,0.,*IO),(119,q(flare),*IO),(DROP,q(flare*1.2),*CIO),(HIT-4,q(fold),*LN),(HIT+1,q(fold*.95),*XO),(HIT+9,q(flare*1.8),*IO),(HIT+32,q(4),*IO),(HIT+56,0.,*SI),(272,q(-16))],1)
            key(o,'rotation_euler',[(t0,sd*rad(65),*CO),(t0+32,0.),(HIT+1,0.,*XO),(HIT+10,sd*rad(-12),*IO),(HIT+46,0.)],2)
    o=piece(F.grip().obj('Grip',L[0]),70,94,232,266,MT.grip());key(o,'location',[(70,.8,*CO),(94,0.),(232,0.,*SI),(266,.8)],2)
    cr=MT.crystal();P=F.shard(.50,.115,.10,3,.0);o=piece(P.obj('Pommel',L[0]),78,96,226,262,cr);o['seed']=.8;key(o,'location',[(78,1.42,*CO),(96,1.10),(226,1.10,*SI),(262,1.5)],2)
    P=F.Mesh();top=F.shard(.40,.17,.15,11,.0);P.merge(top);P.merge(top,lambda v:(v[0],v[1],-v[2]*.9));P.f[len(top.f):]=[tuple(reversed(f)) for f in P.f[len(top.f):]]
    o=piece(P.obj('Heart',L[0]),36,48,270,304,cr);o['seed']=.15;o.location=(0,-.03,.04);key3(o,'scale',[(36,one(.1),*BO),(50,one(1.)),(270,one(1.),*SI),(304,one(.3))])
    o=mat(F.shell().obj('Blade_Body',L[1],True),MT.shell());o.parent=root;o.display_type='WIRE';span(o,80,296);prop(o,gain=[(80,0.,*IO),(104,.6,*IO),(122,1.1,*LN),(HIT,1.1,*SO),(HIT+50,.7,*IO),(294,0.)])
    return root,cr

def veils(L,root):
    rg=R.veil();vm=E3.veil_mat()
    def make(name,path,wide,layer,head,tail,a,b,amp=.16,gain=1.,seed=0.,parent=None,tint=0.,nu=72,nv=12):
        o=mat(F.veil(path,wide,nu,nv,tint).obj(name,L[layer],True),vm);m,ids=R.attach(o,rg,'Veil');key(o,R.path(m,ids,'Head'),head);key(o,R.path(m,ids,'Tail'),tail)
        R.sock(m,ids,'Ripple').value=amp;R.sock(m,ids,'Seed').value=seed;span(o,a,b);prop(o,seed=seed,gain=gain);o.parent=parent;return o
    def wrap(a0,turn,r0,z0,z1,r1=.16,pw=1.1):
        def p(t):r=r0+(r1-r0)*(1-(1-t)**2.0);a=a0+turn*t**pw;return np.array([r*cos(a),r*sin(a),z0+(z1-z0)*t**1.35])
        return p
    def lean(a0,turn,w0,w1,out=.35,pw=1.1):
        def w(t):a=a0+turn*t**pw;q=(w0+(w1-w0)*t)*sin(pi*min(1,.12+t*.95))**.5;return q*np.array([out*cos(a),out*sin(a),(1-out*out)**.5])
        return w
    # Formation: four sheets wind in from the ground and close on the blade
    for i,(a0,r0,tn) in enumerate(((.5,4.6,0.),(2.2,3.9,1.),(3.7,4.9,0.),(5.2,3.6,1.))):
        s0=20+i*7;turn=3.5+.35*i;vg=make(f'Veil_Gather_{i}',wrap(a0,turn,r0,.5+.3*i,6.2-.4*i,.22),lean(a0,turn,3.0,1.6),2,[(s0,0.,*IO),(s0+52,1.06)],[(s0,-.55,*IO),(s0+36,-.10,*IO),(s0+84,1.05)],s0,s0+84,.20,[(s0,1.5),(s0+50,1.7)],i*3.1,tint=tn);vg.location.z=UP-2.2;vg.scale=(1.55,1.55,1.25)
    # Descent: the same cloth, dragged out behind the guard
    for i,(x,y,w,h,tn) in enumerate(((.50,.10,.74,3.0,1.),(-.50,.10,.74,3.1,0.),(.12,.30,.86,3.5,0.),(-.14,-.16,.50,2.6,1.))):
        p=lambda t,x=x,y=y,h=h,i=i:np.array([x*(1+.55*t)+.10*sin(t*5+i),y+.22*sin(t*4+i*2),.10+h*t]);wd=lambda t,w=w,i=i:1.45*w*(1-t)**.5*(.35+.65*min(1,t*4))*np.array([cos(.22*i+t*.8),sin(.22*i+t*.8),0])
        make(f'Veil_Mantle_{i}',p,wd,5,[(DROP+2,.05,*SI),(HIT-5,.72,*LN),(HIT,1.04,*LN),(HIT+3,1.04,*CIO),(HIT+24,.02)],[(DROP+2,-.5),(HIT,-.16),(HIT+24,-.3)],DROP+3,HIT+23,.12,[(DROP+3,.9),(HIT,1.25,*SO),(HIT+23,.4)],20+i*2.3,root,tn,56,12)

def ribbons(L,root):
    """Two long currents wound around the wake."""
    rg=R.veil();vm=bpy.data.materials['CJ5 Current']
    for i in range(3):
        a0=.4+i*tau/3
        def p(t,a0=a0):r=.75+1.35*t**.7;a=a0+4.4*t;return np.array([r*cos(a),r*sin(a),-.8+11.*t])
        def w(t,a0=a0):a=a0+4.4*t;q=1.9*(1-t)**.5*min(1,t*7+.15);return q*np.array([.25*cos(a),.25*sin(a),.97])
        o=mat(F.veil(p,w,90,10,float(i==1)).obj(f'Wake_Ribbon_{i}',L[5],True),vm);m,ids=R.attach(o,rg,'Veil');o.parent=root;o.display_type='WIRE';span(o,FALL+6,HIT+16);key(o,R.path(m,ids,'Head'),[(FALL+6,.05,*SI),(HIT-3,1.05)]);R.sock(m,ids,'Tail').value=-.35;R.sock(m,ids,'Ripple').value=.10;R.sock(m,ids,'Seed').value=i*4.
        prop(o,seed=i*5.+90,gain=[(FALL+6,.6,*SI),(HIT-4,1.5,*SO),(HIT+16,0.)]);key(o,'rotation_euler',[(FALL+6,0.,*SI),(HIT,2.2)],2)

def impact(L,root):
    """Contact 0: light gathers to a point. +0 shell. +1 fast cool front. +2 surge and main wave. +3 pillar. +6 splinters. +10 slow deep wave. +34 cool echo."""
    sw=E3.swell();dm=E3.dome_mat();dm_mesh=E3.hemisphere()
    # name, start, length, radius from/to, height from/to, warm, gain, erosion at start/mid, seed
    for nm,t0,n,r0,r1,h0,h1,wm_,g0,e0,e1,sd in(('Front',HIT+1,11,2.2,15.5,2.,12.,0.,1.5,.30,.46,17.),('Outer',HIT+2,30,1.9,9.2,2.1,7.7,0.,1.9,.30,.46,3.),('Inner',HIT+4,28,1.5,7.6,1.5,5.5,.55,1.35,.38,.54,29.),('Gold',HIT+8,30,1.6,7.0,.8,2.6,1.,1.35,.38,.54,8.),('Echo',HIT+22,40,2.4,11.,.9,3.4,0.,1.1,.42,.60,41.)):
        o=mat(dm_mesh.obj('Pressure_Shell_'+nm,L[6],True),dm);o.display_type='WIRE';span(o,t0,t0+n);m,ids=R.attach(o,sw,'Swell');R.sock(m,ids,'Seed').value=sd+1;key(o,R.path(m,ids,'Amount'),[(t0,.015,*SO),(t0+n,.055)])
        key3(o,'scale',[(t0,(r0,r0,h0),*CO),(t0+n,(r1,r1,h1))]);prop(o,seed=sd,warm=wm_,sweep=[(t0,-.1,*CO),(t0+n*.7,1.15)],erode=[(t0,e0,*SO),(t0+n*.34,e1,*IO),(t0+n-1,1.12)],gain=[(t0,1.5*g0,*SO),(t0+n*.3,g0,*IO),(t0+n,.5*g0)])
    wl=E3.wall_mat()
    for nm,t0,n,r0,r1,h0,h1,g0,cl,sd in(('Main',HIT+1,44,1.0,10.5,3.4,1.5,1.5,0.,5.),('Second',HIT+7,46,.9,7.6,2.2,.9,1.1,.15,31.),('Echo',HIT+23,48,1.6,10.,1.5,.6,.8,.75,57.)):
        o=mat(E3.curtain(int(sd),flare=.18,fold=.085,twist=.10).obj('Blast_Wall_'+nm,L[8],True),wl);o.display_type='WIRE';span(o,t0,t0+n);xy(o,'scale',[(t0,r0,*CO),(t0+n,r1)]);key(o,'scale',[(t0,h0*.25,*XO),(t0+7,h0,*IO),(t0+n,h1)],2);prop(o,seed=sd,cool=cl,erode=[(t0,0.,*SI),(t0+n*.4,.30,*IO),(t0+n-1,1.1)],gain=[(t0,1.7*g0,*SO),(t0+10,g0,*IO),(t0+n,.2*g0)])
    ar=E3.air_mat();ag=E3.wave()
    for nm,t0,n,z,r1,w1,cl,g0,sd in(('Mid',HIT+3,22,7.4,8.6,6.,1.,.85,37.),('High',HIT+7,22,10.4,6.4,4.6,1.,.65,61.)):
        o=mat(E3.disc().obj('Air_Ring_'+nm,L[6],True),ar);o.display_type='WIRE';o.location.z=z;span(o,t0,t0+n);m,ids=R.attach(o,ag,'Wave');P=lambda k:R.path(m,ids,k);R.sock(m,ids,'Seed').value=sd;R.sock(m,ids,'Breakup').value=.02;R.sock(m,ids,'Height').value=.03;key(o,P('Radius'),[(t0,1.1,*CO),(t0+n,r1)]);key(o,P('Width'),[(t0,.3,*SO),(t0+n,w1)]);prop(o,seed=sd,cool=cl,erode=[(t0,0.,*SI),(t0+n-1,1.1)],gain=[(t0,1.7*g0,*SO),(t0+n,.4*g0)])
    wg=E3.wave();wm=E3.wave_mat();d=E3.disc()
    for nm,t0,t1,R0,R1,W0,W1,Hp,Hq,cool,cb,g0,sd,br in(('Fast',HIT+1,HIT+30,.6,14.,.7,3.4,.22,.06,.85,0.,1.1,3.,.02),('Main',HIT+2,HIT+74,.7,9.6,1.2,5.2,1.45,.20,0.,.30,1.6,11.,.035),('Deep',HIT+14,HIT+112,.5,7.4,.7,3.8,.70,.10,.05,.6,.75,23.,.05)):
        o=mat(d.obj('Wave_'+nm,L[8],True),wm);span(o,t0,t1);m,ids=R.attach(o,wg,'Wave');P=lambda k:R.path(m,ids,k);R.sock(m,ids,'Seed').value=sd;R.sock(m,ids,'Breakup').value=br
        key(o,P('Radius'),[(t0,R0,*CO),(t1,R1)]);key(o,P('Width'),[(t0,W0,*SO),(t1,W1)]);key(o,P('Height'),[(t0,Hp*.25,*XO),(t0+9,Hp,*IO),(t1,Hq)]);prop(o,seed=sd,calm=.8 if nm=='Fast' else [(t0,0.),(t0+20,.1,*IO),(t1,.9)],cool=cool,coolback=cb,erode=[(t0,0.),(t0+(t1-t0)*.30,.10,*IO),(t1,1.)],gain=[(t0,1.6*g0,*SO),(t0+14,g0,*IO),(t1,.35*g0)])
    for nm,t0,t1,R0,W0,hp,cool,g0,sd in(('Gather_A',74,126,5.2,-3.6,.10,.25,1.0,51.),('Gather_B',98,HIT,5.4,-4.2,.20,.80,1.35,67.)):
        o=mat(d.obj('Wave_'+nm,L[8],True),wm);span(o,t0,t1);m,ids=R.attach(o,wg,'Wave');P=lambda k:R.path(m,ids,k);R.sock(m,ids,'Seed').value=sd;R.sock(m,ids,'Breakup').value=.07
        key(o,P('Radius'),[(t0,R0,*CI),(t1,.35)]);key(o,P('Width'),[(t0,W0*.6,*IO),(t1-10,W0,*IO),(t1,W0*.35)]);key(o,P('Height'),[(t0,hp*.4,*IO),(t1,hp*2.2)]);key(o,'rotation_euler',[(t0,0.,*CI),(t1,1.5)],2);prop(o,seed=sd,calm=1.,cool=cool,coolback=.5,erode=0.,gain=[(t0,0.,*IO),(t0+14,g0*.7,*IO),(t1-4,g0*1.5,*SI),(t1,0.)])
    # Residue: slow light left in the floor
    for nm,t0,t1,R0,R1,W1,cool,g0,sd in(('Residue_A',206,318,2.4,3.9,1.8,.10,.40,71.),('Residue_B',226,334,1.4,3.0,1.6,.85,.40,83.)):
        o=mat(d.obj('Wave_'+nm,L[10],True),wm);span(o,t0,t1);m,ids=R.attach(o,wg,'Wave');P=lambda k:R.path(m,ids,k);R.sock(m,ids,'Seed').value=sd;R.sock(m,ids,'Breakup').value=.11
        key(o,P('Radius'),[(t0,R0,*SO),(t1,R1)]);R.sock(m,ids,'Width').value=W1;R.sock(m,ids,'Height').value=.10;prop(o,seed=sd,cool=cool,coolback=.6,erode=[(t0,.55,*SO),(t0+34,.18,*IO),(t1,1.02)],gain=[(t0,0.,*IO),(t0+26,g0,*IO),(t1,.1)])
    o=mat(E3.fins().obj('Ray_Fins',L[8],True),E3.fin_mat());o.display_type='WIRE';t0,t1=HIT+1,HIT+64;span(o,t0,t1);xy(o,'scale',[(t0,.7,*CO),(t0+20,SHARD,*IO),(t1,SHARD*1.06)]);key(o,'scale',[(t0,.2,*XO),(t0+8,2.0,*IO),(t0+26,1.3,*IO),(t1,.3)],2);prop(o,gain=[(t0,1.7,*SO),(t0+12,1.1,*IO),(t1,0.)])
    # Pillar: a guide beam before contact, then nested sheets that climb at different speeds
    pm=E3.pillar_mat()
    for nm,seed,t0,t1,r0,r1,v,tw,heat,cool,g0,fr in(('Guide',31,104,HIT+2,.15,.12,-2.6,.5,.10,.70,.42,.8),('Heart',3,HIT+1,HIT+72,.6,1.15,3.4,.5,.42,0.,1.0,.06),('Sheath',13,HIT+2,HIT+92,1.,2.3,2.4,-.6,.14,0.,1.6,.12),('Mantle',21,HIT+4,HIT+100,1.3,3.7,1.6,.45,.02,.0,1.45,.12),('Halo',41,HIT+6,HIT+106,1.6,5.1,1.1,-.35,.04,.95,1.35,.12)):
        o=mat(E3.tube(seed,fold=.05,twist=.3,foot=.08,m=56).obj('Pillar_'+nm,L[7],True),pm);o.display_type='WIRE';o.scale.z=34.;span(o,t0,t1)
        if nm=='Guide':xy(o,'scale',[(t0,.9,*IO),(DROP,r0,*CI),(HIT,r1)]);q=dict(head=99.,tail=[(t0,UP+4.,*IO),(126,-3.)],gain=[(t0,0.,*IO),(123,g0,*LN),(HIT,g0*2.4,*SO),(t1,0.)])
        else:xy(o,'scale',[(t0,r0*.5,*XO),(t0+16,r1,*IO),(t0+46,r1*.92,*IO),(t1,r1*.55)]);q=dict(head=[(t0,3.,*CO),(t0+9,44.)],tail=[(0,-5.),(HIT+44,-5.,*IO),(t1,22.)],gain=[(t0,1.7*g0,*SO),(t0+16,g0,*IO),(HIT+52,g0*.62,*IO),(t1,0.)])
        prop(o,seed=float(seed),speed=v,twist=tw,heat=heat,cool=cool,front=fr,open=float(nm=='Guide'),**q)
    # Release: what is left of the sword climbs away as thin light
    for nm,seed,t0,t1,r0,r1,v,tw,cool,g0 in(('Release_Gold',51,172,318,.8,1.5,1.6,.6,0.,.75),('Release_Sky',61,184,344,1.0,2.6,1.2,-.5,.9,.85)):
        o=mat(E3.tube(seed,foot=.5).obj('Pillar_'+nm,L[10],True),pm);o.display_type='WIRE';o.scale.z=34.;span(o,t0,t1);xy(o,'scale',[(t0,r0,*SO),(t1,r1)]);prop(o,seed=float(seed),speed=v,twist=tw,heat=.10,cool=cool,front=.5,open=[(t0,0.),(t0+20,0.,*IO),(t0+50,1.)],head=[(t0,1.,*IO),(t0+60,40.)],tail=[(t0,-5.,*IO),(t0+40,-3.,*IO),(t1,26.)],gain=[(t0,0.,*IO),(t0+26,g0,*IO),(t0+60,g0*.8,*IO),(t1,0.)])
    # Afterimages: three trailing the fall
    am=E3.phantom_mat();h=F.wing_plane()
    for i in range(5):
        for sd,me in((1,h),(-1,F.mirror(h))):
            o=mat(me.obj(f'Afterimage_{i}_{"LR"[sd>0]}',L[5],True),am);o.parent=root;o.display_type='WIRE';span(o,FALL+5,HIT+14);k=i+1;key(o,'location',[(FALL+5,0.,*SI),(HIT-1,1.45*k,*LN),(HIT+1,1.5*k,*CO),(HIT+14,.1*k)],2);key3(o,'scale',[(FALL+5,one(1.)),(HIT,(1+.07*k,1+.2*k,1.04+.05*k)),(HIT+14,(1+.12*k,1+.2*k,1.))]);prop(o,cool=.22*k,erode=[(FALL+5,0.),(HIT,.10*k),(HIT+14,.9)],gain=[(FALL+5,0.,*SI),(HIT-5,.62/k**.7,*LN),(HIT+14,.1/k)])
    wm_=E3.comet_mat()
    for nm,seed,r,Lz,v,heat,cool,cb,g0,fr in(('Core',3,.95,12.5,1.5,.40,0.,.10,1.8,.10),('Gold',7,1.85,15.,1.1,.10,0.,.20,1.9,.12),('Sky',15,2.75,17.,.8,.06,.85,.3,1.9,.16)):
        o=mat(E3.comet(seed).obj('Wake_'+nm,L[5],True),wm_);o.parent=root;o.display_type='WIRE';o.location.z=-3.3;span(o,FALL+2,HIT+22);xy(o,'scale',[(FALL+2,r*.35,*IO),(HIT-5,r*.95,*LN),(HIT,r*.82,*CO),(HIT+22,r*1.15)]);key(o,'scale',[(FALL+2,1.5,*IO),(HIT-6,Lz*1.05,*LN),(HIT,Lz*1.3,*CO),(HIT+22,Lz*1.5)],2)
        prop(o,seed=float(seed),speed=v,heat=heat,cool=cool,coolback=cb,front=fr,gain=[(FALL+2,0.,*IO),(HIT-9,g0*.9,*LN),(HIT,g0*1.3,*SO),(HIT+22,0.)])
    o=mat(E3.bow().obj('Bow_Shock',L[5],True),E3.bow_mat());o.parent=root;o.display_type='WIRE';o.location.z=-5.05;span(o,FALL+7,HIT+1);xy(o,'scale',[(FALL+7,.5,*SI),(HIT-2,1.75)]);key(o,'scale',[(FALL+7,2.,*SI),(HIT-2,6.2)],2);prop(o,gain=[(FALL+7,0.,*SI),(HIT-6,1.25,*LN),(HIT,1.6)])
    # The path it has crossed stays lit and becomes the pillar; before that, the ground sends light up to the sky
    gz=[(f,(SKY+.74-(SKY+.64-REST)*max(0,(f-FALL-3)/(HIT-FALL-3))**2)*BIG) for f in range(FALL+3,HIT+1)]
    for nm,seed,r,cool,g0 in(('Path_Gold',71,.30,0.,.38),('Path_Sky',77,.62,.9,.26)):
        o=mat(E3.tube(seed,fold=.05,twist=.2,foot=0.,m=56).obj('Pillar_'+nm,L[5],True),pm);o.display_type='WIRE';o.scale.z=34.;span(o,FALL+4,HIT+16);xy(o,'scale',[(FALL+4,r),(HIT+16,r*1.5)]);prop(o,seed=float(seed),speed=2.2,twist=.2,heat=.06,cool=cool,front=.4,open=1.,head=(SKY+.6)*BIG+3.,tail=[(f,z+.5,*LN) for f,z in gz]+[(HIT+6,-3.)],gain=[(FALL+4,0.,*IO),(HIT-6,g0,*LN),(HIT,g0*1.6,*SO),(HIT+16,0.)])
    for nm,seed,t0,t1,r,cool,g0 in(('Rise_Sky',81,4,78,2.2,.95,.75),('Rise_Gold',87,12,90,1.15,0.,.70)):
        o=mat(E3.tube(seed,fold=.06,twist=.4,foot=.5,m=56).obj('Pillar_'+nm,L[4],True),pm);o.display_type='WIRE';o.scale.z=34.;span(o,t0,t1);xy(o,'scale',[(t0,r*1.5,*IO),(t1,r*.45)]);prop(o,seed=float(seed),speed=2.6,twist=.4,heat=.10,cool=cool,front=.6,open=1.,head=[(t0,.5,*IO),(t0+40,UP+7.)],tail=[(t0,-4.,*IO),(t0+26,-2.,*IO),(t1,UP+3.)],gain=[(t0,0.,*SO),(t0+10,g0,*IO),(t1-18,g0,*IO),(t1,0.)])
    cr=E3.splinter_mat()
    # Crystals of light: an uneven sunburst that stands, loosens from the ground, then floats apart
    rng=np.random.default_rng(23);u=rng.uniform
    # Few, large, deliberate: five lead pieces, then smaller answers
    H=[(.18,1.95,2.75,.30,24),(2.86,2.05,3.05,.33,23),(1.05,2.3,2.3,.26,20),(2.20,2.4,2.5,.27,18),(3.62,2.35,1.55,.22,36),(-.48,2.45,1.75,.24,36),
       (.62,3.2,1.35,.17,38),(2.52,3.4,1.5,.18,38),(4.15,2.5,.85,.15,48),(5.20,2.6,.95,.16,48),(3.22,3.7,.95,.13,48),(-.10,3.75,1.05,.14,48)]
    for i,(a,r,h,w,tilt) in enumerate(H):
        o=mat(E3.splinter(h,w,h*(.13+.05*(i%3))*(1 if cos(a)<0 else -1) if 0 else h*(.012+.018*(i%3))*(1 if i%4<2 else -1),100+i,i<8).obj(f'Splinter_{i:02}',L[9],True),cr);t0=HIT+6+int(r*2.6)+i%3;u0=206+int(u(0,34));u1=min(u0+int(u(54,72)),326);span(o,t0,u1);o['seed']=(.12,.45,.71,.30,.55,.22,.66,.05,.52,.81,.38,.17)[i]
        c=np.array([r*cos(a),r*sin(a)*.95]);tl=rad(tilt*(.55,1.25,.8,1.4,1.1,.7,1.5,.9,1.2,.75,1.3,1.)[i]);yaw=a+pi+u(-.5,.5)
        o.rotation_mode='QUATERNION'
        from mathutils import Quaternion,Vector
        lean=Quaternion((-sin(a),cos(a),0),tl)@Quaternion((0,0,1),yaw);spin=Quaternion(Vector((u(-1,1),u(-1,1),u(-.4,1))).normalized(),u(.35,.9))@lean;over=Quaternion((-sin(a),cos(a),0),tl*.35)@Quaternion((0,0,1),yaw)
        for k in range(4):key(o,'rotation_quaternion',[(t0,over[k],*XO),(t0+13,lean[k]),(HIT+52,lean[k],*IO),(u1,spin[k])],k)
        up=u(.8,1.7);d=c/np.hypot(*c)
        lv=(.55,.30,.95,.42,.80,.34,1.25,.22,.62,.90,.28,1.05)[i];key(o,'location',[(t0,-h*.55,*XO),(t0+13,lv+.16,*IO),(t0+34,lv,*IO),(HIT+96,lv+.26+h*.08,*IO),(u1,lv+up)],2)
        for k in(0,1):key(o,'location',[(t0,c[k]*.55,*XO),(t0+12,c[k]),(HIT+50,c[k],*IO),(u1,c[k]+d[k]*u(.25,.6))],k)
        key3(o,'scale',[(t0,(.5,.5,.35),*BO),(t0+10,one(1.)),(u0,one(1.),*SI),(u1,one(.72))]);prop(o,gain=[(t0,2.2,*SO),(t0+16,1.25,*IO),(u0,1.15)],dissolve=[(0,0.),(u0,0.,*IO),(u1-1,1.)])

def seal(L):
    o=mat(E3.motif().obj('Ground_Script',L[3]),E3.motif_mat());o.location.z=.014;o.scale=(SHARD,SHARD,1.);span(o,6,330)
    # The same script opens in the sky; the blade falls from one to the other
    q=mat(E3.motif().obj('Sky_Script',L[2]),E3.motif_mat());q.location.z=SKY*BIG+.9;q.scale=(1.12,1.12,1.);span(q,16,HIT);key(q,'rotation_euler',[(16,-.5,*CO),(FALL,0.,*SI),(HIT-2,.25)],2);prop(q,written=[(16,.05,*IO),(78,1.08)],pen=[(16,1.2),(76,.8,*IO),(84,0.)],idle=[(16,.6,*IO),(70,1.5)],front=[(FALL-12,0.,*CO),(FALL+4,1.12)],gain=[(0,0.),(FALL-12,.8,*IO),(FALL,1.25,*SO),(HIT-2,.2)],dissolve=[(0,0.),(FALL+6,0.,*IO),(HIT-1,1.)])
    prop(o,written=[(6,.10,*IO),(60,.36,*IO),(98,.42,*CI),(130,1.08)],pen=[(6,.5),(98,.6,*IO),(116,1.2,*IO),(136,0.)],idle=[(6,0.,*IO),(40,.55,*IO),(98,.6,*IO),(130,1.1)],front=[(HIT-1,0.,*CO),(HIT+17,1.12)],gain=[(0,0.),(HIT-1,0.,*LN),(HIT+1,1.5,*SO),(HIT+24,1.0,*IO),(200,.75,*IO),(310,.35)],dissolve=[(0,0.),(206,0.,*IO),(318,1.)])

def particles(L,lib):
    bp=R.burst();rng=np.random.default_rng(7);u=rng.uniform;bc=S.coll('Crystal bodies',lib);fm=E3.splinter_mat(True)
    for i in range(3):M=F.Mesh().merge(E3.splinter(1.,(.12,.16,.08)[i],(.02,.05,.0)[i],50+i,i==0),lambda v:(v[0],v[1],v[2]-.5));mat(M.obj(f'{i}_Splinter',bc,True),fm)
    mc=S.coll('Mote bodies',lib);mat(F.sliver().obj('0_Mote',mc),MT.mote());lib.hide_render=lib.hide_viewport=True
    def cloud(name,c,bodies,a,b,**at):
        n=len(at['pos'])
        for k in('ptint','turn','seed','body','swirl'):at.setdefault(k,np.zeros(n))
        o=R.points(name,c,n,at);m,ids=R.attach(o,bp,'Particles');R.sock(m,ids,'Bodies').value=bodies;key(o,R.path(m,ids,'Time'),[(0,0.),(360,6.)],interp='LINEAR');span(o,a,b)
    def unit(n):v=rng.normal(size=(n,3));return v/np.linalg.norm(v,axis=1)[:,None]
    P={}
    for n,sz,sp,dr,lf,dl,el in((7,(.75,1.15),(15,20.),(4.2,5.0),(2.2,2.9),(1,5),(26,58)),(16,(.28,.50),(16,28.),(4.6,6.2),(1.6,2.5),(0,7),(14,68)),(22,(.10,.18),(18,34.),(4.6,7.),(.9,1.9),(0,10),(8,80))):
        for i in range(n):
            a=tau*(i+u(-.4,.4))/n;a=a if abs(cos(a))>.5 else (pi*round(a/pi)+(.9 if sin(2*a)>0 else -.9)*u(.4,1.));e=rad(u(*el));d=np.array([cos(a)*cos(e),sin(a)*cos(e)*.85,sin(e)])
            for k,v in dict(pos=d*[.5,.5,0]+[0,0,.2],vel=d*u(*sp),drag=u(*dr),lift=u(-.45,-.05) if sz[0]>.1 else u(-.1,.4),life=u(*lf),delay=(HIT+2+u(*dl))/60,size=u(*sz),axis=unit(1)[0],spin=u(.5,2.4)*rng.choice([-1,1]),turn=u(0,6),seed=u(0,1),body=float(rng.integers(0,3)),swirl=u(-.12,.12),long=u(.9,1.4)).items():P.setdefault(k,[]).append(v)
    cloud('Divine_Fragments',L[9],bc,HIT+2,322,**{k:np.array(v,float) for k,v in P.items()})
    # Splinters of light carried flat along the ground by the wall
    n=120;a=tau*(np.arange(n)+u(-.5,.5,n))/n;e=np.radians(u(3,20,n));sp=u(16,40,n);dr=u(2.6,4.2,n);dv=np.stack([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)],1)
    cloud('Shock_Sparks',L[8],mc,HIT+1,HIT+100,pos=dv*[1.,1.,0]+[0,0,.12],vel=dv*sp[:,None],drag=dr,lift=u(-.5,.1,n),life=u(.5,1.35,n),delay=(HIT+1+u(0,6,n))/60,size=u(.10,.30,n),axis=unit(n),spin=u(-.4,.4,n),ptint=(u(0,1,n)<.45).astype(float),long=u(2.2,5.,n))
    n=46;a=u(0,tau,n);r=u(3.,8.5,n);ps=np.stack([r*np.cos(a),r*np.sin(a),u(.05,.6,n)],1);k=u(1.1,1.7,n)
    ps[:,2]=UP+1.5+u(-4.5,5.5,n);cloud('Motes_Gathering',L[4],mc,4,132,pos=ps,vel=np.c_[-ps[:,:2]*k[:,None]*.96,u(.3,1.6,n)],drag=k,lift=u(.5,2.2,n),life=u(.8,1.5,n),delay=u(.07,.85,n),size=u(.14,.34,n),axis=unit(n),spin=u(-2,2,n),ptint=(u(0,1,n)<.5).astype(float),swirl=u(.5,1.3,n),long=u(1.2,2.4,n))
    # The sword comes apart: every piece starts on the surface it belongs to, at the moment the shader lets go there
    Q={}
    for M,cnt,u0,u1,sz in((F.half_blade(),150,232,276,(.24,.74)),(F.wing_plane(),140,222,280,(.22,.64)),(F.mantle(),44,216,272,(.18,.46)),(F.core(),22,262,306,(.14,.32))):
        Vv=np.array(M.v);Aa=np.array(M.a)
        for j in range(cnt):
            q=rng.integers(len(Vv));w=Vv[q]*[rng.choice([-1,1]),1,1];al=Aa[q,1];d=min(.98,.3+.4*(1-al)+u(-.05,.05));dl=warp(u0+(u1-u0)*2/pi*math.acos(1-d))/60;out=np.array([w[0],w[1]*2,0]);out=out/(np.linalg.norm(out)+.2)
            for k,v in dict(pos=(w+[0,0,REST-SINK])*BIG,vel=out*u(.5,2.6)+[0,0,u(1.2,4.6)],drag=u(.7,1.4),lift=u(1.2,4.6),life=min(u(1.5,2.9),5.72-dl),delay=dl,size=u(*sz)*u(.7,1.3),axis=unit(1)[0],spin=u(-1.6,1.6),turn=u(-.5,.5),seed=u(0,1),body=float(rng.integers(0,3)),swirl=u(.05,.5),long=u(.9,1.7)).items():Q.setdefault(k,[]).append(v)
    cloud('Sword_Pieces',L[9],bc,160,350,**{k:np.array(v,float) for k,v in Q.items()})
    n=70;a=u(0,tau,n);r=4.4*np.sqrt(u(.02,1,n));ps=np.stack([r*np.cos(a),r*np.sin(a),u(.05,3.6,n)*u(0,1,n)],1)
    cloud('Motes_Rising',L[10],mc,180,359,pos=ps,vel=np.c_[u(-.2,.2,n),u(-.2,.2,n),u(.3,.9,n)],drag=u(.5,1.1,n),lift=u(.02,.2,n),life=u(1.,1.4,n),delay=u(3.05,4.55,n),size=u(.06,.14,n),axis=unit(n),spin=u(-2,2,n),ptint=(u(0,1,n)<.5).astype(float),swirl=u(-.5,.5,n),long=u(1.,2.,n))

def light(c,root):
    E=lambda o,k:key(o.data,'energy',k);warm=(1.,.70,.38);cool=(.50,.70,1.)
    a=S.light(c,'Sword_Light','POINT',(0,-.75,-2.3),0,(1.,.80,.55),.45);a.parent=root;E(a,[(0,0.),(46,0.,*IO),(98,110.,*IO),(110,170.,*IO),(115,120.,*IO),(123,260.,*LN),(HIT-2,330.,*LN),(HIT,120.,*IO),(HIT+40,150.,*IO),(225,100.,*IO),(306,0.)])
    b=S.light(c,'Impact_Light','POINT',(0,-.62,.8),0,warm,.35);E(b,[(0,0.),(HIT-1,0.,*LN),(HIT+1,4200.,*SO),(HIT+5,1000.,*SO),(HIT+26,420.,*SO),(HIT+80,120.,*IO),(290,0.)]);key(b,'location',[(HIT,.45,*XO),(HIT+14,2.6,*IO),(HIT+60,.9)],2)
    # Cool counter light from behind keeps gold from flooding the frame
    d=S.light(c,'Sky_Rim','AREA',(-4.5,5.5,7.5),0,cool,4.);d.rotation_euler=(rad(-42),0,rad(-141)+pi);E(d,[(0,0.),(30,0.,*IO),(98,90.,*IO),(HIT,110.,*SO),(HIT+10,210.,*IO),(230,110.,*IO),(326,0.)])
    from mathutils import Vector
    d.rotation_euler=(Vector((0,0,1.6))-d.location).to_track_quat('-Z','Y').to_euler()
    h=S.light(c,'Pillar_Light','AREA',(0,.9,4.6),0,(1.,.84,.62),2.2);h.data.shape='RECTANGLE';h.data.size=2.4;h.data.size_y=8.;h.rotation_euler=(rad(90),0,0);E(h,[(0,0.),(HIT+2,0.,*XO),(HIT+12,320.,*IO),(HIT+50,170.,*IO),(HIT+100,0.)])
    f=S.light(c,'Ground_Glow','POINT',(0,0,.5),0,warm,.6,use_shadow=False);E(f,[(0,0.),(2,0.,*IO),(40,8.,*IO),(123,40.,*LN),(HIT,20.,*IO),(HIT+34,50.,*IO),(230,26.,*IO),(330,0.)])
    for o in(a,b,f,h):o.data.volume_factor=.55;o.data.specular_factor=.30

DIM=[(0,0.),(70,0.,*IO),(FALL,.20,*LN),(HIT,.40,*XO),(HIT+2,.0,*SO),(HIT+9,.30,*IO),(HIT+34,.36,*IO),(255,0.)]   # the room darkens before contact

KN=((0,0),(36,16),(112,94),(127,FALL+1),(141,141),(181,148),(206,149),(306,213),(360,360))
def warp(f):return float(np.interp(f,[a for a,_ in KN],[b for _,b in KN]))
def retime(objs):
    """Move authored keys onto the new beats: earlier forming, long fall, early break-up."""
    for o in objs:
        ad=o.animation_data
        if not(ad and ad.action):continue
        for ly in ad.action.layers:
            for stp in ly.strips:
                for cb in stp.channelbags:
                    for fc in cb.fcurves:
                        for p in fc.keyframe_points:p.co.x=round(warp(p.co.x))
                        fc.update()

def build(w=540,h=480,samples=64):
    s=S.scene('Celestial Judgment V5',w,h,samples);gr=E3.grade(s);top=S.coll('CELESTIAL JUDGMENT V5');L=[S.coll(n,top) for n in LAYERS];st=S.coll('Stage');lib=S.coll('Library (instanced bodies)');fl=S.floor(st)
    prop(fl,dim=DIM)
    bk=s.world.node_tree.nodes['Backdrop'];ad=s.world.node_tree.animation_data_create();ad.action=bpy.data.actions.new('Backdrop Action');fc=ad.action.fcurve_ensure_for_datablock(s.world.node_tree,'nodes["Backdrop"].inputs[1].default_value')
    for q in DIM:p=fc.keyframe_points.insert(q[0],1-q[1]);p.interpolation,p.easing=(q[2:]+('SINE','EASE_IN_OUT'))[:2] if len(q)>3 else (q[2] if len(q)>2 else 'LINEAR','AUTO')
    prop(fl,front=[(HIT-1,0.,*CO),(HIT+20,13.)],energy=[(0,0.),(HIT-1,0.,*XO),(HIT+3,.75,*SO),(HIT+30,.30,*IO),(240,.16,*IO),(322,0.)])
    e=s.eevee;e.volumetric_tile_size='4';e.volumetric_samples=128;e.volumetric_start=5.;e.volumetric_end=48.;e.use_volumetric_shadows=True;e.volumetric_shadow_samples=8
    root,cr=sword(L);loc=root.animation_data.action;veils(L,root);keep=[(p.co.x,p) for ly in loc.layers for stp in ly.strips for cb in stp.channelbags for fc in cb.fcurves if fc.data_path=='location' for p in fc.keyframe_points];hold=[x for x,_ in keep]
    retime([o for c in(L[0],L[1],L[2],L[5]) for o in c.objects])
    for x,(_,p) in zip(hold,keep):p.co.x=x
    seal(L);impact(L,root);ribbons(L,root);particles(L,lib);light(L[11],root);retime([bpy.data.objects['Pillar_Guide'],bpy.data.objects['Sword_Light']])
    me=bpy.data.meshes.new('Atmosphere');X=7.6;v=[(x,y,z) for z in(.0,30.) for x,y in((-X,-X),(X,-X),(X,X),(-X,X))];me.from_pydata(v,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);a=bpy.data.objects.new('Atmosphere',me);L[7].objects.link(a);mat(a,E3.pillar_volume());a.display_type='BOUNDS';span(a,34,344)
    prop(a,front=.18,haze=[(34,0.,*IO),(100,.022,*IO),(HIT,.022,*SO),(HIT+12,.014,*IO),(230,.018,*IO),(342,0.)],column=[(0,0.),(HIT-2,0.,*LN),(HIT+1,1.2,*XO),(HIT+12,.80,*IO),(HIT+48,.50,*IO),(HIT+100,0.)],radius=[(106,1.3,*IO),(HIT,1.1,*XO),(HIT+14,2.1,*IO),(HIT+60,1.95,*IO),(HIT+100,1.3)],height=[(0,32.)])
    orb=empty('Camera_Orbit',st,None,(0,0,0));orb.driver_add('rotation_euler',2).driver.expression='0.085*sin(6.2831853*frame/360)'
    jolt=empty('Camera_Jolt',st,orb);key(jolt,'location',[(HIT-1,0.,*LN)]+[(HIT+1+2*i,.24*math.exp(-i*.42)*(-1)**(i+1),*IO) for i in range(9)]+[(HIT+21,0.)],2);key(jolt,'location',[(HIT-1,0.,*LN)]+[(HIT+2+3*i,.13*math.exp(-i*.55)*(-1)**i,*IO) for i in range(6)]+[(HIT+22,0.)],0)
    # Low, wide and close. It drops toward the contact with the blade, then eases back to where it began.
    d=bpy.data.cameras.new('Camera');d.lens=33;d.sensor_fit='VERTICAL';d.sensor_height=24;d.clip_end=200;cam=bpy.data.objects.new('Camera',d);st.objects.link(cam);cam.parent=jolt;s.camera=cam
    # Far and low while it forms, so sky and ground share the frame; rushes in with the fall; withdraws as the pieces rise
    key(cam,'location',[(0,-37.,*IO),(80,-35.5,*IO),(FALL+5,-36.8,*CI),(HIT+1,-20.,*CO),(HIT+14,-23.4,*SO),(HIT+46,-21.5,*IO),(300,-36.6,*IO),(359,-37.)],1);key(cam,'location',[(0,1.5,*IO),(FALL+5,1.5,*CI),(HIT+1,2.6,*CO),(HIT+14,3.1,*IO),(HIT+46,2.9,*IO),(300,1.5),(359,1.5)],2)
    key(cam,'rotation_euler',[(0,rad(103.6),*IO),(FALL+5,rad(103.6),*CI),(HIT+1,rad(94.8),*CO),(HIT+14,rad(94.2),*SO),(HIT+46,rad(95.),*IO),(300,rad(103.6)),(359,rad(103.6))],0)
    gc=bpy.data.cameras.new('Game_Camera');gc.lens=24;gc.sensor_fit='VERTICAL';gc.sensor_height=24;gc.clip_end=200;go=bpy.data.objects.new('Game_Camera',gc);st.objects.link(go);go.location=(9.5,-17.,12.5);go.rotation_euler=(Vector_((0,0,4.2))-go.location).to_track_quat('-Z','Y').to_euler()
    from bpy_extras.object_utils import world_to_camera_view as wc
    from mathutils import Vector
    cy=[]
    for f in range(0,360,3):s.frame_set(f);p=wc(s,cam,Vector((0,0,0)));cy.append((f,p.y))
    E3.keynode(gr,'cy',cy);E3.keynode(gr,'ring',[(0,.04),(HIT,.04,'CUBIC','EASE_OUT'),(HIT+18,.75)]);E3.keynode(gr,'push',[(0,0.),(HIT-1,0.),(HIT+1,.042,'SINE','EASE_OUT'),(HIT+18,0.)]);E3.keynode(gr,'heat',[(0,0.),(100,0.,'SINE','EASE_IN_OUT'),(124,.010),(HIT,.016,'EXPO','EASE_OUT'),(HIT+6,.012,'SINE','EASE_OUT'),(HIT+40,.005,'SINE','EASE_IN_OUT'),(HIT+110,0.)])
    for n,f in(('Summoning',0),('Formation in the sky',18),('Raise',82),('Heavenly descent',FALL),('Impact',HIT),('Break-up',173),('Residue',236)):s.timeline_markers.new(n,frame=f)
    for o in bpy.data.objects:
        if o.type=='MESH' and any(m and m.name.startswith('CJ5') for m in o.data.materials) and o.name!='Atmosphere':o.visible_shadow=False    # light does not block light
    s.frame_set(0);return s

if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve();s=build();bpy.ops.outliner.orphans_purge(do_recursive=True)
    s.render.filepath='//';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);print('BUILT',len(bpy.data.objects),'objects',sum(len(m.polygons) for m in bpy.data.meshes),'faces')
