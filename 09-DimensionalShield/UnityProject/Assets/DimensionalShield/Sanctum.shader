Shader "Dotmoss/Tidal sanctuary" {
 Properties { _Grain("Weather",2D)="gray"{} }
 SubShader {
  Tags {"Queue"="Background"}
  Pass {
   Cull Off ZTest Always ZWrite Off
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 4.5
   #include "UnityCG.cginc"
   struct app {float4 v:POSITION;};
   struct pix {float4 v:SV_POSITION;float3 ray:TEXCOORD0;};
   pix vert(app i){pix o; o.v=UnityObjectToClipPos(i.v);o.ray=mul(unity_ObjectToWorld,i.v).xyz-_WorldSpaceCameraPos;return o;}
   float4 _DSResponse;
   float _DSProcess,_DSClock,_DSMirror,_DSFilm,_DSAssembly;
   sampler2D _Grain, _DSMosaic;
   float4x4 _DSMirrorProj;
   float2 N(float2 p){return tex2D(_Grain,p/256.).rg;}
   float strata(float2 q) {
     float f=0,weight=.57;
     [unroll]for(int i=0;i<5;i++){f+=weight*N(q).x; q=mul(float2x2(1.7,-1.18,1.18,1.7),q)+17;weight*=.48;}
     return f;
   }
   float sq(float a){return a*a;}
   float edge(float x,float w){return 1-smoothstep(w,w+max(fwidth(x),.0007),abs(x));}
   float glow(float x,float k){return exp2(-abs(x)*k);}
   float3 haze(float3 rd,float time)
   {
     float2 q=rd.xy/max(.15,rd.z);
     float2 drift=.19*float2(cos(time),sin(time));
     float f=strata(q*float2(3,6)+drift+3);
     float2 sky=q*float2(7,19)+f*1.37+drift;
     float cloud=strata(sky);
     float dusk=saturate(.43+q.y*.83+(cloud-.5)*.66);
     float3 dark=float3(.006,.009,.029);
     float3 col=lerp(float3(.15,.11,.245),dark,dusk);
     col+=float3(.023,.043,.108)*glow(q.y-.24,3)*(.53+f);
     float2 lunar=q-float2(-.156,.52);
     float distanceMoon=length(lunar);
     col+=float3(.32,.43,.85)*exp2(-9*distanceMoon)*smoothstep(.21,.8,cloud+f*.22);
     col+=float3(.26,.46,.86)*glow(q.y-.39-.091*sin(q.x*8),13)*sq(smoothstep(.52,.93,cloud));
     float stars=0;
     [unroll] for(int i=0;i<2;i++){
       float2 box=q*(99-47*i);
       float2 z=N(floor(box)+.5);
       stars+=step(.934,z.x)*glow(length(frac(box)-.2-.6*z.yx),21)*(.75+.25*sin(time*2+z.y*70));
     }
     col+=float3(.54,.65,1)*stars;
     float h=q.y+f*.17;
     [unroll] for(int j=0;j<3;j++){
       float x=q.x*(4+j*2)+11*j;
       float ridge=strata(float2(x,45+j*3))*.4+abs(q.x)*.22-j*.076;
       float d=h-ridge;
       col=lerp(float3(.009,.012,.043)+float3(.047,.062,.106)*saturate(1-j*.28+4*d),col,smoothstep(-.009,.001,d));
     }
     return col*float3(.47,.56,.63);
   }
   // Pointed arcades on four separate depth planes, with stepped ribs and recessed windows.
   float3 arcade(float3 sky,float3 pos,float z,float level,float light)
   {
     float2 p=pos.xy;
     float scale=lerp(.56,1.28,level);
     p/=scale;
     float pitch=4.28;
     float idx=floor((p.x+pitch*.5)/pitch);
     float x=abs(p.x-idx*pitch);
     float y=p.y;
     float height=4.38+.61*cos(idx*7+z);
     float arc=length(float2(x+.93,max(0,y-height)))-2.66;
     float top=height+2.98+.11*floor((.61+sin(x*6)*.55)+x*.72)+.09*floor(sin(x*43)*.84);
     float pillar=2.14-x;
     float ledge=.16*saturate(1-abs(y-height)*4)+.16*saturate(1-abs(y-.75)*2);
     float chip=(N(p*9).g-.5)*.024;
     float d=arc+ledge+chip;
     float finial=abs(pillar-.09)*8.+y-top-2.;
     float mask=smoothstep(-.018,.006,d)*max(1-step(top,y),1-step(.0,finial));
     float inner=glow(arc-.11,46)+.65*glow(arc-.19,51)+.35*glow(arc-.29,65);
     float ridge=glow(pillar-.228,51)+.64*glow(pillar-.072,100);
     float band=glow(abs(y-height)-.12,41)+glow(y-.91,31)+glow(y-1.04,18);
     float panel=step(.48,frac(pillar*14))*step(y,height);
     float tone=.22*panel+.58*ridge+inner+band+.24*N(p*float2(5,2)).r;
     float slit=glow(x-.69,94)*smoothstep(height+1.99,height+2.6,y);
     float bands=step(.81,frac(p.x*13))*glow(y-height-2.75,9);
     float crown=glow(pillar-.048,120)*step(top-.2,y)+glow(y-top+.32,39)*.42;
     float3 stone=float3(.004,.008,.021)+float3(.042,.056,.104)*(tone*.89+.27*bands)+float3(.33,.39,.82)*slit+float3(.054,.08,.16)*crown;
     stone+=float3(.017,.021,.039)*smoothstep(1.15,.0,x)*step(height,y);
     float3 blue=float3(.18,.35,.84);
     float rune=glow(abs(pillar-.092)+abs(frac(y*.63)-.5)*.17,87)*step(y,height);
     stone+=blue*(.38*glow(arc-.034,92)+.18*rune);
     float lamp=length(float2(pillar-.09,(y-1.48)*.64));
     stone+=float3(.88,.43,.2)*(.46*glow(lamp,8)+2*glow(lamp,66));
     stone+=light*blue*(.17*tone+.25)*glow(y-1.54,1.2);
     float fog=.35*(1-level)+.19*glow(y-.6,.58);
     stone=lerp(stone,float3(.102,.121,.22),fog);
     return lerp(sky,stone,mask);
   }
   float4 frag(pix i):SV_Target {
     float3 ro=_WorldSpaceCameraPos,rd=normalize(i.ray);
     float t=_DSClock*.78539816;
     if(_DSProcess>.5){
       float3 board=float3(.027,.033,.044)*(.94-.32*rd.y);
       if(rd.y<-.001){
          float2 cell=(ro-rd*(ro.y/rd.y)).xz;
          float2 dist=abs(frac(cell*4+.5)-.5)/max(fwidth(cell*4),.0001);
          float2 major=abs(frac(cell+.5)-.5)/max(fwidth(cell),.0001);
          float2 axis=abs(cell)/max(fwidth(cell),.0001);
          float weight=saturate(-rd.y*4);
          board+=weight*(.026*glow(min(dist.x,dist.y),1.8)+.066*glow(min(major.x,major.y),1.55));
          board+=weight*(float3(.028,.083,.068)*glow(axis.x,1.1)+float3(.13,.035,.024)*glow(axis.y,1.1));
       }
       return float4(board,1);
     }
     float3 c=haze(rd,t);
     float power=_DSResponse.z;
     if(rd.z>0){
       [unroll]for(int j=0;j<4;j++){
         float z=(j==0?21:j==1?11:j==2?5.4:1.95);
         float3 pos=ro+rd*((z-ro.z)/rd.z);
         pos.x+=j==0?1.28:j==1?-.57:j==2?.19:0;
         pos.y+=j==0?1.43:j==1?1.09:j==2?.54:0;
         c=arcade(c,pos,z,j/3.,power*.31);
       }
     }
     float2 q=rd.xy/max(.3,rd.z);
     float rays=pow(N(float2((q.x+q.y*.41)*24,2)).r,2);
     c+=float3(.023,.052,.11)*rays*glow(q.x+q.y*.41+.10,6)*glow(q.y-.24,1.3);
     c+=float3(.023,.022,.054)*glow(q.y+.021,6);
     float2 mixPlane=q+float2(.002*cos(t),.0018*sin(t));
     float2 flecks=N(floor(mixPlane*41)+.5);
     float particle=glow(length(frac(mixPlane*41)-flecks*.64-.18),14)*smoothstep(.85,.99,flecks.y);
     c+=particle*float3(.6,.67,1.44);
     c*=float3(.44,.54,.68);
     if(rd.y<-.0001 && _DSMirror<.5){
       float len=-ro.y/rd.y;
       float3 hit=ro+rd*len;
       float2 p=hit.xz;
       float2 drift=float2(sin(t),cos(t));
       float r=length(p);
       float a=atan2(p.y,p.x);
       float2 base=N(p*float2(8,18)+drift*.27)-.5;
       float2 rip=N(p*float2(27,92)+drift*.45+base*.72)-.5;
       float2 rip2=N(p*float2(112,198)+drift*.3)-.5;
       float2 gr=p*float2(1.19,1.62);
       gr.x+=.5*floor(gr.y);
       float2 gaps=abs(frac(gr)-.5);
       float crack=.5-max(gaps.x,gaps.y);
       float bevel=glow(crack-.018,87);
       float joints=smoothstep(.001,.016,crack);
       float v=N(floor(gr)+.5).r;
       float sheen=.43+.48*smoothstep(.13,.67,strata(p*3)+v*.2);
       float4 mirror=mul(_DSMirrorProj,float4(hit,1));
       float2 coord=mirror.xy/mirror.w*.5+.5;
       coord+=(base*.006+rip*.011+rip2*.007+float2(0,.006*(v-.5)))*min(1.,3/max(.02,len));
       float3 refl=tex2D(_DSMosaic,saturate(coord)).rgb;
       float3 rock=float3(.005,.009,.021)*(.7+base.x*.4+rip.y*.34+v*.5);
       rock+=float3(.012,.023,.052)*(bevel+.37*abs(rip2.x));
       float lit=exp2(-2*length(p-float2(_DSResponse.x*.66,_DSResponse.y*.51)));
       float3 falloff=float3(.13,.16,.67)*glow(r,1.94)*(.12+_DSAssembly*.58);
       falloff+=float3(.26,.25,.93)*lit*power;
       float band=glow(r-.88,160)*.56+glow(r-.921,182)*.34+glow(r-1.32,161)*.54;
       float marks=edge(frac(a*12.732395)-.5,.051)*step(.94,r)*step(r,1.008)*.42;
       float inlay=band+marks+.12*glow(r-1.29,53)+.065*glow(r-.83,48);
       float3 floor=rock+sheen*.51*refl;
       float contact=exp2(-4.9*length(p*float2(1.15,1.92)));
       floor*=1-.81*contact*_DSAssembly;
       floor+=falloff*(.13+sheen*.26+base.x*.13)*(1-.66*contact);
       floor+=float3(.098,.25,.68)*inlay*(.22+power*.77+.12*_DSAssembly);
       floor*=.39+.61*joints;
       floor+=bevel*.17*falloff;
       float fog=1-smoothstep(3.65,9.6,len);
       c=lerp(c,floor,fog);
     }
     if(_DSFilm<.5)c=sqrt(max(0,c));
     return float4(c,1);
   }
   ENDCG
  }
 }
}
