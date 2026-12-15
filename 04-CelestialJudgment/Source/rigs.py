"""Geometry Nodes systems: draw-on window, comet window, closed-form particle simulation.
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy
import numpy as np
from nodes import G,V,layout

def tree(name,inputs):
    t=bpy.data.node_groups.new(name,'GeometryNodeTree');t.is_modifier=True
    t.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    t.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    ids={}
    for n,(kind,d) in inputs.items():
        s=t.interface.new_socket(n,in_out='INPUT',socket_type='NodeSocket'+kind);ids[n]=s.identifier
        if d is not None:s.default_value=d
    g=G(t);i=g.node('NodeGroupInput');o=g.node('NodeGroupOutput')
    return t,g,i,o,ids
def named(g,n,kind='FLOAT'):
    key=('A',n)
    if key not in g.cache:
        q=g.node('GeometryNodeInputNamedAttribute',data_type=kind,label=n);q.inputs[0].default_value=n;g.cache[key]=q
    return V(g,g.cache[key].outputs[0])
def store(g,geo,n,v,domain='POINT',kind='FLOAT'):
    q=g.node('GeometryNodeStoreNamedAttribute',data_type=kind,domain=domain,label='Store '+n);g.links.new(geo,q.inputs[0]);q.inputs['Name'].default_value=n;g.put(q.inputs['Value'],v);return q.outputs[0]
def cull(g,geo,sel):
    q=g.node('GeometryNodeDeleteGeometry',domain='FACE');g.links.new(geo,q.inputs[0]);g.put(q.inputs[1],sel);return q.outputs[0]

def reveal():
    """Draw-on. Faces exist only between Tail and Head of the stored draw order."""
    t,g,i,o,ids=tree('CJ Reveal',dict(Head=('Float',0.),Tail=('Float',-1.)))
    d=named(g,'draw');H,T=V(g,i.outputs['Head']),V(g,i.outputs['Tail'])
    x=store(g,i.outputs[0],'age',H-d);x=store(g,x,'win',g.sat((d-T)/(H-T)))
    x=cull(g,x,g.max(g.gt(d,H),g.lt(d,T)));g.links.new(x,o.inputs[0]);layout(t);return t,ids

def comet():
    """Every path has its own delay and duration; the live window tapers to a point at both ends."""
    t,g,i,o,ids=tree('CJ Comet Streams',dict(Time=('Float',0.),Length=('Float',.42),Width=('Float',1.)))
    T,L,W=(V(g,i.outputs[k]) for k in('Time','Length','Width'))
    u=g.sat((T-named(g,'delay'))/named(g,'dur'));H=(u*u*(1.6-u*.6))*(L+1);d=named(g,'draw')
    win=(d-(H-L))/L
    x=store(g,i.outputs[0],'win',g.sat(win));prof=g.ss(0.,.75,win)*g.ss(1.02,.90,win)*W
    sp=g.node('GeometryNodeSetPosition');g.links.new(x,sp.inputs[0]);g.put(sp.inputs['Offset'],g.vm('SCALE',named(g,'off','FLOAT_VECTOR'),scale=prof-1));x=sp.outputs[0]
    x=cull(g,x,g.max(g.gt(win,1.02),g.lt(win,-.01)));g.links.new(x,o.inputs[0]);layout(t);return t,ids

def burst():
    """Closed-form particles. Position is a pure function of time, so scrubbing and looping are exact.
    p = p0 + v(1-exp(-kT))/k + lift T^2/2, with swirl around Z."""
    t,g,i,o,ids=tree('CJ Divine Particles',dict(Bodies=('Collection',None),Time=('Float',0.),Speed=('Float',1.),Size=('Float',1.),Life=('Float',1.)))
    A=lambda n,k='FLOAT':named(g,n,k)
    T=(V(g,i.outputs['Time'])-A('delay'));life=A('life')*V(g,i.outputs['Life']);k=A('drag')
    tt=g.max(T,0.);f=(1-g.exp(k*tt*-1))/k*V(g,i.outputs['Speed'])
    px,py,pz=g.xyz(V(g,g.node('GeometryNodeInputPosition').outputs[0]));vx,vy,vz=g.xyz(A('vel','FLOAT_VECTOR'))
    x,y,z=px+vx*f,py+vy*f,g.max(pz+vz*f+A('lift')*tt*tt*.5,.05)
    s=A('swirl')*f;c,sn=g.cos(s),g.sin(s)
    sp=g.node('GeometryNodeSetPosition');g.links.new(i.outputs[0],sp.inputs[0]);g.put(sp.inputs['Position'],g.vec(x*c-y*sn,x*sn+y*c,z))
    n=tt/life;size=A('size')*V(g,i.outputs['Size'])*g.ss(0.,.05,T)*g.ss(1.,.72,n)
    ci=g.node('GeometryNodeCollectionInfo');g.links.new(i.outputs['Bodies'],ci.inputs[0]);ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
    iop=g.node('GeometryNodeInstanceOnPoints');g.links.new(sp.outputs[0],iop.inputs['Points']);g.links.new(ci.outputs[0],iop.inputs['Instance']);iop.inputs['Pick Instance'].default_value=True
    g.put(iop.inputs['Selection'],g.gt(T,0.)*g.lt(n,1.));g.put(iop.inputs['Instance Index'],A('body'))
    r=g.node('FunctionNodeAxisAngleToRotation');g.put(r.inputs[0],A('axis','FLOAT_VECTOR'));g.put(r.inputs[1],A('turn')+A('spin')*f)
    al=g.node('FunctionNodeAlignRotationToVector',axis='Z');g.put(al.inputs['Vector'],A('vel','FLOAT_VECTOR'))
    q=g.node('FunctionNodeRotateRotation',rotation_space='GLOBAL');g.links.new(al.outputs[0],q.inputs[0]);g.links.new(r.outputs[0],q.inputs[1])
    g.links.new(q.outputs[0],iop.inputs['Rotation']);g.put(iop.inputs['Scale'],g.vec(size,size,size*A('long')))
    geo=store(g,sp.outputs[0],'f_life',n);geo=store(g,geo,'f_tint',A('ptint'));geo=store(g,geo,'f_seed',A('seed'));g.links.new(geo,iop.inputs['Points'])
    g.links.new(iop.outputs[0],o.inputs[0]);layout(t);return t,ids

def points(name,c,n,at):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in at.pop('pos')],[],[])
    for k,v in at.items():
        v=np.asarray(v,np.float32)
        if v.ndim==2:me.attributes.new(k,'FLOAT_VECTOR','POINT').data.foreach_set('vector',v.ravel())
        else:me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',v)
    o=bpy.data.objects.new(name,me);c.objects.link(o);return o
def attach(o,tr,label):
    t,ids=tr;m=o.modifiers.new(label,'NODES');m.node_group=t;return m,ids
def sock(m,ids,k):return getattr(m.properties.inputs,ids[k])
def path(m,ids,k):return f'modifiers["{m.name}"].properties.inputs.{ids[k]}.value'

def veil():
    """Cloth of light. A moving window along the sheet plus a travelling ripple; both exist in the mesh, not only in the shader."""
    t,g,i,o,ids=tree('CJ2 Veil',dict(Head=('Float',1.),Tail=('Float',0.),Ripple=('Float',.15),Seed=('Float',0.)))
    H,T,A,S=(V(g,i.outputs[k]) for k in('Head','Tail','Ripple','Seed'));d=named(g,'draw');time=V(g,g.node('GeometryNodeInputSceneTime').outputs[0]);P=V(g,g.node('GeometryNodeInputPosition').outputs[0])
    q=g.node('ShaderNodeTexNoise',noise_dimensions='4D');g.put(q.inputs['Vector'],P);g.put(q.inputs['W'],time*.9+S);g.put(q.inputs['Scale'],.85);g.put(q.inputs['Detail'],1.5)
    off=g.vm('SCALE',g.vm('SUBTRACT',V(g,q.outputs['Color']),(.5,.5,.5)),scale=A*4.*(g.ss(0.,.25,named(g,'edge'))*.6+.4))
    x=store(g,i.outputs[0],'win',g.sat((d-T)/(H-T)));x=cull(g,x,g.max(g.gt(d,H),g.lt(d,T)))
    sp=g.node('GeometryNodeSetPosition');g.links.new(x,sp.inputs[0]);g.put(sp.inputs['Offset'],off);g.links.new(sp.outputs[0],o.inputs[0]);layout(t);return t,ids
