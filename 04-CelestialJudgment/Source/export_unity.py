"""Export the effect for a real-time engine: reduced meshes, 60 Hz tracks and URP shaders translated from the node trees.
blender -b --factory-startup -P export_unity.py -- <outdir>
Nothing is rendered or baked to video. SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy,sys,json,math
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import energy as E3,forms as F,rigs as R
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve();(OUT/'Shaders').mkdir(parents=True,exist_ok=True)

# ---- game budget: same functions, fewer samples
def fewer(mod,name,**k):
    f=getattr(mod,name);setattr(mod,name,lambda *a,**q:f(*a,**{**q,**k}))
fewer(E3,'disc',n=160,m=24);fewer(E3,'curtain',n=112,m=14);fewer(E3,'tube',n=44,m=34);fewer(E3,'hemisphere',n=72,m=20);fewer(E3,'comet',n=40,m=34);fewer(E3,'bow',n=40,m=14)
import build as B
s=B.build()

SHADER={'CJ2 Blade Body':'Blade Body','CJ2 Core':'Blade Core','CJ2 Crystal':'Crystal','CJ2 Divine Blade':'Divine Blade','CJ2 Grip':'Grip','CJ2 Light Plane':'Light Plane','CJ2 Mantle':'Guard','CJ2 Mote':'Mote',
 'CJ5 Afterimage':'Afterimage','CJ5 Air Ring':'Air Ring','CJ5 Blast Wall':'Blast Wall','CJ5 Bow Shock':'Bow Shock','CJ5 Current':'Current','CJ5 Descent Wake':'Descent Wake','CJ5 Ground Script':'Divine Script','CJ5 Ground Wave':'Ground Wave',
 'CJ5 Light Splinter':'Light Splinter','CJ5 Light Splinter Airborne':'Light Splinter Airborne','CJ5 Pillar':'Pillar','CJ5 Pressure Shell':'Pressure Shell','CJ5 Ray Fins':'Ray Fins'}
SOLID={'Divine Blade':-100,'Blade Core':-99,'Crystal':-98,'Grip':-97,'Guard':-96,'Light Plane':-95}     # these also write depth
DEFORM={'Ground Wave':'WAVE','Air Ring':'WAVE','Pressure Shell':'SWELL','Current':'VEIL','Light Splinter Airborne':'PARTICLE','Mote':'PARTICLE'}
MODS={'WAVE':('Radius','Width','Height','Seed','Breakup'),'SWELL':('Amount','Seed'),'VEIL':('Head','Tail','Ripple','Seed'),'PARTICLE':()}
short=lambda n:SHADER.get(n.split('.0')[0])

# ------------------------------------------------------------------ node tree > HLSL
class Translate:
    def __init__(s,m):s.t=m.node_tree;s.L=[];s.memo={};s.props=set();s.src={(l.to_node.name,l.to_socket.identifier):l.from_socket for l in s.t.links};s.k=0
    def num(s,v):return repr(round(float(v),6))
    def let(s,ty,ex):s.k+=1;n=f'n{s.k}';s.L.append(f'    {"float3" if ty=="v" else "float"} {n} = {ex};');return ty,n
    def inp(s,node,sock,want):
        f=s.src.get((node.name,sock.identifier))
        if f:ty,x=s.out(f)
        else:
            d=sock.default_value
            if hasattr(d,'__len__'):ty,x='v','float3('+', '.join(s.num(c) for c in list(d)[:3])+')'
            else:ty,x='f',s.num(d)
        if ty==want:return x
        return f'({x}).xxx' if want=='v' else f'dot({x}, float3(0.333333, 0.333333, 0.333333))'
    def out(s,so):
        key=(so.node.name,so.identifier)
        if key not in s.memo:s.memo[key]=s.node(so.node,so)
        return s.memo[key]
    def node(s,n,so):
        k=n.bl_idname;f=lambda i:s.inp(n,n.inputs[i],'f');v=lambda i:s.inp(n,n.inputs[i],'v')
        if k=='ShaderNodeMath':
            o=n.operation;a=f(0)
            if o in('SINE','COSINE','ABSOLUTE','EXPONENT','FRACT'):x=f"{dict(SINE='sin',COSINE='cos',ABSOLUTE='abs',EXPONENT='exp',FRACT='frac')[o]}({a})"
            else:
                b=f(1);x={'ADD':f'{a} + {b}','SUBTRACT':f'{a} - ({b})','MULTIPLY':f'({a}) * ({b})','DIVIDE':f'CJDiv({a}, {b})','POWER':f'pow(max({a}, 0.0), {b})','MAXIMUM':f'max({a}, {b})','MINIMUM':f'min({a}, {b})','GREATER_THAN':f'step({b}, {a})','LESS_THAN':f'step({a}, {b})','ARCTAN2':f'atan2({a}, {b})'}[o]
            return s.let('f',f'saturate({x})' if n.use_clamp else x)
        if k=='ShaderNodeMapRange':return s.let('f',f'CJStepAA({f(1)}, {f(2)}, {f(0)})')
        if k=='ShaderNodeCombineXYZ':return s.let('v',f'float3({f(0)}, {f(1)}, {f(2)})')
        if k=='ShaderNodeSeparateXYZ':return 'f',f"({v(0)}).{'xyz'[list(n.outputs).index(so)]}"
        if k=='ShaderNodeVectorMath':
            o=n.operation;a=v(0)
            if o=='LENGTH':return s.let('f',f'length({a})')
            if o=='DOT_PRODUCT':return s.let('f',f'dot({a}, {v(1)})')
            if o=='SCALE':return s.let('v',f"({a}) * ({s.inp(n,n.inputs['Scale'],'f')})")
            return s.let('v',{'ADD':f'{a} + {v(1)}','SUBTRACT':f'{a} - {v(1)}','REFLECT':f'reflect({a}, normalize({v(1)}))'}[o])
        if k=='ShaderNodeTexNoise':
            q=lambda x:s.inp(n,n.inputs[x],'f');d=n.inputs['Detail'].default_value;w=n.inputs['Distortion'].default_value;p=f"({s.inp(n,n.inputs['Vector'],'v')}) * ({q('Scale')})"
            if w:p=f'CJWarp({p}, {s.num(w)})'
            return s.let('f',f"CJFbm({p}, {int(d)+1}, {s.num(d-int(d))}, {q('Roughness')})")
        if k=='ShaderNodeAttribute':
            a=n.attribute_name
            if n.attribute_type=='OBJECT':s.props.add(a);return 'f',f'_P_{a}'
            if n.attribute_type=='INSTANCER':return 'f',{'f_life':'i.inst.x','f_seed':'i.inst.y','f_tint':'i.inst.z'}[a]
            return 'f',{'edge':'i.a.x','along':'i.a.y','draw':'i.a.z','tint':'i.a.w','lift':'i.ex.x','win':'i.ex.x'}[a]
        if k=='ShaderNodeRGB':return 'v','float3('+', '.join(s.num(c) for c in list(n.outputs[0].default_value)[:3])+')'
        if k=='ShaderNodeValue':return 'f','_CJTime'
        if k=='ShaderNodeMix':return s.let('v',f'lerp({v(6)}, {v(7)}, saturate({f(0)}))')
        if k=='ShaderNodeValToRGB':
            e=[(x.position,list(x.color)[:3]) for x in n.color_ramp.elements];x=f(0);c=lambda q:'float3('+', '.join(s.num(y) for y in q)+')';z=c(e[0][1])
            for (p0,_),(p1,c1) in zip(e,e[1:]):z=f'lerp({z}, {c(c1)}, saturate(({x} - {s.num(p0)}) * {s.num(1/(p1-p0))}))'
            return s.let('v',z)
        if k=='ShaderNodeNewGeometry':return 'v',{'Position':'i.W','Normal':'i.N','Incoming':'i.I'}[so.name]
        if k=='ShaderNodeTexCoord':return 'v','i.P'
        if k=='ShaderNodeVectorTransform':return s.let('v',('CJToCamera' if n.convert_to=='CAMERA' else 'CJToObject')+f'({v(0)})')
        raise ValueError(k)
    def closure(s,so):
        """returns (rgb, transmittance)"""
        n=so.node;k=n.bl_idname;c=lambda i:s.closure(s.src[(n.name,n.inputs[i].identifier)])
        if k=='ShaderNodeEmission':return s.let('v',f"({s.inp(n,n.inputs[0],'v')}) * ({s.inp(n,n.inputs[1],'f')})")[1],'0.0'
        if k=='ShaderNodeBsdfTransparent':return 'float3(0, 0, 0)',f"({s.inp(n,n.inputs[0],'v')}).x"
        if k=='ShaderNodeBsdfAnisotropic':return 'float3(0, 0, 0)','0.0'       # mirror lobe: needs scene reflections, left out on purpose
        if k=='ShaderNodeAddShader':a,b=c(0),c(1);return f'({a[0]} + {b[0]})',f'({a[1]} + {b[1]})'
        if k=='ShaderNodeMixShader':f=s.let('f',f"saturate({s.inp(n,n.inputs[0],'f')})")[1];a,b=c(1),c(2);return f'lerp({a[0]}, {b[0]}, {f})',f'lerp({a[1]}, {b[1]}, {f})'
        raise ValueError(k)
    def run(s):
        o=next(n for n in s.t.nodes if n.bl_idname=='ShaderNodeOutputMaterial');rgb,t=s.closure(s.src[(o.name,o.inputs[0].identifier)]);return '\n'.join(s.L)+f'\n    rgb = {rgb};\n    alpha = saturate(1.0 - ({t}));'

TEMPLATE='''// Translated from the Blender node tree "{src}" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/{name}"
{{
    Properties
    {{
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {{}}
{decl}
        [HideInInspector] _CJTime ("Time", Float) = 0
        [HideInInspector] _CJLook ("Look", Vector) = (1, 0, 0, 0)
        [HideInInspector] _CJWarm ("Warm", Color) = (1, 1, 1, 1)
        [HideInInspector] _CJCool ("Cool", Color) = (1, 1, 1, 1)
    }}
    HLSLINCLUDE
    #pragma target 3.5
    #pragma multi_compile _ CJ_LOW CJ_MEDIUM
    #pragma multi_compile_instancing
{defs}
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    CBUFFER_START(UnityPerMaterial)
        float4x4 _CJWorldToEffect;
        float4x4 _CJEffectToWorld;
        float4 _CJLook, _CJWarm, _CJCool;
        float _CJTime;
{cb}
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {{
{body}
    }}
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {{
        Tags {{ "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent{queue}" "RenderType" = "Transparent" "IgnoreProjector" = "True" }}
        Pass
        {{
            Name "Light"
            Tags {{ "LightMode" = "UniversalForward" }}
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull {cull}
            HLSLPROGRAM
            #pragma vertex CJVert
            #pragma fragment CJFrag
            ENDHLSL
        }}
{depth}    }}
}}
'''
DEPTH='''        Pass
        {
            Name "Body"
            Tags { "LightMode" = "SRPDefaultUnlit" }
            ColorMask 0
            ZWrite On
            Cull %s
            HLSLPROGRAM
            #pragma vertex CJVert
            #pragma fragment CJBody
            ENDHLSL
        }
'''
shprops={}
for m in list(bpy.data.materials):
    n=SHADER.get(m.name)
    if not n:continue
    T=Translate(m);body=T.run();d=DEFORM.get(n);P=[f'_P_{p}' for p in sorted(T.props)]+[f'_M_{x}' for x in (MODS[d] if d else ())];shprops[n]=P;q=SOLID.get(n,10 if 'Splinter' in n or n=='Mote' else 0);cull='Back' if m.use_backface_culling or n=='Divine Blade' else 'Off'
    (OUT/'Shaders'/f'CJ {n}.shader').write_text(TEMPLATE.format(src=m.name,name=n,decl='\n'.join(f'        [HideInInspector] {p} ("{p[3:]}", Float) = 0' for p in P),cb='\n'.join(f'        float {p};' for p in P),defs=f'    #define CJ_{d}' if d else '',body=body,queue=f'{q:+d}' if q else '',cull=cull,depth=DEPTH%cull if n in SOLID else ''),encoding='utf8',newline='\n')
print('SHADERS',len(shprops))

# ------------------------------------------------------------------ meshes
blob=bytearray();meshes=[];seen={}
def put(a):
    a=np.ascontiguousarray(a);o=len(blob);blob.extend(a.tobytes());return o
def swap(a):return np.asarray(a,np.float32)[...,[0,2,1]]        # Blender Z up, right handed > Unity Y up, left handed
def add_mesh(name,v,n,a,idx,extra=None,pad=(0,0,0)):
    v,n,a=swap(v),swap(n),np.asarray(a,np.float32);idx=np.asarray(idx,np.int32);key=hash((v.round(5).tobytes(),idx.tobytes(),a.round(5).tobytes(),b'' if extra is None else extra.tobytes()))
    if key in seen:return seen[key]
    e=dict(name=name,verts=len(v),indices=len(idx),v=put(v),n=put(n),a=put(a),i=put(idx),extra=-1,sets=0,pad=list(pad))
    if extra is not None:e['extra']=put(np.asarray(extra,np.float32));e['sets']=extra.shape[0]
    meshes.append(e);seen[key]=len(meshes)-1;return len(meshes)-1
def read(me):
    """Split vertices only where the normal really breaks."""
    nv=len(me.vertices);V=np.empty(nv*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3);A=np.zeros((nv,4),np.float32)
    for i,k in enumerate(F.Mesh.NAMES):
        q=np.empty(nv,np.float32);me.attributes[k].data.foreach_get('value',q);A[:,i]=q
    me.calc_loop_triangles();N=np.empty(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',N);N=N.reshape(-1,3);li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li);tri=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('loops',tri)
    if len(me.polygons) and me.polygons[0].use_smooth:      # closed sheets repeat a column: share the normal across that seam
        S={}
        for l,vi in enumerate(li):S.setdefault(tuple(V[vi].round(4)),[]).append(l)
        for g in S.values():
            if len(g)>4:q=N[g].sum(0);k=np.linalg.norm(q);N[g]=q/k if k>1e-6 else N[g]
    M={};R_=[];ix=[]
    for l in tri:
        k=(li[l],*N[l].round(3))
        if k not in M:M[k]=len(R_);R_.append(l)
        ix.append(M[k])
    R_=np.array(R_);return V[li[R_]],N[R_],A[li[R_]],np.array(ix)
def body_low(me):
    """Airborne splinters keep every second ring."""
    v,a=[],[]
    for q in me.vertices:v.append(tuple(q.co))
    for q in range(len(v)):a.append([me.attributes[k].data[q].value for k in F.Mesh.NAMES])
    if len(v)%105:return None
    M=F.Mesh();v=np.array(v)
    for leaf in range(len(v)//105):
        b=len(M.v);F.grid(M,v[leaf*105:(leaf+1)*105].reshape(15,7,3)[::2],flip=True);M.a[b:]=[tuple(a[leaf*105+r*7+c]) for r in range(0,15,2) for c in range(7)]
    o=M.obj('low',None,True);return o.data
objs=[];lib={c.name:sorted(c.objects,key=lambda o:o.name) for c in bpy.data.collections if c.name in('Crystal bodies','Mote bodies')}
low={k:[read(body_low(o.data) or o.data) for o in v] for k,v in lib.items()}
def particles(o):
    me=o.data;n=len(me.vertices);g=lambda k:np.array([list(x.vector) if hasattr(x,'vector') else x.value for x in me.attributes[k].data],np.float32);pos=np.array([v.co for v in me.vertices],np.float32);bodies=low['Mote bodies' if 'Mote' in o.name or 'Spark' in o.name else 'Crystal bodies']
    D=np.concatenate([np.c_[pos,g('delay')],np.c_[g('vel'),g('drag')],np.c_[g('lift'),g('life'),g('size'),g('long')],np.c_[g('axis'),g('turn')],np.c_[g('spin'),g('swirl'),g('seed'),g('ptint')]],1).reshape(n,5,4);body=g('body').astype(int);order=np.argsort(-g('size'));V_,N_,A_,I_,X=[],[],[],[],[];c=0
    for p in order:                                         # largest first, so a quality level can draw only the head of the list
        v,nn,a,ix=bodies[body[p]%len(bodies)];V_.append(v);N_.append(nn);A_.append(a);I_.append(ix+c);X.append(np.repeat(D[p][:,None],len(v),1));c+=len(v)
    return add_mesh(o.name,np.concatenate(V_),np.concatenate(N_),np.concatenate(A_),np.concatenate(I_),np.concatenate(X,1),(40,40,40)),('Mote' if bodies is low['Mote bodies'] else 'Light Splinter Airborne')
for li_,c in enumerate(B.LAYERS):
    for o in bpy.data.collections[c].objects:
        e=dict(name=o.name,parent=o.parent.name if o.parent else '',layer=li_,mesh=-1,shader='',light=False,ob=o,mods=[])
        if o.type=='MESH':
            if o.name=='Atmosphere':e['shader']='Core Volume';e['props']=['_P_radius','_P_column','_P_front','_P_height']
            else:
                md=next((m for m in o.modifiers if m.type=='NODES'),None)
                if not len(o.data.polygons):e['mesh'],e['shader']=particles(o)
                else:
                    e['shader']=short(o.data.materials[0].name);k=DEFORM.get(e['shader']);e['mesh']=add_mesh(o.data.name,*read(o.data),pad=dict(WAVE=(16,3,16),SWELL=(.2,.2,.2),VEIL=(1.5,1.5,1.5)).get(k,(0,0,0)))
                    if md and k:e['mods']=[('_M_'+x,md,next(i.identifier for i in md.node_group.interface.items_tree if i.name==x and i.in_out=='INPUT')) for x in MODS[k]]
                e['props']=[p for p in shprops[e['shader']] if p.startswith('_P_')]
        elif o.type=='LIGHT':e['light']=True;e['props']=[]
        else:e['props']=[]
        objs.append(e)
print('MESHES',len(meshes),'verts',sum(m['verts'] for m in meshes),'tris drawn',sum(meshes[e['mesh']]['indices']//3 for e in objs if e['mesh']>=0))

# ------------------------------------------------------------------ tracks
FR=360;data={e['name']:[] for e in objs};cam=[];dim=[];last={}
fl=bpy.data.objects['Ground'];fp=('front','energy','dim');floor=[]
for f in range(FR):
    s.frame_set(f)
    for e in objs:
        o=e['ob'];l,q,k=o.matrix_basis.decompose();q=np.array([-q.x,-q.z,-q.y,q.w])
        if e['name'] in last and np.dot(last[e['name']],q)<0:q=-q
        last[e['name']]=q;row=[l.x,l.z,l.y,*q,k.x,k.z,k.y,0. if o.hide_render else 1.]
        row+=[float(o.get(p[3:],0.)) for p in e['props']]+[float(getattr(md.properties.inputs,i).value) for _,md,i in e['mods']]
        if e['light']:row+=[o.data.energy]
        data[e['name']].append(row)
    floor.append([float(fl.get(p,0.)) for p in fp])
    C=[]
    for n in('Camera','Game_Camera'):m=bpy.data.objects[n].matrix_world;p=m.translation;fw=m.to_3x3()@__import__('mathutils').Vector((0,0,-1));up=m.to_3x3()@__import__('mathutils').Vector((0,1,0));C+=[p.x,p.z,p.y,fw.x,fw.z,fw.y,up.x,up.z,up.y]
    cam.append(C)
tracks=bytearray();head=[]
def channel(a):
    a=np.asarray(a,np.float32)
    if np.ptp(a)<1e-5:o=len(tracks)//4;tracks.extend(a[:1].tobytes());return [o,1]
    o=len(tracks)//4;tracks.extend(a.tobytes());return [o,len(a)]
BASE=['px','py','pz','qx','qy','qz','qw','sx','sy','sz','on']
for e in objs:
    A=np.array(data[e['name']]);names=BASE+e['props']+[m[0] for m in e['mods']]+(['energy'] if e['light'] else []);h=dict(name=e['name'],parent=e['parent'],layer=e['layer'],mesh=e['mesh'],shader=e['shader'],light=e['light'],channels=[dict(name=n,offset=c[0],count=c[1]) for n,c in ((n,channel(A[:,i])) for i,n in enumerate(names))])
    if e['light']:h['color']=list(e['ob'].data.color)
    head.append(h)
fa=np.array(floor);ca=np.array(cam)
json.dump(dict(frames=FR,rate=60,hit=B.HIT,fall=B.FALL,layers=list(B.LAYERS),meshes=meshes,objects=head,floor=[dict(name=n,offset=c[0],count=c[1]) for n,c in ((p,channel(fa[:,i])) for i,p in enumerate(fp))],camera=[dict(name=str(i),offset=c[0],count=c[1]) for i,c in enumerate(channel(ca[:,i]) for i in range(ca.shape[1]))]),open(OUT/'effect.json','w'),indent=0)
(OUT/'meshes.bytes').write_bytes(blob);(OUT/'tracks.bytes').write_bytes(tracks);print('EXPORTED meshes',round(len(blob)/1e6,2),'MB tracks',round(len(tracks)/1e6,2),'MB objects',len(head))
