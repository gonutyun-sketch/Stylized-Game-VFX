// Explosion - procedural additive particles: sparks with a hot head and a fading tail, round glints and
// the core flash. No texture. Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
Shader "Dotmoss/Explosion/Additive"
{
    Properties
    {
        [HDR] _Tint ("Tint", Color) = (1, 0.6, 0.2, 1)
        _Emission ("Emission", Range(0, 16)) = 3
        [Enum(Streak,0,Dot,1,Flash,2)] _Shape ("Shape", Float) = 0
        [Enum(U,0,V,1)] _TailAxis ("Streak Axis", Float) = 0
        _Tail ("Tail Fade", Range(0, 1)) = 0.75
        _SoftFade ("Soft Particle Distance", Range(0.01, 3)) = 0.4
        [Toggle(EXPLOSION_SOFT)] _Soft ("Soft Particles", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent+10" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Additive"
            Tags { "LightMode" = "UniversalForward" }
            Blend One One
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local EXPLOSION_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "ExplosionCommon.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _Tint; half _Emission; half _Shape; half _TailAxis; half _Tail; half _SoftFade;
            CBUFFER_END

            struct A { float4 pos : POSITION; half4 col : COLOR; float2 uv : TEXCOORD0; };
            struct V { float4 pos : SV_POSITION; half4 col : COLOR; float2 uv : TEXCOORD0; float4 sp : TEXCOORD1; };

            V vert(A i) { V o; o.pos = TransformObjectToHClip(i.pos.xyz); o.col = i.col; o.uv = i.uv; o.sp = ComputeScreenPos(o.pos); return o; }

            half4 frag(V i) : SV_Target
            {
                float2 uv = _TailAxis > 0.5 ? i.uv.yx : i.uv;
                float2 c = uv * 2.0 - 1.0;
                half m;
                if (_Shape < 0.5)
                {
                    // streak: thin across, hot at the head (u = 1), fading towards the tail (u = 0)
                    half across = saturate(1.0 - abs(c.y));
                    across = across * across * (3.0 - 2.0 * across);
                    half along = lerp(1.0, smoothstep(0.0, 1.0, uv.x), _Tail) * smoothstep(1.0, 0.86, uv.x);
                    m = across * across * along;
                }
                else if (_Shape < 1.5)
                {
                    half r = length(c);
                    m = saturate(1.0 - r); m = m * m * m;
                }
                else
                {
                    half r = length(c);
                    m = exp(-r * r * 5.0) + exp(-r * 9.0) * 0.6;
                    m *= saturate(1.0 - r);
                }
                half3 rgb = _Tint.rgb * i.col.rgb * (m * i.col.a * _Emission) * ExpSoftFade(i.sp, _SoftFade);
                return half4(rgb, 0);
            }
            ENDHLSL
        }
    }
}
