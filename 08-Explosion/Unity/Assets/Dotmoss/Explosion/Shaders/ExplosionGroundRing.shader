// Explosion - glowing ground shockwave: thin broken arcs on an annulus mesh (u = angle, v = across).
// _Progress 0..1 widens the gaps and fades the ring. Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
Shader "Dotmoss/Explosion/Ground Ring"
{
    Properties
    {
        [HDR] _Tint ("Tint", Color) = (1, 0.55, 0.18, 1)
        _Emission ("Emission", Range(0, 16)) = 2.5
        _Progress ("Progress", Range(0, 1)) = 0
        _Segments ("Arc Count", Range(1, 30)) = 9
        _Seed ("Seed", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Ring"
            Tags { "LightMode" = "UniversalForward" }
            Blend One One
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "ExplosionCommon.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Tint; half _Emission; half _Progress; half _Segments; float _Seed;
            CBUFFER_END
            struct A { float4 pos : POSITION; float2 uv : TEXCOORD0; half4 col : COLOR; };
            struct V { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; half4 col : COLOR; };
            V vert(A i) { V o; o.pos = TransformObjectToHClip(i.pos.xyz); o.uv = i.uv; o.col = i.col; return o; }
            half4 frag(V i) : SV_Target
            {
                float across = i.uv.y * 2.0 - 1.0;            // -1 inner edge .. +1 leading edge
                half lead = smoothstep(-1.0, 0.55, across) * (1.0 - smoothstep(0.62, 1.0, across));
                float brk = ExpFbm(float2(i.uv.x * _Segments, _Seed + _Progress * 2.0));
                half ends = smoothstep(0.38 + _Progress * 0.2, 0.52 + _Progress * 0.2, brk);
                half env = smoothstep(0.0, 0.04, _Progress) * (1.0 - smoothstep(0.2, 1.0, _Progress));
                half m = lead * ends * env * i.col.a;
                return half4(_Tint.rgb * i.col.rgb * m * _Emission, 0);
            }
            ENDHLSL
        }
    }
}
