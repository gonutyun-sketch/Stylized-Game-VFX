#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
float4 _Clock, _Form, _Grade, _Fx, _Tint, _Spectrum[7];
float4x4 _Frame;
TEXTURE2D(_Ink); SAMPLER(sampler_Ink);
struct Input { float3 pos:POSITION; float2 uv:TEXCOORD0; };
struct V {float4 pos:SV_POSITION;float3 p:TEXCOORD0;float3 rgb:TEXCOORD1;};
V vert(Input v){ V o; o.pos=TransformObjectToHClip(v.pos);o.p=v.pos;o.rgb=0;return o;}
float bell(float d,float w){float a=d/w;return exp2(-1.443*a*a);}
float hash(float x){return frac(sin(x*17.183+1.57)*4813.58);}
float wind(float x){float i=floor(x),a=frac(x);return lerp(hash(i),hash(i+1),a*a*(3-2*a));}
float2 spin(float2 p,float a){float s,c;sincos(a,s,c);return float2(c*p.x-s*p.y,s*p.x+c*p.y);}
float2 shaft(float3 p){
    float3 eye=TransformWorldToObject(GetCameraPositionWS());
    float3 v=normalize(p-eye);
    float den=max(dot(v.xz,v.xz),.00001);
    float k=clamp(-dot(p.xz,v.xz)/den,0.,1.999/sqrt(den));
    float3 m=p+v*k;
    return float2(dot(m.xz,float2(v.z,-v.x))/sqrt(den)*5.5,m.y);
}
float3 hue(uint n){return _Spectrum[n%7u].rgb;}

