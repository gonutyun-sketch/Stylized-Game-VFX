// Light running through the floor along the seven rays, cool light pooling between them. Adds to any ground below the effect.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Ground Light"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_front ("front", Float) = 0
        [HideInInspector] _P_energy ("energy", Float) = 0
        [HideInInspector] _CJTime ("Time", Float) = 0
        [HideInInspector] _CJLook ("Look", Vector) = (1, 0, 0, 0)
        [HideInInspector] _CJWarm ("Warm", Color) = (1, 1, 1, 1)
        [HideInInspector] _CJCool ("Cool", Color) = (1, 1, 1, 1)
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-20" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Light"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Offset -1, -1
            Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma multi_compile _ CJ_LOW CJ_MEDIUM
            #pragma multi_compile_instancing
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4x4 _CJWorldToEffect;
                float4x4 _CJEffectToWorld;
                float4 _CJLook, _CJWarm, _CJCool;
                float _CJTime;
        float _P_front;
        float _P_energy;
            CBUFFER_END
            #include "CJCommon.hlsl"
            struct In { float3 pos : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Var { float4 cs : SV_POSITION; float3 W : TEXCOORD0; float4 sp : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Var Vert(In v) { Var o = (Var)0; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 ws = TransformObjectToWorld(v.pos); o.cs = TransformWorldToHClip(ws); o.W = CJToEffect(ws); o.sp = ComputeScreenPos(o.cs); return o; }
            float4 Frag(Var i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float r = length(i.W.xy), th = atan2(i.W.y, i.W.x), lobe = CJStep(0.10, 1.0, cos((th + 1.12225) * 7.0)), rq = max(r, 0.05), fr = _P_front;
                float grit = CJFbm(float3(i.W.xy / rq * 26.0, r * 0.9), 4, 0.0, 0.65), reach = CJStep(fr + 0.15, fr - 0.9, r) * exp(r * -0.30), edge = exp(abs(r - fr) * -1.3) * CJStep(0.0, 0.8, fr);
                float warm = (lobe * 0.75 + 0.18) * reach + edge * 0.16, cool = (1.0 - lobe) * reach * 0.40, k = (warm + cool) * (0.10 + CJStep(0.44, 0.70, grit)) * _P_energy * CJStep(16.0, 11.0, r);
                return float4(CJLook(lerp(float3(1.0, 0.651, 0.231), float3(0.485, 0.665, 0.913), cool / (warm + cool + 0.001)) * k), 0.0);
            }
            ENDHLSL
        }
    }
}
