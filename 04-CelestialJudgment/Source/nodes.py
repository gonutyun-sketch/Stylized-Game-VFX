"""Small expression layer over Blender node trees. Works for shader and geometry trees.
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy

def lin(hexa):
    h=hexa.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1.,)

PAL=dict(core='#FFF6D6',gold='#F5CB68',amber='#D99A35',white='#FFFDF4',bronze='#93622C',sky='#B9D5F5')

class V:
    """A node output socket with arithmetic."""
    def __init__(s,g,sock):s.g,s.s=g,sock
    def __add__(a,b):return a.g.m('ADD',a,b)
    __radd__=__add__
    def __sub__(a,b):return a.g.m('SUBTRACT',a,b)
    def __rsub__(a,b):return a.g.m('SUBTRACT',b,a)
    def __mul__(a,b):return a.g.m('MULTIPLY',a,b)
    __rmul__=__mul__
    def __truediv__(a,b):return a.g.m('DIVIDE',a,b)
    def __rtruediv__(a,b):return a.g.m('DIVIDE',b,a)
    def __pow__(a,b):return a.g.m('POWER',a,b)
    def __neg__(a):return a.g.m('MULTIPLY',a,-1.)

class G:
    def __init__(s,tree):s.t=tree;s.links=tree.links;s.cache={}
    def node(s,kind,**kw):
        n=s.t.nodes.new(kind)
        for k,v in kw.items():setattr(n,k,v)
        return n
    def put(s,sock,v):
        if isinstance(v,V):s.links.new(v.s,sock)
        elif v is not None:sock.default_value=v
    def m(s,op,a,b=None,c=None,clamp=False):
        n=s.node('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)):
            if v is not None:s.put(n.inputs[i],v)
        return V(s,n.outputs[0])
    def sin(s,a):return s.m('SINE',a)
    def cos(s,a):return s.m('COSINE',a)
    def abs(s,a):return s.m('ABSOLUTE',a)
    def exp(s,a):return s.m('EXPONENT',a)
    def fract(s,a):return s.m('FRACT',a)
    def max(s,a,b):return s.m('MAXIMUM',a,b)
    def min(s,a,b):return s.m('MINIMUM',a,b)
    def sat(s,a):return s.m('ADD',a,0.,clamp=True)
    def gt(s,a,b):return s.m('GREATER_THAN',a,b)
    def lt(s,a,b):return s.m('LESS_THAN',a,b)
    def lerp(s,a,b,t):return a+(b-a)*t if isinstance(a,V) or isinstance(b,V) else (t*(b-a))+a
    def ss(s,lo,hi,x):
        """Smoothstep. lo may exceed hi to invert."""
        n=s.node('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP')
        s.put(n.inputs[0],x);s.put(n.inputs[1],lo);s.put(n.inputs[2],hi)
        return V(s,n.outputs[0])
    def vec(s,x=0.,y=0.,z=0.):
        n=s.node('ShaderNodeCombineXYZ')
        for i,v in enumerate((x,y,z)):s.put(n.inputs[i],v)
        return V(s,n.outputs[0])
    def xyz(s,v):
        n=s.node('ShaderNodeSeparateXYZ');s.put(n.inputs[0],v)
        return [V(s,o) for o in n.outputs]
    def vm(s,op,a,b=None,scale=None):
        n=s.node('ShaderNodeVectorMath',operation=op);s.put(n.inputs[0],a)
        if b is not None:s.put(n.inputs[1],b)
        if scale is not None:s.put(n.inputs['Scale'],scale)
        return V(s,n.outputs['Value' if op in('DOT_PRODUCT','LENGTH','DISTANCE') else 'Vector'])
    def noise(s,vec,scale=1.,detail=2.,rough=.5,w=None,dist=0.):
        n=s.node('ShaderNodeTexNoise',noise_dimensions='4D' if w is not None else '3D')
        s.put(n.inputs['Vector'],vec)
        for k,v in (('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',dist)):s.put(n.inputs[k],v)
        if w is not None:s.put(n.inputs['W'],w)
        return V(s,n.outputs[0])
    # ---- shader only
    def attr(s,name,kind='GEOMETRY',out='Fac'):
        key=(name,kind)
        if key not in s.cache:
            s.cache[key]=s.node('ShaderNodeAttribute',attribute_type=kind,attribute_name=name,label=name)
        return V(s,s.cache[key].outputs[out])
    def prop(s,name):return s.attr(name,'OBJECT')
    def rgb(s,c):
        n=s.node('ShaderNodeRGB');n.outputs[0].default_value=lin(PAL.get(c,c));n.label=c
        return V(s,n.outputs[0])
    def mix(s,a,b,t,blend='MIX'):
        n=s.node('ShaderNodeMix',data_type='RGBA',blend_type=blend)
        s.put(n.inputs[0],t);s.put(n.inputs[6],a);s.put(n.inputs[7],b)
        return V(s,n.outputs[2])
    def ramp(s,x,stops):
        n=s.node('ShaderNodeValToRGB');e=n.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for el,(p,c) in zip(e,stops):el.position=p;el.color=lin(PAL.get(c,c))
        s.put(n.inputs[0],x);return V(s,n.outputs[0])
    def sock(s,node,out=0):return V(s,node.outputs[out])
    def time(s):
        """Scene time in seconds through a simple driver. No keyed time on any material."""
        if 'time' not in s.cache:
            n=s.node('ShaderNodeValue',label='Time (frame / 60)')
            d=n.outputs[0].driver_add('default_value').driver;d.expression='frame/60'
            s.cache['time']=n
        return V(s,s.cache['time'].outputs[0])

def layout(tree,dx=210,dy=190):
    """Place nodes in columns by distance from the output so a person can read the tree."""
    depth={}
    out=[n for n in tree.nodes if n.bl_idname in('ShaderNodeOutputMaterial','NodeGroupOutput')]
    todo=[(n,0) for n in out]
    src={}
    for l in tree.links:src.setdefault(l.to_node.name,[]).append(l.from_node)
    while todo:
        n,d=todo.pop()
        if depth.get(n.name,-1)>=d:continue
        depth[n.name]=d
        for f in src.get(n.name,[]):todo.append((f,d+1))
    cols={}
    for n in tree.nodes:
        d=depth.get(n.name,0);k=cols.setdefault(d,0)
        n.location=(-d*dx,-k*dy);cols[d]+=1
