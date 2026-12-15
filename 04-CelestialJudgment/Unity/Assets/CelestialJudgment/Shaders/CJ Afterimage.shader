// Translated from the Blender node tree "CJ5 Afterimage" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Afterimage"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_cool ("cool", Float) = 0
        [HideInInspector] _P_erode ("erode", Float) = 0
        [HideInInspector] _P_gain ("gain", Float) = 0
        [HideInInspector] _CJTime ("Time", Float) = 0
        [HideInInspector] _CJLook ("Look", Vector) = (1, 0, 0, 0)
        [HideInInspector] _CJWarm ("Warm", Color) = (1, 1, 1, 1)
        [HideInInspector] _CJCool ("Cool", Color) = (1, 1, 1, 1)
    }
    HLSLINCLUDE
    #pragma target 3.5
    #pragma multi_compile _ CJ_LOW CJ_MEDIUM
    #pragma multi_compile_instancing

    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    CBUFFER_START(UnityPerMaterial)
        float4x4 _CJWorldToEffect;
        float4x4 _CJEffectToWorld;
        float4 _CJLook, _CJWarm, _CJCool;
        float _CJTime;
        float _P_cool;
        float _P_erode;
        float _P_gain;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = CJStepAA(0.8, 1.0, i.a.x);
    float n2 = (n1) * (0.3);
    float n3 = ((i.P).x) * (3.2);
    float n4 = ((i.P).y) * (3.0);
    float n5 = ((i.P).z) * (0.42);
    float n6 = (_CJTime) * (1.2);
    float n7 = n5 + n6;
    float3 n8 = float3(n3, n4, n7);
    float n9 = CJFbm((n8) * (1.5), 5, 0.0, 0.6);
    float n10 = CJStepAA(0.4, 0.72, n9);
    float n11 = (n10) * (0.55);
    float n12 = CJStepAA(0.0, 0.7, i.a.x);
    float n13 = (n11) * (n12);
    float n14 = n2 + n13;
    float n15 = n14 + 0.05;
    float n16 = (_P_erode) * (1.2);
    float n17 = n16 - (0.2);
    float n18 = (_P_erode) * (1.2);
    float n19 = CJStepAA(n17, n18, n9);
    float n20 = (n15) * (n19);
    float n21 = CJStepAA(0.0, 0.06, i.a.y);
    float n22 = (n20) * (n21);
    float n23 = CJStepAA(1.0, 0.8, i.a.y);
    float n24 = (n22) * (n23);
    float n25 = (n24) * (0.75);
    float n26 = saturate(n25 + 0.0);
    float3 n27 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n26 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n26 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n26 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n26 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n26 - 0.82) * 5.555555));
    float3 n28 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n26 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n26 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n26 - 0.62) * 2.631579));
    float3 n29 = lerp(n27, n28, saturate(_P_cool));
    float n30 = (n24) * (_P_gain);
    float n31 = max(n30, 0.0);
    float3 n32 = (n29) * (n31);
    rgb = (n32 + float3(0, 0, 0));
    alpha = saturate(1.0 - ((0.0 + (float3(1.0, 1.0, 1.0)).x)));
    }
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Light"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex CJVert
            #pragma fragment CJFrag
            ENDHLSL
        }
    }
}
