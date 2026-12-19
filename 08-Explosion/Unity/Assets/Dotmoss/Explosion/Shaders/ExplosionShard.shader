// Explosion - energy fragments: unlit hot shards that cool along their life (vertex colour from the
// particle system) with a brighter rim. Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
Shader "Dotmoss/Explosion/Shard"
{
    Properties
    {
        [HDR] _Tint ("Tint", Color) = (1, 0.75, 0.35, 1)
        _Emission ("Emission", Range(0, 16)) = 3
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Name "Shard"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Tint; half _Emission;
            CBUFFER_END
            struct A { float4 pos : POSITION; float3 nrm : NORMAL; half4 col : COLOR; };
            struct V { float4 pos : SV_POSITION; half4 col : COLOR; float3 nW : TEXCOORD0; float3 vW : TEXCOORD1; };
            V vert(A i)
            {
                V o; float3 w = TransformObjectToWorld(i.pos.xyz);
                o.pos = TransformWorldToHClip(w); o.col = i.col;
                o.nW = TransformObjectToWorldNormal(i.nrm); o.vW = GetWorldSpaceViewDir(w);
                return o;
            }
            half4 frag(V i) : SV_Target
            {
                half rim = 1.0 - saturate(abs(dot(normalize(i.nW), normalize(i.vW))));
                half3 c = _Tint.rgb * i.col.rgb * _Emission * (0.6 + rim * 1.4);
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
}
