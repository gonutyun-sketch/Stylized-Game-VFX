"""Procedural meshes for Celestial Judgment. Broad planes, few pieces. Every vertex is computed here; no imported models.
Vertex attributes: edge 0 spine > 1 silhouette, along 0 root > 1 tip, draw = reveal order, tint = gold > sky.
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy,math
import numpy as np
from math import pi,sin,cos,tau

def curve(knots,t):
    """Catmull-Rom through (t,value) knots."""
    k=np.array(knots,float);t=np.asarray(t,float)
    x=k[:,0];y=k[:,1:]
    m=np.gradient(y,x,axis=0)
    i=np.clip(np.searchsorted(x,t,side='right')-1,0,len(x)-2)
    h=(x[i+1]-x[i]);u=((t-x[i])/h)[:,None];h=h[:,None]
    r=(2*u**3-3*u**2+1)*y[i]+(u**3-2*u**2+u)*h*m[i]+(3*u**2-2*u**3)*y[i+1]+(u**3-u**2)*h*m[i+1]
    return r[:,0] if r.shape[1]==1 else r

class Mesh:
    NAMES=('edge','along','draw','tint')
    def __init__(s):s.v=[];s.f=[];s.a=[]
    def add(s,co,edge=0.,along=0.,draw=0.,tint=0.):
        s.v.append(tuple(map(float,co)));s.a.append((edge,along,draw,tint));return len(s.v)-1
    def merge(s,o,fn=None):
        b=len(s.v);s.v+=[fn(v) for v in o.v] if fn else o.v;s.a+=o.a
        s.f+=[tuple(i+b for i in f) for f in o.f];return s
    def obj(s,name,coll=None,smooth=False,pivot=(0,0,0)):
        me=bpy.data.meshes.new(name)
        p=np.array(pivot,float)
        me.from_pydata([tuple(np.array(v)-p) for v in s.v],[],s.f);me.validate()
        arr=np.array(s.a,np.float32)
        for i,n in enumerate(s.NAMES):
            me.attributes.new(n,'FLOAT','POINT').data.foreach_set('value',arr[:,i].copy())
        uv=me.uv_layers.new(name='UVMap')
        idx=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',idx)
        uv.data.foreach_set('uv',arr[idx][:,:2].ravel())
        if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        me.update()
        o=bpy.data.objects.new(name,me);o.location=pivot
        (coll or bpy.context.scene.collection).objects.link(o);return o

def grid(M,A,sym=False,tint=0.,flip=False,e0=0.):
    """A[i][k] points -> quads. along=i, edge=k (or distance from the centre line when sym)."""
    A=np.asarray(A,float);n,m=A.shape[:2];id=[[0]*m for _ in range(n)]
    for i in range(n):
        for k in range(m):
            e=k/(m-1);e=abs(2*e-1) if sym else e0+(1-e0)*e
            id[i][k]=M.add(A[i,k],e,i/(n-1),i/(n-1),tint)
    for i in range(n-1):
        for k in range(m-1):
            q=(id[i][k],id[i][k+1],id[i+1][k+1],id[i+1][k]);M.f.append(q[::-1] if flip else q)
    return M
def mirror(m):
    q=Mesh().merge(m,lambda v:(-v[0],v[1],v[2]));q.f=[tuple(reversed(f)) for f in q.f];return q
def noise1(seed,n=7,fall=1.):
    """Smooth periodic noise over an angle."""
    r=np.random.default_rng(seed);k=np.arange(1,n+1);a=r.uniform(.6,1,n)/k**fall;p=r.uniform(0,tau,n)
    return lambda t:sum(a[i]*np.sin(np.asarray(t)*k[i]+p[i]) for i in range(n))/np.sqrt((a**2).sum()/2)/2.2

# ------------------------------------------------------------------ the sword
LEN=4.45;VOID=.50
def width(s):return curve([(0,.17),(.03,.27),(.075,.325),(.18,.275),(.40,.235),(.66,.205),(.84,.150),(.94,.075),(1.,.0)],np.atleast_1d(s))
def gap(s):return np.interp(s,[0,.05,.16,.36,VOID,1],[.060,.085,.080,.055,.0,.0])
def half_blade():
    """One of two crystal halves. The upper halves leave a long void where the core hangs; below it they close into a fuller."""
    M=Mesh();S=np.r_[np.linspace(0,.12,7),np.linspace(.17,.80,12),np.linspace(.84,1,8)];K=np.array([0,.10,.46,.80,1.]);Y=np.array([.42,1.,.86,.36,.0]);T=lambda s:.135*(1-s)**.5+.010
    for sg in(-1,1):
        A=[]
        for s in S:
            w,h=float(width(s)[0]),float(gap(s));z=-s*LEN;A.append([(h+(max(w,h+.002)-h)*k,sg*T(s)*y,z) for k,y in zip(K,Y)])
        grid(M,A,flip=sg>0)
    # inner wall of the void
    A=[[(float(gap(s)),y*T(s)*.42,-s*LEN) for y in(-1,1)] for s in S];n=len(M.v);grid(M,A);M.a[n:]=[(0.,a[1],a[2],0.) for a in M.a[n:]]
    return M
def core():
    M=Mesh();A=[];n=26
    for i in range(n):
        t=i/(n-1);r=.036*np.interp(t,[0,.06,.2,.55,1],[.15,.75,1,.62,.10]);z=.28-t*(LEN*.985+.28)
        A.append([(r*cos(tau*k/10),r*1.2*sin(tau*k/10),z) for k in range(11)])
    grid(M,A);M.a=[(0.,a[1],a[2],0.) for a in M.a];return M
def mantle(L=1.75,chord=.40,rise=1.02,depth=.34,y0=0.,tint=0.,drop=.10):
    """Guard: one scythe-like plane per side. Hard leading edge below, light thinning out above."""
    M=Mesh();A=[];n,m=34,9
    for i in range(n):
        t=i/(n-1);x=.13+L*(1.10*t-.10*t*t)-.10*t**3;zl=-.02-drop*np.sin(pi*min(1,t*1.5))*(1-t)+rise*t**2.35
        c=chord*(np.sin(pi*min(1.,.16+t*.84))**.85)*(1-.45*t)+.003;dz=rise*2.35*t**1.35;nx,nz=-dz,L;q=math.hypot(nx,nz);nx/=q;nz/=q
        A.append([(x+nx*v*c,y0+depth*t*t-.22*c*np.sin(pi*v)+.12*v*t,zl+nz*v*c) for v in np.linspace(0,1,m)])
    return grid(M,A,tint=tint)
def outer(s):
    """Half width of the great blade of light that encloses the crystal one."""
    return curve([(0,.26),(.05,.50),(.125,.80),(.20,.70),(.45,.545),(.72,.40),(.90,.20),(1.,.0)],np.atleast_1d(s))
def wing_plane():
    """Broad folded plane, one per side. It starts at the crystal edge and bows backward, so the pair has volume."""
    M=Mesh();A=[];S=np.r_[np.linspace(0,.22,12),np.linspace(.26,1,26)]
    for s in S:
        w0,w1=float(width(min(s*1.02,1))[0])*.96+.015,float(outer(s)[0])+.016;z0=-.10-s*LEN*1.045;A.append([(w0+(w1-w0)*v,.02+.30*(w1-w0)*v**1.6-.10*(w1-w0)*sin(pi*v),z0-.20*v*(1-s)*(s>.0)) for v in np.linspace(0,1,10)])
    return grid(M,A)
def grip():
    M=Mesh();A=[]
    for z,r in((.20,.030),(.27,.088),(.36,.062),(.62,.052),(.90,.058),(1.02,.074),(1.07,.030)):A.append([(r*cos(tau*(k+.5)/8),r*sin(tau*(k+.5)/8),z) for k in range(9)])
    grid(M,A);M.a=[(.35,a[1],a[2],0.) for a in M.a];return M
def shard(h=1.,w=.22,d=.13,seed=0,foot=.10):
    """Light crystal: a flattened, bevelled monolith with an off-centre summit. Same section as the blade."""
    r=np.random.default_rng(seed);M=Mesh();C=[(-1,0),(-.52,-1),(.30,-1),(1,-.10),(.48,1),(-.40,1)];tip=(r.uniform(-.35,.35)*w,r.uniform(-.2,.2)*d,h)
    sc=((0,r.uniform(.45,.6)),(foot+.18,1.),(r.uniform(.52,.64),r.uniform(.80,.95)),(r.uniform(.78,.86),r.uniform(.42,.58)));rows=[]
    lean=r.uniform(-.10,.10)
    for t,q in sc:rows.append([M.add((x*w*q*(1+r.uniform(-.07,.07))+lean*t,y*d*q,h*t),min(1,abs(x)),t,t) for x,y in C])
    for a,b in zip(rows,rows[1:]):
        for k in range(6):j=(k+1)%6;M.f.append((a[k],a[j],b[j],b[k]))
    t=M.add(tip,1,1,1)
    for k in range(6):M.f.append((rows[-1][k],rows[-1][(k+1)%6],t))
    M.f.append(tuple(reversed(rows[0])));return M
def shell():
    """Large quiet body of force around the blade."""
    M=Mesh();A=[];n=30
    for i in range(n):
        s=-.05+1.12*i/(n-1);q=min(max(s,0),1);w=float(width(q)[0])*1.10+.17*(1-q)**.5+.02;A.append([(w*cos(tau*k/24),(.16+w*.36)*sin(tau*k/24),-s*LEN) for k in range(25)])
    return grid(M,A)

# ------------------------------------------------------------------ sheets of light
def veil(path,wide,nu=72,nv=12,tint=0.):
    """path(t)->point, wide(t)->width vector. edge 0 is the bright hem, edge 1 the torn side."""
    M=Mesh();T=np.linspace(0,1,nu);A=[]
    for t in T:
        p,w=np.asarray(path(t),float),np.asarray(wide(t),float);A.append([p+w*(v-.5) for v in np.linspace(0,1,nv)])
    return grid(M,A,tint=tint)
def dome():
    """Pressure shell released at contact."""
    M=Mesh();A=[[(cos(tau*k/48)*cos(q),sin(tau*k/48)*cos(q),sin(q)) for k in range(49)] for q in np.linspace(0,pi/2-.02,14)];return grid(M,A)

# ------------------------------------------------------------------ ground and wave
def mosaic(n=26):
    """Ground inlay: a broken sun of narrow planes whose reach swells and fades around the circle."""
    M=Mesh();r=np.random.default_rng(6)
    for k in range(n):
        a=tau*k/n+.05;g=.5+.5*sin(3*a+.6);out=2.15+1.05*g+r.uniform(-.12,.12);cutr=1.20+.34*g
        for r0,r1,w,tn in((.46,cutr-.05,.078,0.),(cutr+.05,out,.150,1. if k%3==1 else 0.)):
            T=np.linspace(0,1,9);A=[]
            for t in T:
                rr=r0+(r1-r0)*t;p=(np.interp(t,[0,.30,1],[.35,1,0]) if r0>1 else np.interp(t,[0,1],[.45,1]))*w*(rr/1.6)**.5;A.append([(rr*cos(a)-v*p*sin(a),rr*sin(a)+v*p*cos(a),0) for v in(-1,-.5,0,.5,1)])
            b=len(M.v);grid(M,A,True);M.a[b:]=[(e,al,(r0+(r1-r0)*al)/3.3,tn) for e,al,_,_ in M.a[b:]]
    return M
def crown(seed=3,n=19,wide=1.,tall=1.):
    """Breaking crown: overlapping blades of light that rise together, then curl outward. Returns mesh and three shapes."""
    r=np.random.default_rng(seed);M=Mesh();shapes=[[],[],[]];nu,nv=20,9
    for k in range(n):
        row=k%2;a=tau*(k+r.uniform(-.38,.38))/n;h=(r.choice([.62,.85,1.15,1.5],p=[.3,.32,.24,.14]))*r.uniform(.88,1.12)*(1 if row else .78)*tall;w=wide*r.uniform(.40,.56)*(.75+h*.30);sw=r.uniform(.10,.34);rb=.93+.10*row
        for q,(up,curl) in enumerate(((1.,.10),(.80,1.),(.20,.62))):
            for i in range(nu):
                t=i/(nu-1);ph=curl*1.75*t**1.5;rad_=rb+h*(.16*t+.50*curl*t*t+.10*curl*sin(ph));z=h*up*(1.15*t-.55*curl*t**2.6);aa=a+sw*t**1.7*(.5+.5*curl)
                p=w*(1-t**1.7)**.9*(.72+.40*sin(pi*min(1,t*1.4)))+.002
                for v in np.linspace(-1,1,nv):
                    cup=.22*p*(v*v)*(1-curl*.6);shapes[q].append(((rad_-cup)*cos(aa+v*p/max(rad_,.4)),(rad_-cup)*sin(aa+v*p/max(rad_,.4)),max(0.,z)))
        b=len(M.v);grid(M,np.array(shapes[0][b:b+nu*nv]).reshape(nu,nv,3),True);M.a[b:]=[(e,al,al,k/n) for e,al,_,_ in M.a[b:]]
    return M,[np.array(x) for x in shapes]
def sliver():
    M=Mesh();i=[M.add(p,1,.5,.5) for p in((0,0,-.5),(.16,0,0),(0,.10,0),(-.16,0,0),(0,-.10,0),(0,0,.5))]
    for k in range(4):a,b=i[1+k],i[1+(k+1)%4];M.f+=[(i[0],b,a),(i[5],a,b)]
    return M
