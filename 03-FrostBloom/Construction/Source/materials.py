"""Shared look development material. Linear RGB values throughout."""
import bpy
from pathlib import Path
from math import radians
P=Path(__file__).resolve().parents[1]
def rgb(v):
    return tuple(((int(v[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True
    m.node_tree.nodes.clear()
    return m
class Graph:
    def __init__(self,t):
        self.t=t
    def put(self,n,k,v):
        if isinstance(v,bpy.types.NodeSocket):self.t.links.new(v,n.inputs[k])
        else:n.inputs[k].default_value=v
    def node(self,typ,x,y,label='',args=None):
        n=self.t.nodes.new(typ if typ.startswith('Node') else 'ShaderNode'+typ)
        n.location=(x,y)
        if label: n.label=label; n.name=label
        for k,v in (args or {}).items(): self.put(n,k,v)
        return n
    def math(self,op,x,y,*args,clamp=False,label=''):
        n=self.node('Math',x,y,label)
        n.operation=op;n.use_clamp=clamp
        for i,v in enumerate(args):self.put(n,i,v)
        return n.outputs[0]
    def mix(self,x,y,f,a,b,label='',op='MIX'):
        n=self.node('MixRGB',x,y,label,{0:f,1:a,2:b});n.blend_type=op
        return n.outputs[0]
    def ramp(self,x,y,source,colors,label):
        n=self.node('ValToRGB',x,y,label,{0:source})
        n.color_ramp.interpolation='EASE'
        for i,(v,c) in enumerate(colors):
            el=n.color_ramp.elements[i] if i<2 else n.color_ramp.elements.new(v)
            el.position=v;el.color=rgb(c)
        return n.outputs[0]
def shader():
    m=newmat('FN   /   Boreal ice     •     glaze study');m.diffuse_color=rgb('689ecd')
    group=bpy.data.node_groups.new('FN    /    Mineral wash & hoarfrost','ShaderNodeTree')
    for name,typ in [('Tint','Color'),('Roughness','Float'),('Clear','Float'),('Ink','Float'),('Rime','Float')]:
        group.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocket'+typ)
    g=Graph(group); N=g.node; M=g.math
    tex=N('TexCoord',-1720,220)
    info=N('ObjectInfo',-1720,-199)
    shift=M('FRACT',-1315,-194,M('MULTIPLY',-1510,-194,info.outputs['Object Index'],.6180339),label='Pattern phase')
    add=N('CombineXYZ',-1120,-177,args={0:shift})
    mapping=N('VectorMath',-910,195,'Seam phase',{0:tex.outputs['UV'],1:add.outputs[0]})
    mapping.operation='ADD'
    image=bpy.data.images.load(str(P/'Textures'/'Boreal_Pigment.png'),check_existing=True)
    image.colorspace_settings.name='Non-Color';image.pack()
    tex=N('TexImage',-710,195,'Ink     •     fissures     •     rime',{0:mapping.outputs[0]})
    tex.image=image
    brush,crack,dust=N('SeparateXYZ',-395,195,'Pigment channels',{0:tex.outputs[0]}).outputs
    data=N('Attribute',-690,680,'Section data')
    data.attribute_name='Section'
    h,d,e=N('SeparateXYZ',-395,680,'Growth    /    density    /    ridge',{0:data.outputs[0]}).outputs
    density=M('MULTIPLY_ADD',-175,780,d,-.347,.137,label='Deep body')
    crest=M('MULTIPLY_ADD',-174,561,e,.168,0)
    top=M('MULTIPLY_ADD',35,565,h,.213,crest)
    accent=N('Attribute',-380,1090,'Facet accents')
    accent.attribute_name='Plane light'
    tone=M('MULTIPLY_ADD',-142,1050,accent.outputs['Factor'],.33,-.101)
    base=M('ADD',240,686,top,M('ADD',54,880,tone,density))
    col=M('MULTIPLY_ADD',437,650,brush,.689,base,clamp=True,label='Mineral sweep')
    tint=g.ramp(648,651,col,[(0,'0A1632'),( .235,'11284d'),(.403,'295d89'),(.513,'4593b7'),(.67,'8ed9e5'),(.796,'b3e5eb'),(1,'eafdff')],'Glacial values')
    rim=M('MULTIPLY_ADD',-154,-490,h,-3.3,.76,clamp=True,label='Frost line')
    edge=M('MULTIPLY_ADD',52,-490,e,.18,rim)
    scatter=M('ADD',245,-462,dust,edge)
    hoar=M('MULTIPLY_ADD',443,-451,scatter,3.1,-2.25,clamp=True,label='Crushed ice')
    white=M('MULTIPLY_ADD',668,-250,crack,.665,hoar,clamp=True,label='Fissures')
    value=g.mix(990,620,white,tint,rgb('e0f6f8'),'Rime over glaze')
    rough1=M('MULTIPLY_ADD',659,-523,dust,.105,.042)
    rough=M('MULTIPLY_ADD',987,-367,white,.34,rough1,label='Rough polish')
    clear=M('MULTIPLY_ADD',987,-60,white,-.61,.626,clamp=True,label='Optical opening')
    out=N('NodeGroupOutput',1310,365,args={0:value,1:rough,2:clear,3:crack,4:white})
    g=Graph(m.node_tree);N=g.node;M=g.math
    pat=N('Group',-858,341,'01   Mineral wash & hoarfrost');pat.node_tree=group;pat.width=244
    tint,r,c,cr,f=pat.outputs
    surf=N('BsdfPrincipled',-287,270,'02   Painted body',{'Base Color':tint,'Roughness':r,'IOR':1.31,
        'Coat Weight':.164,'Coat Roughness':.089,'Emission Color':tint,'Emission Strength':.146})
    glass=N('BsdfGlass',-279,585,'03   Refracting facet',{'Color':rgb('a1e6f7'),'Roughness':M('MULTIPLY',-573,645,r,.46),'IOR':1.31})
    mix=N('MixShader',80,444,'04   Glaze',{0:c,1:surf.outputs[0],2:glass.outputs[0]})
    out=N('OutputMaterial',328,444,args={0:mix.outputs[0]})
    return m
def ground():
    m=newmat('Studio   /   Graphite satin')
    g=Graph(m.node_tree);N=g.node
    uv=N('TexCoord',-1020,315)
    a=N('TexNoise',-764,301,'Slate',{0:uv.outputs['Object'],'Scale':1.9,'Detail':4.,'Roughness':.6})
    b=N('TexNoise',-765,-104,'Grain',{0:uv.outputs['Object'],'Scale':118.,'Detail':2.})
    bump=N('Bump',-241,-222,'Brushed satin',{'Height':b.outputs['Fac'],'Strength':.26,'Distance':.015})
    col=g.mix(-218,273,a.outputs[0],rgb('141721'),rgb('2b2b33'))
    surface=N('BsdfPrincipled',50,262,'Slate',{'Base Color':col,'Roughness':.37,'Metallic':.06,'Specular IOR Level':.145,'Normal':bump.outputs[0]})
    N('OutputMaterial',419,266,args={0:surface.outputs[0]})
    return m
def basic(name,col,power=1.0,flat=False):
    m=newmat(name);m.diffuse_color=rgb(col)
    g=Graph(m.node_tree)
    n=g.node('Emission',0,0,args={0:rgb(col),1:power}) if flat else g.node('BsdfPrincipled',0,0,args={'Base Color':rgb(col),'Roughness':.68,'Metallic':.1})
    g.node('OutputMaterial',340,0,args={0:n.outputs[0]})
    return m
