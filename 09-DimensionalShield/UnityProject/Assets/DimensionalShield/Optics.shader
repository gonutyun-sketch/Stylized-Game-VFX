Shader "Hidden/Dotmoss/Optics" {
 Properties {
   _MainTex("Source",2D)="black"{}
   _Glow1("Quarter",2D)="black"{}
   _Glow2("Eighth",2D)="black"{}
   _Glow3("Sixteenth",2D)="black"{}
   _Glow4("Wide",2D)="black"{}
 }
 SubShader{
  Cull Off ZWrite Off ZTest Always
  CGINCLUDE
  #include "UnityCG.cginc"
  sampler2D _MainTex, _Glow1, _Glow2, _Glow3, _Glow4;
  float4 _MainTex_TexelSize;
  float _Start;
  float4 low(v2f_img i):SV_Target{
    float2 d=_MainTex_TexelSize.xy, uv=i.uv;
    float3 c=0;
    [unroll] for(int a=-1;a<=1;a++)[unroll] for(int b=-1;b<=1;b++){
       float3 v=tex2D(_MainTex,uv+float2(a,b)*d*1.27).rgb;
       if(_Start>.5)v=max(v-.32,0)*.9;
       c+=min(v,6)*((a==0?2:1)*(b==0?2:1)/16.);
    }
    return float4(c,1);
  }
  float4 color(v2f_img i):SV_Target{
    float2 uv=i.uv;
    float3 c=tex2D(_MainTex,uv).rgb;
    float3 bloom=.165*tex2D(_Glow1,uv).rgb+.23*tex2D(_Glow2,uv).rgb+.29*tex2D(_Glow3,uv).rgb+.44*tex2D(_Glow4,uv).rgb;
    c+=bloom*.39;
    float2 centered=(uv-.5)*float2(1.42,1.75);
    c*=1.02-.48*saturate(dot(centered,centered));
    c=max(0,c-.005)*.84;
    float l=dot(c,float3(.2126,.7152,.0722));
    c=lerp(c,l.xxx,.018+.14*smoothstep(2.4,8.,l));
    c=saturate(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14));
    c=pow(c,.454545);
    float grain=frac(52.982*frac(dot(i.pos.xy,float2(.06711,.005837))));
    return float4(saturate(c+(grain-.5)/205.),1);
  }
  ENDCG
  Pass {
   CGPROGRAM
   #pragma vertex vert_img
   #pragma fragment low
   ENDCG
  }
  Pass {
   CGPROGRAM
   #pragma vertex vert_img
   #pragma fragment color
   ENDCG
  }
 }
}
