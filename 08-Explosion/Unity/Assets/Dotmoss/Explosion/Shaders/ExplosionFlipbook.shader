// Explosion - fire, smoke and dust flipbooks rendered from the Blender scene.
// Straight-alpha atlas, frame blending (UV2 + AnimBlend streams), soft particles, tint, emission and density.
// Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
Shader "Dotmoss/Explosion/Flipbook"
{
    Properties
    {
        [NoScaleOffset] _MainTex ("Flipbook Atlas (RGBA)", 2D) = "white" {}
        [HDR] _Tint ("Tint", Color) = (1, 1, 1, 1)
        _Emission ("Emission", Range(0, 8)) = 1
        _Density ("Density (alpha)", Range(0, 2)) = 1
        _SoftFade ("Soft Particle Distance", Range(0.01, 3)) = 0.6
        [Toggle(EXPLOSION_SOFT)] _Soft ("Soft Particles", Float) = 1
        [Enum(UnityEngine.Rendering.BlendMode)] _SrcBlend ("Src Blend", Float) = 5
        [Enum(UnityEngine.Rendering.BlendMode)] _DstBlend ("Dst Blend", Float) = 10
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Flipbook"
            Tags { "LightMode" = "UniversalForward" }
            Blend [_SrcBlend] [_DstBlend]
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local EXPLOSION_SOFT
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "ExplosionCommon.hlsl"

            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial)
                half4 _Tint; half _Emission; half _Density; half _SoftFade;
            CBUFFER_END

            struct A { float4 pos : POSITION; half4 col : COLOR; float4 uv : TEXCOORD0; float blend : TEXCOORD1; };
            struct V { float4 pos : SV_POSITION; half4 col : COLOR; float4 uv : TEXCOORD0; float blend : TEXCOORD1; float4 sp : TEXCOORD2; };

            V vert(A i)
            {
                V o;
                o.pos = TransformObjectToHClip(i.pos.xyz);
                o.col = i.col; o.uv = i.uv; o.blend = i.blend;
                o.sp = ComputeScreenPos(o.pos);
                return o;
            }

            half4 frag(V i) : SV_Target
            {
                half4 a = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.xy);
                half4 b = SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv.zw);
                half4 c = lerp(a, b, saturate(i.blend));
                half alpha = saturate(c.a * i.col.a * _Density * _Tint.a) * ExpSoftFade(i.sp, _SoftFade);
                half3 rgb = c.rgb * i.col.rgb * _Tint.rgb * _Emission;
                return half4(rgb, alpha);
            }
            ENDHLSL
        }
    }
}
