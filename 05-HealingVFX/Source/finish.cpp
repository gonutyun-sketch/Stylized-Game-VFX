// Fixed orthographic camera. Cycles background + 2x supersampled mesh pass.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cmath>
#include <algorithm>
#include <string>
#include <fstream>
using namespace std;
struct V{
 float x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float b)const{return {x*b,y*b,z*b};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V unit()const{return *this*(1/sqrtf(dot(*this)+1.e-14f));}
};
struct Vertex{V p,n;};
struct Point{V p;float energy,radius;};
constexpr int W=540,H=960,N=W*H;
constexpr float S=.32556815446f,C=.9455185756f,K=960/3.52f;
const V eye={0,-C,S};
using Arr=vector<float>;
struct Hit{float depth=-100;V n;int id=-1;float fade=1;};
using Map=vector<Hit>;
inline float sq(float a){return a*a;}
inline float sat(float a){return min(1.f,max(0.f,a));}
inline float lobe(float x){return 1.f/sq(1+sq(x));}
V project(V p,int ss){return {ss*(W*.5f+p.x*K)-.5f,ss*(H*.5f-K*((p.z-.993f)*C+p.y*S))-.5f,p.dot(eye)};}
V unproj(float x,float y,float depth){
 float h=(480-y)/K+.993f*C;
 return {(x-270)/K,h*S-depth*C,h*C+depth*S};
}
void draw(Map& buf,int ss,int id,Vertex a,Vertex b,Vertex c,bool mirror,float fade){
 if(mirror){a.p.z*=-1;b.p.z*=-1;c.p.z*=-1;}
 auto p=project(a.p,ss),q=project(b.p,ss),r=project(c.p,ss);
 auto u=q-p,v=r-p;
 float det=u.x*v.y-v.x*u.y;
 if(fabs(det)<.00001f)return;
 int x0=max(0,int(ceilf(min({p.x,q.x,r.x})))),x1=min(ss*W-1,int(floorf(max({p.x,q.x,r.x}))));
 int y0=max(0,int(ceilf(min({p.y,q.y,r.y})))),y1=min(ss*H-1,int(floorf(max({p.y,q.y,r.y}))));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
  float i=((x-p.x)*v.y-(y-p.y)*v.x)/det,j=((y-p.y)*u.x-(x-p.x)*u.y)/det;
  if(i<-.00001f||j<-.00001f||i+j>1.00001f)continue;
  float d=p.z+i*u.z+j*v.z;
  auto &h=buf[y*ss*W+x];
  if(h.depth<d)h={d,(a.n*(1-i-j)+b.n*i+c.n*j).unit(),id,fade};
 }
}
template<class T>void rd(FILE* f,T& a){if(fread(&a,sizeof(T),1,f)!=1)abort();}
void readmesh(string file,Map& z,int ss,Map* m,vector<Point>&lights){
 FILE*f=fopen(file.c_str(),"rb");if(!f){perror(file.c_str());exit(2);}
 int id;
 while(fread(&id,4,1,f)){
  if(id==-1){Point p;rd(f,p);if(p.energy>.0001)lights.push_back(p);continue;}
  int nv,nt;rd(f,nv);rd(f,nt);float fade;rd(f,fade);
  vector<Vertex> v(nv);
  if(fread(v.data(),sizeof(Vertex),nv,f)!=nv)abort();
  for(int i=0;i<nt;i++){
   int t[3];rd(f,t);
   draw(z,ss,id,v[t[0]],v[t[1]],v[t[2]],false,fade);
   if(m)draw(*m,1,id,v[t[0]],v[t[1]],v[t[2]],true,fade);
  }
 }
 fclose(f);
}
void blur(Arr &a,int r){
 Arr b(N);
 for(int j=0;j<3;j++){
  for(int y=0;y<H;y++){
   float t=0;int k=y*W;
   for(int x=-r;x<W;x++){
    if(x+r<W)t+=a[k+x+r];
    if(x>r)t-=a[k+x-r-1];
    if(x>=0)b[k+x]=t/(2*r+1);
   }
  }
  for(int x=0;x<W;x++){
   float t=0;
   for(int y=-r;y<H;y++){
    if(y+r<H)t+=b[(y+r)*W+x];
    if(y>r)t-=b[(y-r-1)*W+x];
    if(y>=0)a[y*W+x]=t/(2*r+1);
   }
  }
 }
}
const V emerald={.022f,1.f,.391f},mint={.52f,1,.72f};
V surface(Hit h,V p,int f,float &alpha){
 float a=fabsf(h.n.dot(eye));
 V r=h.n*(2*h.n.dot(eye))-eye;
 float rail=lobe((r.x+.51f)*8)*sat(r.z+.6f)+lobe((r.z-.75f)*12)*.6f+lobe((r.x-.87f)*15);
 float line=lobe((a-.22f)*11);
 float flow=.5f+.5f*sinf(10*p.z-7*p.x+5*p.y-.109f*f);
 float shine=rail*(.53f+.65f*flow);
 alpha=.92f;
 switch(h.id){
 case 1:return V{.001f,.19f,.075f}+emerald*(.36f*a*a+.29f*flow)+mint*(1.26f*line+.86f*shine+.12f*sq(sq(a))+.85f*lobe((p.z-.47f*p.x+.004f*f-floorf(p.z-.47f*p.x+.004f*f)-.56f)*24));
 case 2:alpha=.62f;return V{.002f,.18f,.067f}+emerald*(.32f*flow+.12f*a)+mint*(.36f*shine+.31f*line);
 case 3:return emerald*(.48f+.35f*flow)+mint*(.68f*line+.77f*shine+2.5f*sq(sq(sq(sq(a)))));
 case 4:alpha=.48f+.27f*(1-a);return V{.001f,.225f,.098f}+emerald*(.52f*flow+.13f*a)+mint*(.32f*line+.58f*shine);
 case 5:alpha=.94f;return mint*(1.83f+.64f*flow);
 case 6:return emerald*1.32f+mint*(.73f+1.8f*sq(a));
 case 7:return V{3.4f,5,4.1f};
 default:alpha=.55f;return emerald*(1.55f+.4f*flow);
 }
}
vector<V> plate(N);
Map body(4*N);
float curve(float a){return a<.72f?a:.72f+.28f*(1-expf(-3.57143f*(a-.72f)));}
float smooth(float t){t=sat(t);return t*t*(3-2*t);}
bool atlas=false;
void frame(int i,int f,int ss){
 string name=to_string(i)+"_"+to_string(f);
 Map z(ss*ss*N),m(N);vector<Point> lights;
 readmesh(name+".bin",z,ss,&m,lights);
 Arr reflection(N),hot(N),shine(N);
 vector<V> pic(N);
 for(int k=0;k<N;k++)if(m[k].id>0)reflection[k]=m[k].fade*(m[k].id==5?1.45f:1);
 auto soft=reflection;blur(reflection,6);blur(soft,21);
 for(int k=0;k<N;k++){
  int x=k%W,y=k/W;
  float h=(479.5f-y)/K+.993f*C;
  float floorDepth=-h*C/S;
  Hit b=body[(y*2)*W*2+x*2];
  bool floor=b.id<0;
  V n=floor?V{0,0,1}:b.n;
  V p=unproj(x+.5f,y+.5f,floor?floorDepth:b.depth);
  V v=atlas?V{}:plate[k];float add=0,spec=0;
  if(!atlas&&(!floor||y>401)){
   V r=n*(2*n.dot(eye))-eye;
   for(auto l:lights){
    V d=l.p-p;
    float d2=d.dot(d);
    if(d2>5)continue;
    float a=1/sqrtf(d2+.00001f);
    float intensity=l.energy/(d2+sq(l.radius)+.018f)*sat((5-d2)*.5f);
    float nd=sat((n.dot(d)*a+.12f)/1.12f);
    float rough=1.0f/(.025f+sq(l.radius)*a*a*.43f);
    float gloss=1.f/sq(1+rough*max(0.f,1-r.dot(d)*a));
    add+=intensity*nd;
    spec+=intensity*gloss*nd;
   }
   if(floor){
    float glow=.019f*reflection[k]+.047f*soft[k];
    add=add*.0017f+glow;
    spec*=.0015f;
   }else{
    float rim=sq(1-sat(n.dot(eye)));
    add=add*(.004f+.005f*v.y+.007f*rim);
    spec*=.019f;
    // A Fresnel veil stays on the actual surface while a soft restoration wave travels up.
    float time=smooth((f-30)/43.f)*smooth((187-f)/50.f);
    float pulse=expf(-sq((f-131)/17.f));
    float center=-.32f+(f-30)*.0203f;
    float height=p.z+.044f*sinf(9*p.x+3*p.z-.071f*f)+.033f*sinf(8*p.y+5*p.x-.093f*f);
    float roll=expf(-sq((height-center)/.30f));
    float edge=powf(1-sat(n.dot(eye)),2.08f);
    float veil=(.043f+edge*.89f+(.119f+edge*.23f)*roll)*time*(.81f+.19f*pulse);
    v=v*(1-.31f*time)+V{.008f,1,.32f}*veil;
    add*=.74f;
    spec+=time*edge*edge*(.22f+.20f*roll);
    shine[k]+=veil*.82f;
   }
   v=v+emerald*add+mint*spec;
   shine[k]+=(add+spec)*.39f;
  }
  V col={};
  for(int yy=0;yy<ss;yy++)for(int xx=0;xx<ss;xx++){
   auto hit=z[(y*ss+yy)*W*ss+x*ss+xx];
   auto a=body[(y*2+yy)*W*2+x*2+xx];
   if(hit.id>0&&(atlas||hit.depth>(a.id>=0?a.depth:floorDepth))){
    float mix;
    V e=surface(hit,unproj(x+.5f,y+.5f,hit.depth),f,mix);mix*=hit.fade;
    col=col+v*(1-mix)+e*mix;
    hot[k]+=e.y*mix/(ss*ss);
   }else col=col+v;
  }
  pic[k]=col*(1.f/(ss*ss));
 }
 auto mid=hot;auto wide=hot;
 blur(hot,3);blur(mid,13);blur(wide,39);blur(shine,12);
 vector<unsigned char>rgb(N*3);
 for(int k=0;k<N;k++){
  float bloom=.21f*hot[k]+.36f*mid[k]+.52f*wide[k]+.24f*shine[k];
  V col=pic[k]+emerald*bloom;
  float a=curve(col.x),b=curve(col.y),c=curve(col.z);
  rgb[k*3]=lroundf(sqrtf(sat(a))*255);
  rgb[k*3+1]=lroundf(sqrtf(sat(b))*255);
  rgb[k*3+2]=lroundf(sqrtf(sat(c))*255);
 }
 ofstream out((atlas?"fx_":"")+name+".rgb",ios::binary);
 out.write((char*)rgb.data(),rgb.size());
}
int main(int argc,char**argv){
 atlas=getenv("FX_ONLY")!=nullptr;
 vector<Point> l;readmesh("0_1.bin",body,2,nullptr,l);
 FILE*f=fopen("plate.rgb","rb");
 for(auto &x:plate){
  unsigned char b[3];rd(f,b);
  x={sq(b[0]/255.f),sq(b[1]/255.f),sq(b[2]/255.f)};
  for(float*p:{&x.x,&x.y,&x.z})if(*p>.72f)*p=.72f-.28f*logf(max(.00001f,(1-*p)/.28f));
 }
 fclose(f);
 vector<pair<int,int>> frames;
 for(int j=2;j<argc;j++)for(int i=1;i<=4;i++)frames.emplace_back(i,atoi(argv[j]));
 #pragma omp parallel for schedule(dynamic)
 for(int j=0;j<(int)frames.size();j++)frame(frames[j].first,frames[j].second,atoi(argv[1]));
}
