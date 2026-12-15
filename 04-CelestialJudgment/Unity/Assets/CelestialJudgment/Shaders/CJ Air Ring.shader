// Translated from the Blender node tree "CJ5 Air Ring" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Air Ring"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_cool ("cool", Float) = 0
        [HideInInspector] _P_erode ("erode", Float) = 0
        [HideInInspector] _P_gain ("gain", Float) = 0
        [HideInInspector] _P_seed ("seed", Float) = 0
        [HideInInspector] _M_Radius ("Radius", Float) = 0
        [HideInInspector] _M_Width ("Width", Float) = 0
        [HideInInspector] _M_Height ("Height", Float) = 0
        [HideInInspector] _M_Seed ("Seed", Float) = 0
        [HideInInspector] _M_Breakup ("Breakup", Float) = 0
        [HideInInspector] _CJTime ("Time", Float) = 0
        [HideInInspector] _CJLook ("Look", Vector) = (1, 0, 0, 0)
        [HideInInspector] _CJWarm ("Warm", Color) = (1, 1, 1, 1)
        [HideInInspector] _CJCool ("Cool", Color) = (1, 1, 1, 1)
    }
    HLSLINCLUDE
    #pragma target 3.5
    #pragma multi_compile _ CJ_LOW CJ_MEDIUM
    #pragma multi_compile_instancing
    #define CJ_WAVE
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    CBUFFER_START(UnityPerMaterial)
        float4x4 _CJWorldToEffect;
        float4x4 _CJEffectToWorld;
        float4 _CJLook, _CJWarm, _CJCool;
        float _CJTime;
        float _P_cool;
        float _P_erode;
        float _P_gain;
        float _P_seed;
        float _M_Radius;
        float _M_Width;
        float _M_Height;
        float _M_Seed;
        float _M_Breakup;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = (i.a.x) * (-24.0);
    float n2 = exp(n1);
    float3 n3 = float3((i.P).x, (i.P).y, 0.0);
    float n4 = length(n3);
    float n5 = max(n4, 0.05);
    float n6 = CJDiv((i.P).x, n5);
    float n7 = (n6) * (2.2);
    float n8 = n7 + _P_seed;
    float n9 = CJDiv((i.P).y, n5);
    float n10 = (n9) * (2.2);
    float n11 = (_CJTime) * (0.6);
    float3 n12 = float3(n8, n10, n11);
    float n13 = CJFbm((n12) * (1.0), 3, 0.0, 0.5);
    float n14 = (n13) * (0.65);
    float n15 = (n6) * (9.0);
    float n16 = (n9) * (9.0);
    float n17 = n16 + _P_seed;
    float n18 = (i.a.x) * (0.5);
    float n19 = (_CJTime) * (0.8);
    float n20 = n18 - (n19);
    float3 n21 = float3(n15, n17, n20);
    float n22 = CJFbm((n21) * (1.0), 4, 0.0, 0.6);
    float n23 = (n22) * (0.35);
    float n24 = n14 + n23;
    float n25 = CJStepAA(0.4, 0.64, n24);
    float n26 = (n2) * (n25);
    float n27 = (n26) * (0.8);
    float n28 = CJStepAA(0.46, 0.66, n22);
    float n29 = (n28) * (0.6);
    float n30 = (n6) * (36.0);
    float n31 = (n9) * (36.0);
    float n32 = n31 - (_P_seed);
    float n33 = (i.a.x) * (0.7);
    float n34 = (_CJTime) * (1.2);
    float n35 = n33 - (n34);
    float3 n36 = float3(n30, n32, n35);
    float n37 = CJFbm((n36) * (1.0), 3, 0.0, 0.6);
    float n38 = CJStepAA(0.5, 0.66, n37);
    float n39 = (n38) * (0.6);
    float n40 = n29 + n39;
    float n41 = CJStepAA(1.0, 0.1, i.a.x);
    float n42 = (n40) * (n41);
    float n43 = CJStepAA(0.0, 0.1, i.a.x);
    float n44 = (n42) * (n43);
    float n45 = (n25) * (0.9);
    float n46 = n45 + 0.25;
    float n47 = (n44) * (n46);
    float n48 = n27 + n47;
    float n49 = (_P_erode) * (1.2);
    float n50 = n49 - (0.2);
    float n51 = (_P_erode) * (1.2);
    float n52 = (n22) * (0.6);
    float n53 = (n37) * (0.2);
    float n54 = n52 + n53;
    float n55 = 1.0 - (i.a.x);
    float n56 = (n55) * (0.3);
    float n57 = n54 + n56;
    float n58 = CJStepAA(n50, n51, n57);
    float n59 = (n48) * (n58);
    float n60 = (n59) * (0.62);
    float n61 = saturate(n60 + 0.0);
    float3 n62 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n61 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n61 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n61 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n61 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n61 - 0.82) * 5.555555));
    float3 n63 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n61 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n61 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n61 - 0.62) * 2.631579));
    float3 n64 = lerp(n62, n63, saturate(_P_cool));
    float n65 = (n59) * (_P_gain);
    float n66 = max(n65, 0.0);
    float3 n67 = (n64) * (n66);
    rgb = (n67 + float3(0, 0, 0));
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
