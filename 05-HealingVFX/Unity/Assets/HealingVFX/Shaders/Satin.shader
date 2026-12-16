Shader "Dotmoss/HealingVFX/Gallery"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct Input { float3 p : POSITION; float3 n : NORMAL; };
            struct Pixel { float4 pos : SV_POSITION; float3 world : TEXCOORD0; float3 n : TEXCOORD1; };
            Pixel vert(Input i)
            {
                Pixel o;
                o.world = TransformObjectToWorld(i.p);
                o.n = TransformObjectToWorldNormal(i.n);
                o.pos = TransformWorldToHClip(o.world);
                return o;
            }
            half4 frag(Pixel i) : SV_Target
            {
                float3 n = SafeNormalize(i.n);
                float3 v = GetWorldSpaceNormalizeViewDir(i.world);
                float3 l = normalize(float3(-.7,.85,-.55));
                float g = .078+.21*saturate(dot(l,n))+.22*pow(saturate(dot(n,normalize(v+l))),30)
                        +.29*pow(1.-saturate(dot(n,v)),3);
                return half4(g,g*1.02,g*1.07,1);
            }
            ENDHLSL
        }
    }
}
