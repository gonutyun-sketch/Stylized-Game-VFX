"""Original masks for frost and brush strokes. Python, NumPy, Pillow and SciPy."""
import numpy as np, math, random
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt
from PIL import Image,ImageDraw
from pathlib import Path
rng=np.random.default_rng(24);r=random.Random(24);u=r.uniform
P=Path(__file__).resolve().parents[1]/'Textures'
N=1536
def noise(w,h):
    return np.array(Image.fromarray(rng.normal(size=(h,w)).astype('f')).resize((N,N),Image.Resampling.BICUBIC))
def write(name,arrays):
    Image.fromarray(np.uint8(np.stack(arrays,-1).clip(0,1)*255)).save(P/name)
y,x=np.indices((N,N),dtype='f');x-=N/2;y-=N/2
d=np.hypot(x,y)/N*2;ang=np.arctan2(y,x)
ink=Image.new('L',(N,N));line=ImageDraw.Draw(ink)
def branch(x,y,a,L,w,depth):
    count=8 if depth>=2 else 4
    for i in range(count):
        t=i/count;b=a+u(-.14,.14)
        X=x+L/count*math.cos(b);Y=y+L/count*math.sin(b)
        line.line((x,y,X,Y),fill=int(u(153,255)),width=max(1,int(w*(1-.78*t))))
        if depth:
            for s in [-1,1]:
                if r.random()<.76:
                    branch(X,Y,b+s*u(.78,1.18),L*u(.18,.52)*(1-.66*t),w*.48,depth-1)
        x,y=X,Y
for i in range(89):
    a=u(-math.pi,math.pi);length=u(53,231);dist=u(133,613)
    branch(N*.5+math.cos(a)*dist,N*.5+math.sin(a)*dist,a+u(-1.5,1.5),length,u(2.2,6.5),2 if i%3 else 3)
for i in range(13):
    a=2*math.pi*i/13+u(-.16,.16);d0=u(65,220)
    branch(N*.5+math.cos(a)*d0,N*.5+math.sin(a)*d0,a+u(-.34,.34),u(255,571),u(1.4,4.1),2)
for i in range(430):
    a=u(-math.pi,math.pi);dist=u(187,738)
    branch(N*.5+math.cos(a)*dist,N*.5+math.sin(a)*dist,a+u(-.91,.91),u(14,61),1.75,1)
fern=np.array(ink,dtype='f')/255
field=noise(9,9)*.43+noise(37,37)*.25+noise(110,110)*.16+noise(364,364)*.11+noise(930,930)*.08
lineart=fern*.69+gaussian_filter(fern,1.75)*.9+gaussian_filter(fern,8)*.84
# Broken directional facets surrounding the anchor points.
stripes=map_coordinates(noise(659,23),[d*960+field*22,(ang+math.pi)*(N-1)/6.284],order=1,mode='reflect')
grain=map_coordinates(noise(142,16),[d*1160+field*11,(ang+math.pi)*(N-1)/6.284],order=1,mode='reflect')
density=.93+.13*field+.11*stripes+.17*lineart
tone=.279+field*.116+grain*.056+stripes*.045+lineart*.46
roots=[(-1.52,-.63),(1.64,1.01),(-.66,1.98),(-2.74,1.47),(1.99,-1.33),(-1.5,-2.25),(3.05,.16),(-3.22,-.55),(.46,-3.57),(1.5,3.05),(-1.85,3.04),(2.9,-2.33),(-2.96,-2.62),(.42,3.65),(.15,.16)]
for a,b in roots:
    dist=np.hypot(x/N*11-a,y/N*11+b)
    m=np.exp(-dist*dist/.28)
    tone+=m*(.142+field*.088);density+=m*.31
edge=field*.14+.48+.16*grain+.11*stripes+lineart*.39
write('Dendrites.png',(tone,edge,density))
# Multiscale tapered dry-brush wash. U along flow, V across flow.
U=x/N+.5;V=y/N+.5
V=V+noise(13,11)*.027+noise(42,34)*.009+.047*np.sin(7*U)
dry=noise(8,115)*.19+noise(19,259)*.113+noise(28,42)*.086+noise(71,317)*.057
swell=(np.sin(U*np.pi).clip(0,1)**.66)
wisp=np.zeros_like(x)
for i in range(26):
    z=u(-.34,.34);v=.5+z+.088*np.sin(5*U+i*2)+u(-.27,.27)*(U-.5)
    w=u(.005,.06)
    wisp+=np.exp(-((V-v)/w)**2)*u(.14,.69)*np.exp(-((U-u(.2,.9))/.39)**2)
wisp=swell*(wisp*.74+.57+dry)*np.exp(-((V-.5)/.276)**2)
write('RimeWash.png',(wisp,(wisp-.4)*1.38+dry*.37,.74*swell*np.exp(-((V-.5)/.34)**2)*(1+dry*.62)))
