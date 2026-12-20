Shader "Dotmoss/Ink in flight" {
 SubShader {
  Tags{"Queue"="Transparent+20" "DisableBatching"="True"}
  Pass{
   ZWrite Off Cull Off Blend One One
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   float4 _Cold,_Iris;float _Power,_DSProcess;
   struct app {float4 p:POSITION;float4 data:TEXCOORD0;};
   struct pix {float4 p:SV_POSITION;float4 data:TEXCOORD0;};
   pix vert(app i){pix o;o.p=UnityObjectToClipPos(i.p);o.data=i.data;return o;}
   float4 frag(pix i):SV_Target {
    float r=length(i.data.xy);
    float a=saturate(1-r);
    float3 tint=lerp(_Cold.rgb,_Iris.rgb,i.data.w);
    tint+=float3(.57,.12,.013)*pow(i.data.w,5);
    float3 col=tint*(pow(a,2.7)+.073*a)+float3(.93,.95,1)*pow(a,9)*1.52;
    if(_DSProcess>.5)col=float3(.46,.66,.96)*pow(a,3.6);
    return float4(col*i.data.z*_Power,0);
   }
   ENDCG
  }
 }
}
