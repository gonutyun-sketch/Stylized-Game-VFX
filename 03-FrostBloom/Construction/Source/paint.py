"""Generate an original 3-channel material mask. Run with desktop Python."""
from pathlib import Path
import random, math
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,map_coordinates

N=2048
rng=random.Random(381)
U=rng.uniform
R=np.random.default_rng(716)
def field(w,h):
    v=R.normal(size=(h,w)).astype('f')
    return np.array(Image.fromarray(v).resize((N,N),Image.Resampling.BICUBIC))
def brush(d,x,y,length,width,slant,bend,color,dry=False):
    # Cut bristle ends and a broken edge on the leading side of a curved stroke
    spine=[]
    for i in range(19):
        t=i/18
        r=(0.14+math.sin(math.pi*t)**0.72)*(1.35-.74*t)*width
        spine.append((x+slant*t+bend*t*(1-t)*4,y-length*t,r))
    pts=[(xx-r*U(.8,1.04),yy+U(-.7,.7)*min(10,width/4)) for xx,yy,r in spine]
    pts+=[(xx+r*U(.76,1.1),yy+U(-.7,.7)*min(8,width/5)) for xx,yy,r in reversed(spine)]
    d.polygon(pts,fill=int(color))
    if dry:
        for _ in range(8):
            k=U(-1.28,1.28)
            d.line([(xx+r*k,yy+U(-2,2)) for xx,yy,r in spine[rng.randint(0,6):rng.randint(10,19)]],
                   fill=min(255,int(color*U(.91,1.23))),width=rng.randint(1,4))
def wash():
    img=Image.new('L',(N,N),110)
    d=ImageDraw.Draw(img)
    for count,minL,maxL,w1,w2 in [(230,270,1100,32,170),(450,140,650,11,70),(800,60,410,3,21)]:
        for i in range(count):
            x=U(-100,N+100); y=U(0,N+maxL*.75); l=U(minL,maxL)
            sl=l*(.21*math.sin(x/160+y/370)+U(-.22,.22))
            tone=U(35,233)
            brush(d,x,y,l,U(w1,w2),sl,U(-1,1)*l*.058,tone,True)
        if w2==170: body=np.array(img).astype('f')
        if w2==70: mid=np.array(img).astype('f')
    return body*.46+mid*.32+np.array(img)*.22
def veins(d,x,y,heading,span,weight,depth):
    for i in range(rng.randint(4,8)):
        t=heading+U(-.58,.58)
        l=span*U(.06,.28)
        x2=x+math.cos(t)*l; y2=y+math.sin(t)*l
        k=max(.4,weight*U(.65,1.5))
        d.polygon([(x,y),(x2,y2),(x+math.sin(t)*k,y-math.cos(t)*k)],fill=int(U(110,250)))
        if depth>0 and rng.random()<.32:
            veins(d,x2,y2,heading+rng.choice([-1,1])*U(.55,1.4),span*.36,weight*.52,depth-1)
        x,y=x2,y2
        weight*=.89
def rifts():
    img=Image.new('L',(N,N))
    d=ImageDraw.Draw(img)
    for _ in range(15):
        x,y=U(0,N),U(0,N)
        veins(d,x,y,U(-2.8,2.8),U(180,525),U(2,6),2)
    for _ in range(66):
        x,y=U(0,N),U(0,N)
        for i in range(rng.randint(6,33)):
            r=min(7,.55+rng.expovariate(.88)); yy=y+rng.gauss(0,55); xx=x+rng.gauss(0,20)+.23*(yy-y)
            d.ellipse((xx-r,yy-1.3*r,xx+r,yy+1.3*r),fill=int(U(65,218)))
            if r>2: d.ellipse((xx-r*.6,yy-r,xx+r*.5,yy+.75*r),fill=43)
    return np.array(img).astype('f')
def main():
    y,x=np.indices((N,N),dtype='f')
    domain=[y+21*field(13,17)+5*field(61,65)+1.4*field(350,310),
            x+14*field(16,12)+3*field(93,63)+.87*field(532,416)]
    def warp(v): return map_coordinates(v,domain,order=1,mode='reflect')
    color=warp(wash())+field(7,7)*17+field(22,12)*7+field(220,70)*3
    ice=rifts()
    ice=(.92*ice+.4*gaussian_filter(ice,3.2))*.82
    dry=warp(field(20,14)*36+field(64,32)*25+field(228,122)*15)+field(650,522)*14+R.normal(0,8,(N,N))
    flake=Image.new('L',(N,N))
    d=ImageDraw.Draw(flake)
    for i in range(290):
        x0=U(0,N);y0=U(0,N); l=U(16,280)
        brush(d,x0,y0,l,U(1,10),l*U(-.42,.42),l*U(-.13,.13),U(55,204),True)
    dry+=94+warp(np.array(flake).astype('f'))*.74
    # Periodic border at the longitudinal UV seam.
    pixels=np.stack((color,ice,dry),axis=-1)
    k=84
    v=np.linspace(0,1,k)[None,:,None]
    w=pixels[:,:k]*v+pixels[:,-k:]*(1-v)
    pixels=np.concatenate((w[:,k//2:],pixels[:,k:-k],w[:,:k//2]),axis=1)
    out=Path(__file__).resolve().parents[1]/'Textures'/'Boreal_Pigment.png'
    out.parent.mkdir(exist_ok=True)
    Image.fromarray(np.clip(pixels,0,255).astype('uint8')).save(out)
    print(out)
if __name__=='__main__': main()
