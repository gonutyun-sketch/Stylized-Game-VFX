// Platinum heart and golden sheath inside the pillar: a short march through a cylinder. Written by hand after the "CJ5 Atmosphere" volume.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Core Volume"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_radius ("radius", Float) = 0
        [HideInInspector] _P_column ("column", Float) = 0
        [HideInInspector] _P_front ("front", Float) = 0
        [HideInInspector] _P_height ("height", Float) = 0
        [HideInInspector] _CJTime ("Time", Float) = 0
        [HideInInspector] _CJLook ("Look", Vector) = (1, 0, 0, 0)
        [HideInInspector] _CJWarm ("Warm", Color) = (1, 1, 1, 1)
        [HideInInspector] _CJCool ("Cool", Color) = (1, 1, 1, 1)
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-10" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Light"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            ZTest Always
            Cull Front
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile _ CJ_LOW CJ_MEDIUM
            #pragma multi_compile_instancing
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #define CJ_VERTEX_NOISE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #if defined(CJ_MEDIUM)
            #define STEPS 9
            #else
            #define STEPS 16
            #endif
            CBUFFER_START(UnityPerMaterial)
                float4x4 _CJWorldToEffect;
                float4x4 _CJEffectToWorld;
                float4 _CJLook, _CJWarm, _CJCool;
                float _CJTime;
        float _P_radius;
        float _P_column;
        float _P_front;
        float _P_height;
            CBUFFER_END
            #include "CJCommon.hlsl"
            struct In { float3 pos : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Var { float4 cs : SV_POSITION; float3 W : TEXCOORD0; float4 sp : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Var Vert(In v) { Var o = (Var)0; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(v.pos); o.cs = TransformWorldToHClip(ws); o.W = CJToEffect(ws); o.sp = ComputeScreenPos(o.cs); return o; }
            float4 Frag(Var i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 o = CJToEffect(_WorldSpaceCameraPos), d = normalize(i.W - o); float R = _P_radius * 1.75;
                // ray against an endless cylinder, then against floor and top
                float a = dot(d.xy, d.xy) + 1e-6, b = dot(o.xy, d.xy), c = dot(o.xy, o.xy) - R * R, h = b * b - a * c; clip(h); h = sqrt(h);
                float t0 = max((-b - h) / a, 0.0), t1 = (-b + h) / a, dz = abs(d.z) < 1e-4 ? 1e-4 : d.z, z0 = -o.z / dz, z1 = (_P_height - o.z) / dz;
                t0 = max(t0, min(z0, z1)); t1 = min(t1, max(z0, z1));
                float2 uv = i.sp.xy / i.sp.w; float raw = SampleSceneDepth(uv);
                #if !UNITY_REVERSED_Z
                raw = lerp(UNITY_NEAR_CLIP_VALUE, 1, raw);
                #endif
                float3 hit = CJToEffect(ComputeWorldSpacePosition(uv, raw, UNITY_MATRIX_I_VP)); t1 = min(t1, dot(hit - o, d)); clip(t1 - t0);
                float ds = (t1 - t0) / STEPS, T = _CJTime; float3 sum = 0;
                [unroll] for (int k = 0; k < STEPS; k++)
                {
                    float3 p = o + d * (t0 + ds * (k + 0.5)); float r = length(p.xy), q = r / _P_radius, up = CJStep(6.0, 8.6, p.z); float3 cam = CJToCamera(float3(p.xy, 0.0));
                    float st = CJFbm(float3(p.xy * 4.6, p.z * 0.035 - T * 0.35) * 1.2, 3, 0.0, 0.62), fs = CJStep(0.46, 0.62, CJFbm(float3(p.xy * 9.5, p.z * 0.04 - T * 0.6) * 1.1, 2, 0.0, 0.6)), pk = CJFbm(float3(p.xy * 1.6, p.z * 0.30 - T * 2.6) * 1.1, 2, 0.0, 0.5);
                    float shaft = CJStep(0.48, 0.62, st), drive = 0.45 + CJStep(0.45, 0.66, pk) * 0.9, gap = lerp(CJStep(1.24, 1.68, abs(cam.x)), 1.0, up), back = lerp(_P_front, 1.0, CJStep(-0.55, 0.55, cam.z));
                    float heart = exp(q * q * -7.0) * (0.10 + shaft * 0.75 + fs * shaft * 1.3) * 2.1 * up, sh = (q - 1.0) / 0.20, sheath = (exp(-sh * sh) * 0.30 + exp(q * q * -1.8) * 0.42) * (0.12 + shaft * 0.55 + fs * shaft * 0.9) * drive;
                    float3 col = lerp(lerp(float3(0.913, 0.597, 0.138), float3(1.0, 0.922, 0.672), CJStep(0.52, 0.68, st)), float3(1.0, 0.982, 0.905), CJStep(1.0, 0.40, q));
                    sum += col * (heart + sheath) * CJStep(_P_height + 0.5, _P_height - 2.5, p.z) * back * gap;
                }
                return CJOut(sum * ds * _P_column, 0.0);
            }
            ENDHLSL
        }
    }
}
