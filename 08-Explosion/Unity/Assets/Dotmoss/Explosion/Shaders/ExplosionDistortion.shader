// Explosion - screen-space refraction. Samples the URP opaque texture with an offset, so only the
// background bends; flames and smoke render later and stay sharp. Modes: Shockwave dome (band at the
// silhouette, pushed away from the blast centre), Ground ripple (annulus mesh: u = angle, v = across) and
// Heat haze (billboards with a scrolling distortion normal map). A small per-channel offset gives a faint
// prismatic edge. Requires "Opaque Texture" on the URP asset. Copyright (C) 2026 Dotmoss.
// Explosion Asset License v1.0.
Shader "Dotmoss/Explosion/Distortion"
{
    Properties
    {
        [Enum(Shockwave,0,GroundRipple,1,Heat,2)] _Mode ("Mode", Float) = 0
        [NoScaleOffset][Normal] _DistortTex ("Distortion Normal Map", 2D) = "bump" {}
        _Strength ("Strength (fraction of screen height)", Range(0, 0.1)) = 0.02
        _Width ("Band Width", Range(0.02, 1)) = 0.25
        _NoiseAmount ("Edge Noise", Range(0, 2)) = 1
        _NoiseScale ("Noise Scale", Range(0.1, 8)) = 2
        _Fade ("Fade", Range(0, 1)) = 1
        _Chroma ("Prism Split", Range(0, 0.2)) = 0.09
        _Seed ("Seed", Float) = 0
    }
    SubShader
    {
        // before the other transparents, so the flames drawn afterwards are never bent or covered
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-100" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Distortion"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            #include "ExplosionCommon.hlsl"

            TEXTURE2D(_DistortTex); SAMPLER(sampler_DistortTex);
            CBUFFER_START(UnityPerMaterial)
                half _Mode; half _Strength; half _Width; half _NoiseAmount; half _NoiseScale; half _Fade; half _Chroma; float _Seed;
            CBUFFER_END

            struct A { float4 pos : POSITION; float3 nrm : NORMAL; half4 col : COLOR; float2 uv : TEXCOORD0; };
            struct V
            {
                float4 pos : SV_POSITION; half4 col : COLOR; float2 uv : TEXCOORD0; float4 sp : TEXCOORD1;
                float3 nV : TEXCOORD2; float4 cp : TEXCOORD3; float3 oP : TEXCOORD4;
            };

            V vert(A i)
            {
                V o;
                o.pos = TransformObjectToHClip(i.pos.xyz);
                o.sp = ComputeScreenPos(o.pos);
                o.cp = ComputeScreenPos(TransformObjectToHClip(float3(0, 0, 0)));
                o.nV = TransformWorldToViewDir(TransformObjectToWorldNormal(i.nrm));
                o.col = i.col; o.uv = i.uv; o.oP = i.pos.xyz;
                return o;
            }

            half3 SampleSplit(float2 uv, float2 off)
            {
                half r = SampleSceneColor(uv + off).r;
                half g = SampleSceneColor(uv + off * (1.0 + _Chroma * 0.5)).g;
                half b = SampleSceneColor(uv + off * (1.0 + _Chroma)).b;
                return half3(r, g, b);
            }

            half4 frag(V i) : SV_Target
            {
                float2 uv = i.sp.xy / i.sp.w;
                float2 centre = i.cp.xy / i.cp.w;
                float aspect = _ScreenParams.x / _ScreenParams.y;
                float t = _Time.y;
                float2 dir; half f;
                if (_Mode < 0.5)
                {
                    // dome: projected radius from the view normal, band at the silhouette
                    float facing = abs(normalize(i.nV).z);
                    float rr = sqrt(saturate(1.0 - facing * facing));
                    float n = ExpFbm(i.oP.xy * _NoiseScale + i.oP.z * 1.7 + _Seed) - 0.5;
                    float band = saturate((1.0 - rr) / max(_Width, 1e-3) + n * 0.5 * _NoiseAmount);
                    f = pow(sin(band * PI), 1.5) * (0.55 + 0.9 * ExpFbm(i.oP.xz * 2.4 + t * 3.0 + _Seed));
                    dir = normalize((uv - centre) * float2(aspect, 1.0) + 1e-5);
                }
                else if (_Mode < 1.5)
                {
                    float across = i.uv.y * 2.0 - 1.0;
                    f = exp(-2.6 * across * across) * (1.0 - abs(across));
                    float brk = smoothstep(0.3, 0.62, ExpFbm(float2(i.uv.x * 14.0, t * 2.5) + _Seed));
                    f *= lerp(0.75, 0.3 + brk * 0.9, saturate(_NoiseAmount));
                    dir = normalize((uv - centre) * float2(aspect, 1.0) + 1e-5);
                }
                else
                {
                    float2 q = i.uv * _NoiseScale;
                    half2 n1 = UnpackNormal(SAMPLE_TEXTURE2D(_DistortTex, sampler_DistortTex, q + float2(0, -t * 0.45) + _Seed)).xy;
                    half2 n2 = UnpackNormal(SAMPLE_TEXTURE2D(_DistortTex, sampler_DistortTex, q * 2.3 + float2(0.3, -t * 0.8))).xy;
                    float2 c = i.uv * 2.0 - 1.0;
                    f = saturate(1.0 - dot(c, c)); f *= f;
                    dir = (n1 + n2 * 0.5 * _NoiseAmount) * float2(1.0, 1.4);
                }
                float k = _Strength * _Fade * i.col.a * f;
                float2 off = dir * k * float2(1.0 / aspect, 1.0);
                half3 rgb = SampleSplit(uv, off);
                half alpha = saturate(f * _Fade * i.col.a * 8.0);
                return half4(rgb, alpha);
            }
            ENDHLSL
        }
    }
}
