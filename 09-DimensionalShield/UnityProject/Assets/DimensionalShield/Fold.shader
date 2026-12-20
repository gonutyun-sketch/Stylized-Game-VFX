Shader "Dotmoss/Dimensional Shield"
{
 Properties {
  _Mode("Surface, plates or diadem",Float)=0
  _Grain("Nebula",2D)="gray"{}
  _Src("Source",Float)=1
  _Dst("Destination",Float)=0
  _Depth("Write depth",Float)=1
 }
 SubShader {
  Tags {"Queue"="Transparent" "RenderType"="Transparent" "DisableBatching"="True"}
  GrabPass { "_FoldCapture" }
  Pass {
   Cull Off ZWrite [_Depth] Blend [_Src] [_Dst]
   CGPROGRAM
   #pragma target 4.5
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   sampler2D _FoldCapture,_Grain;
   float _DSProcess,_Mode,_TimeDS,_Power,_Bend,_Fold,_Detail,_DSFilm;
   float4 _Cold,_Iris,_Hits[12];
   int _Count;
   static const float TAU=6.2831853;
   struct In {float4 pos:POSITION;float4 uv:TEXCOORD0;float4 pivot:TEXCOORD1;float3 bary:TEXCOORD2;};
   struct Out {
    float4 pos:SV_POSITION;float4 uv:TEXCOORD0;float4 pivot:TEXCOORD1;
    float3 p:TEXCOORD2;float3 local:TEXCOORD3;float4 grab:TEXCOORD4;float2 state:TEXCOORD5;float3 bary:TEXCOORD6;
   };
   float2 rot(float2 p,float a){float s,c;sincos(a,s,c);return float2(p.x*c-p.y*s,p.x*s+p.y*c);}
   float clockDS(){return _TimeDS*TAU/8;}
   float sq(float v){return v*v;}
   float lineDS(float x,float w){return 1-smoothstep(w,w+max(fwidth(x),.001),abs(x));}
   float glowDS(float x,float w){return exp2(-abs(x)*w);}
   float life(float f){return 1-smoothstep(14.,56.,f);}
   float2 tilt(float2 p,float pitch){return rot(p,pitch);}
   Out vert(In v)
   {
    Out o;
    float3 p=v.pos.xyz;
    float2 c=_Mode<.5?p.xy:v.pivot.xy;
    float id=v.pivot.z;
    float t=clockDS();
    float local=0,offset=0,spin=0;
    float2 breakDir=0;
    [loop] for(int i=0;i<_Count;i++)
    {
     float4 h=_Hits[i];
     float2 delta=p.xy-h.xy;
     float d=length(delta*float2(1,1.04));
     float age=max(h.z,0.);
     float power=h.w;
     float impact=power*exp2(-11*d*d-.20*age);
     offset+=impact*.136 + .026*power*sin(29*d-age*1.25)*exp2(-sq((d-.044*age)/.152)-age*.066);
     float2 radial=c-h.xy;
     float delayed=age-8*length(radial);
     float crack=power*exp2(-3.65*dot(radial,radial))*smoothstep(-2,4,delayed)*(1-smoothstep(7+id*7,34+8*id,delayed));
     local+=crack;
     spin+=crack*sin(id*73+1.3);
     breakDir+=crack*normalize(radial+.0001);
     offset+=max(0,power-.66)*.034*sin(1.24*age+length(p.xy)*5)*exp2(-.16*age);
    }
    float open=1-smoothstep(.04+id*.35, .80+id*.2,_Fold);
    float bring=1-smoothstep(.02,.86,_Fold);
    float3 q=p;
    if(_Mode>.5)
    {
     if(_Mode>1.5){
       float drift=.025*sin(t*2+id*27);
       q.xy+=c*drift;
       q.z+=.058*sin(t*2+id*37);
       q.xy=rot(q.xy,(id<.01?0:.012)*sin(t*2+id*6));
     }
     float3 rel=q-float3(c,-.33*(1-dot(c,c)));
     rel.xz=tilt(rel.xz,spin*.52+open*(id-.5)*3.2);
     rel.yz=tilt(rel.yz,-spin*.44+open*sin(id*33)*1.4);
     rel.xy=rot(rel.xy,open*(id-.5)*1.8+spin*.24);
     q=rel+float3(c,-.33*(1-dot(c,c)));
     q.xy+=breakDir*.092 + open*((.14+.35*id)*c+.27*float2(sin(41*id),cos(51*id)));
     q.xy=rot(q.xy,open*.48);
     q.z-=local*(.045+.206*id)+(.09+.38*id)*open*cos(id*35);
    }
    else q.xy*=1-.36*bring;
    q.z+=offset;
    q.x*=1.-.212*(1.-smoothstep(.44,.954,_Fold));
    q.y*=1.-.038*(1.-smoothstep(.44,.954,_Fold));
    q*=lerp(.17,1,smoothstep(.0,.46,_Fold));
    o.pos=UnityObjectToClipPos(float4(q,1));o.grab=ComputeGrabScreenPos(o.pos);
    o.bary=v.bary;o.uv=v.uv;o.pivot=v.pivot;o.p=p;o.local=q;
    o.state=float2(local,open);
    return o;
   }
   float2 grid(float2 p){return tex2D(_Grain,p*.00390625).rg;}
   float dust(float2 p)
   {
    float2 rand=grid(floor(p)+.5);
    return smoothstep(.91,.995,rand.x)*glowDS(length(frac(p)-(.15+.7*rand.yx)),26);
   }
   float ribbons(float2 p,float t)
   {
    float r=length(p);
    float2 u=rot(p,t+.96*sin(r*5.-t));
    float2 flow=grid(u*3.9+7);
    float a=grid(u*8+flow*2.5).r;
    float b=grid(u*14+flow*5.2+a*2).g;
    float c=grid(u*37+flow*13+b*2.4).r;
    float f=a*.6+b*.27+c*.13;
    return smoothstep(.36,.94,f)*.47+glowDS(f-.588,71)*.28+glowDS(f-.624,101)*.16;
   }
   float ink(float d,float w){return glowDS(d,1./w)+.19*glowDS(d,.17/w);}
   float engraving(float2 p,float t)
   {
    float a=atan2(p.y,p.x+.000001),r=length(p);
    float turn=a/TAU;
    float val=0;
    float arcs=step(.15,frac(turn*8+.14*sin(t)));
    val+=ink(r-.994,.0025)*1.5+ink(r-.975,.0016)*arcs;
    val+=ink(r-.918,.001)*step(.19,frac(turn*12-t/TAU));
    float tick=abs(frac(turn*144.-t/TAU*3)-.5);
    float major=step(.78,frac(turn*36.-t/TAU*.75));
    val+=lineDS(tick,.078)*step(.932,r)*step(r,.943+.017*major);
    float2 axis=abs(rot(p,.785398));
    val+=ink(axis.x+axis.y-.884,.0016)*.36;
    val+=ink(abs(p.x)+abs(p.y)-.868,.0012)*.36;
    float2 h=rot(p,t*.0);
    float lens=abs(h.x)*1.41+abs(h.y)*.76;
    float diag=abs(h.x)+abs(h.y);
    val+=ink(lens-.234,.0029)*1.85+ink(lens-.264,.001)*.94;
    val+=ink(diag-.387,.0012)*.69;
    val+=ink(r-.344,.0018)*arcs*.73;
    val+=ink(r-.327,.0014)*step(.66,frac(turn*20+t/TAU))*.82;
    val+=ink(r-.143,.0015)*.8;
    float rays=abs(frac(turn*32.-.5)-.5);
    val+=lineDS(rays,.053)*step(.348,r)*step(r,.362)*.66;
    float spoke=min(abs(p.x),abs(p.y));
    val+=ink(spoke,.0018)*.73*step(.27,r)*step(r,.82);
    val+=ink(spoke*2+abs(r-.771),.0018)*3;
    val+=ink(spoke*1.77+abs(r-.766)-.065,.002)*.9;
    val+=ink(spoke*1.99+abs(r-.766)-.038,.0015)*.98;
    val+=ink(abs(p.x)*1.8+abs(p.y)-.102,.004)*1.92;
    val+=glowDS(p.x,300)*glowDS(p.y,11)*1.6;
    val+=glowDS(p.y,480)*glowDS(p.x,16)*1.6;
    val+=ink(r-.035,.003)*3;
    return val;
   }
   float4 frag(Out i):SV_Target
   {
    float2 p=i.p.xy;
    float r=length(p);
    float t=clockDS();
    float id=i.pivot.z;
    float3 blue=_Cold.rgb,violet=_Iris.rgb;
    float3 pearl=float3(.57,.83,1.28);
    float3 V=normalize(ObjSpaceViewDir(float4(i.local,1)));
    float3 n=normalize(cross(ddy(i.local),ddx(i.local)));
    if(dot(V,n)<0)n=-n;
    float fr=pow(saturate(1-abs(dot(n,V))),2.4);
    float3 fabric=lerp(blue,violet,.49+.46*sin(4*p.y-3*p.x+t*2));
    float2 bend=0;
    float wave=0,charge=0,rift=0,flash=0,shadow=0,seal=0;
    [loop] for(int k=0;k<_Count;k++)
    {
     float4 h=_Hits[k];
     float2 v=p-h.xy;
     float d=length(float3(v,.33*(dot(p,p)-dot(h.xy,h.xy))))+.0001;
     float age=max(h.z,0.);
     float power=h.w;
     float strength=power*life(age);
     float width=.049*age + .04*sqrt(age);
     float cone=d-width;
     float ring=exp2(-sq(cone/(.014+.00045*age)));
     float side=glowDS(cone+.072,160);
     float pulse=exp2(-9*abs(d-width*.83));
     float fall=exp2(-.07*age);
     wave+=(ring*.48+side*.51+.66*glowDS(cone,219))*strength*(1-smoothstep(0.,36.,age));
     float now=age-d*11;
     float fit=1-smoothstep(11.,42.,now);
     float decay=smoothstep(-2,2,now)*fit;
     charge+=power*(pulse*.81+exp2(-3.3*d)*decay*.51);
     flash+=strength*exp2(-9.7*d-.205*age);
     float2 ray=normalize(v+.0001);
     bend+=ray*strength*(.14*exp2(-6*d)*sin(age*.54)*fall+.062*ring-.019*pulse);
     float angular=atan2(v.y,v.x+.00001)/TAU;
     float teeth=angular*(5+floor(power*3))+.22*h.x;
     float sector=floor(teeth+.5);
     float offset=.115*abs(frac(6.5*d+sector*.63)-.5)*2-.04+.17*abs(frac(d*2+sector*.71)-.5);
     float fork=abs(teeth-sector-offset-.63*(d-.17))*d;
     float arm=abs(teeth-sector-offset)*d;
     float ext=(.44+.47*power)*smoothstep(-1,8,age)*(1-smoothstep(16.,44.+h.w*4,age));
     float reach=saturate((ext*(.67+.33*sin(floor(angular*12)*42+3))-d)*20);
     float alive=strength*reach;
     rift+=alive*(ink(arm,.0025)*.79+ink(fork,.0017)*.36*smoothstep(.16,.18,d));
     shadow+=alive*(exp2(-arm*55)+exp2(-fork*72)*.3);
     seal+=strength*glowDS(d-ext,48)*smoothstep(15,22,age);
    }
    float split=saturate(i.state.x);
    if(_DSProcess>.5)
    {
       // The three basis weights are assigned to actual triangle corners.
       float3 pixelDist=i.bary/max(fwidth(i.bary),.00001);
       float wire=1.-smoothstep(.16,1.03,min(pixelDist.x,min(pixelDist.y,pixelDist.z)));
       float lit=saturate(dot(n,normalize(float3(-.35,.64,-.72))));
       float2 edges=min(i.uv.xy,1-i.uv.xy);
       float edge=min(edges.x,edges.y);
       float3 slate=float3(.12,.15,.19)*(.53+.96*lit+.094*id);
       float3 ink=float3(.007,.012,.023);
       float3 tech=lerp(slate,ink,wire*.81);
       if(_Mode<.5)tech=lerp(ink,float3(.063,.112,.174),wire*.7);
       else if(_Mode<1.5){
         tech+=float3(.25,.36,.46)*glowDS(edge,132);
         tech*=1.-.68*step(.5,i.uv.w);
         tech=lerp(tech,float3(.053,.075,.116),split*.71);
         tech+=float3(.05,.62,.96)*glowDS(edge,46)*(split+charge*.36);
       }
       else tech=lerp(.125*float3(.72,.87,1)*(lit+.48),float3(.68,.81,.96),wire);
       tech*=1.-.88*saturate(shadow);
       tech+=float3(.035,.87,1.18)*(wave*.96+.85*seal);
       tech+=float3(1.76,.39,.046)*(rift*1.55+.48*flash);
       return float4(tech,1);
    }
    float2 screen=i.grab.xy/i.grab.w;
    float2 plane=(n.xy+.13*p);
    float2 drift=.02*(grid(p*4+float2(sin(t),cos(t)))-.5);
    float2 distortion=(.083*plane+.061*p+.042*(id-.5)+bend+drift)*_Bend;
    #if UNITY_UV_STARTS_AT_TOP
      distortion.y=-distortion.y;
    #endif
    float2 uv=saturate(screen+distortion);
    float3 scene=tex2D(_FoldCapture,uv).rgb;
    if(_Detail>.5){
      scene.r=tex2D(_FoldCapture,saturate(uv+.044*distortion)).r;
      scene.b=tex2D(_FoldCapture,saturate(uv-.05*distortion)).b;
    }
    float2 q=p+.54*bend+plane*.052+drift;
    float nebula=ribbons(q,t);
    float sparks=dust((q+.03*V.xy)*46+.6*float2(cos(t),sin(t)));
    float2 q2=rot(q,-.19*sin(t))+.085*V.xy;
    float swirl=glowDS(length(q2*float2(1,1.32))-.55-.09*sin(atan2(q2.y,q2.x)*3+t),13);
    float3 well=(.024+.155*nebula+.055*swirl)*fabric*(.46+nebula*2.6);
    well+=pearl*(sparks*1.55+.019*smoothstep(.7,1.,nebula));
    well+=violet*glowDS(r-.83,10)*.1;
    float3 energy=(blue+.32*pearl)*wave*.72+(violet+pearl*.62)*rift;
    energy+=.61*seal*fabric+flash*(pearl+violet*.23)*.68;
    float3 col;
    float alpha=1;
    if(_Mode<.5){
      col=scene*.29+well*.46+violet*(.021+.049*charge);
      col+=_Power*(energy+engraving(p,t)*.33*fabric);
      col*=.38+.62*_Fold;
      col=lerp(scene,col,smoothstep(.06,.5,_Fold));
    }
    else if(_Mode<1.5){
      float2 trim=min(i.uv.xy,1.-i.uv.xy);
      float edge=min(trim.x,trim.y);
      float w=length(fwidth(i.uv.xy));
      float s=length(float3(i.p.xy-i.pivot.xy,0));
      float rail=exp2(-edge*105)+.42*lineDS(edge-.055,.0015)*step(.68,id);
      float mask=pow(.5+.5*cos(5.3*i.uv.y+2.5*i.uv.x+id*21),5);
      float cut=step(.5,i.uv.w);
      float balance=lerp(.36,.76,id);
      col=scene*(.46+.27*id)+well*(.48+.6*id)+float3(.004,.005,.011);
      col+=fabric*(.049*mask+.018*id+.19*fr);
      float3 reflected=reflect(-V,n);
      col+=pearl*pow(saturate(dot(reflected,normalize(float3(-.74,.61,-.65)))),18)*.34;
      col*=1-.96*saturate(shadow);
      col*=1-.57*split;
      float etch=step(.65,id)*step(.82,i.uv.y)*lineDS(frac(20*i.uv.x+.5)-.5,.028);
      col+=fabric*etch*.089;

      col*=1-.34*glowDS(edge,33);
      float crack=saturate(.18+split+charge);
      float energyEdge=(.085+.16*id+1.08*charge+.61*split)*rail+.066*charge*glowDS(edge,20);
      float net=engraving(p,t)*(1.+.56*glowDS(r,4));
      float3 trace=lerp(fabric,pearl,.18+.19*crack);
      if(cut>.5){
         col=.029*blue+well*.15+fabric*(.088+.45*split)*sq(1-i.uv.y);
         energyEdge=(1.-smoothstep(0,.24,i.uv.y))*(.31+charge*1.5);
         net*=.16;
      }
      col+=_Power*(energy+trace*(energyEdge+net*(.58+.23*charge))+blue*seal*.7);
      col+=_Power*pearl*1.7*exp2(-31*r);
      col+=_Power*trace*i.state.y*.31*rail;
    }
    else {
      float3 gem=lerp(blue,violet,id);
      float edge=min(i.uv.x,min(i.uv.y,1.-i.uv.x-i.uv.y));
      float rim=glowDS(i.uv.y,24)+.21*glowDS(edge,40);
      float glint=pow(saturate(dot(n,normalize(float3(-.59,.65,-.55)))),8);
      col=scene*.13+.024*gem+(.035+.43*glint)*lerp(gem,pearl,.38);
      col+=_Power*((.23+.45*charge+.41*split+.45*glint)*rim*(gem+pearl*.35)+.55*energy);
    }
    col*=smoothstep(0,.18,_Fold);
    #ifdef UNITY_COLORSPACE_GAMMA
      if(_DSFilm<.5)col=sqrt(max(0,col));
    #endif
    return float4(col,alpha);
   }
   ENDCG
  }
 }
}
