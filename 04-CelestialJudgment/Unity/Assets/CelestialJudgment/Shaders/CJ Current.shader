// Translated from the Blender node tree "CJ5 Current" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Current"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_gain ("gain", Float) = 0
        [HideInInspector] _P_seed ("seed", Float) = 0
        [HideInInspector] _M_Head ("Head", Float) = 0
        [HideInInspector] _M_Tail ("Tail", Float) = 0
        [HideInInspector] _M_Ripple ("Ripple", Float) = 0
        [HideInInspector] _M_Seed ("Seed", Float) = 0
        [HideInInspector] _CJTime ("Time", Float) = 0
        [HideInInspector] _CJLook ("Look", Vector) = (1, 0, 0, 0)
        [HideInInspector] _CJWarm ("Warm", Color) = (1, 1, 1, 1)
        [HideInInspector] _CJCool ("Cool", Color) = (1, 1, 1, 1)
    }
    HLSLINCLUDE
    #pragma target 3.5
    #pragma multi_compile _ CJ_LOW CJ_MEDIUM
    #pragma multi_compile_instancing
    #define CJ_VEIL
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    CBUFFER_START(UnityPerMaterial)
        float4x4 _CJWorldToEffect;
        float4x4 _CJEffectToWorld;
        float4 _CJLook, _CJWarm, _CJCool;
        float _CJTime;
        float _P_gain;
        float _P_seed;
        float _M_Head;
        float _M_Tail;
        float _M_Ripple;
        float _M_Seed;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = (i.a.x) * (-42.0);
    float n2 = exp(n1);
    float n3 = (n2) * (0.85);
    float n4 = (i.a.y) * (1.8);
    float n5 = (_CJTime) * (0.75);
    float n6 = n4 - (n5);
    float n7 = (i.a.x) * (4.2);
    float n8 = (i.a.y) * (2.0);
    float n9 = (_CJTime) * (0.4);
    float n10 = n8 - (n9);
    float n11 = (i.a.x) * (1.3);
    float3 n12 = float3(n10, n11, _P_seed);
    float n13 = CJFbm((n12) * (1.3), 3, 0.0, 0.5);
    float n14 = n13 - (0.5);
    float n15 = (n14) * (2.6);
    float n16 = n7 + n15;
    float3 n17 = float3(n6, n16, _P_seed);
    float n18 = CJFbm((n17) * (1.5), 4, 0.0, 0.52);
    float n19 = n18 - (0.5);
    float n20 = (n19) * (0.55);
    float n21 = i.a.x + n20;
    float n22 = CJStepAA(1.0, 0.04, n21);
    float n23 = CJStepAA(0.36, 0.72, n18);
    float n24 = (n23) * (0.5);
    float n25 = n24 + 0.07;
    float n26 = (i.a.y) * (2.6);
    float n27 = (_CJTime) * (1.1);
    float n28 = n26 - (n27);
    float n29 = (i.a.x) * (10.0);
    float n30 = (n14) * (5.0);
    float n31 = n29 + n30;
    float n32 = _P_seed + 7.0;
    float3 n33 = float3(n28, n31, n32);
    float n34 = CJFbm((n33) * (1.2), 3, 0.0, 0.5);
    float n35 = n34 - (0.5);
    float n36 = abs(n35);
    float n37 = CJStepAA(0.05, 0.0, n36);
    float n38 = (n37) * (0.26);
    float n39 = n25 + n38;
    float n40 = (n22) * (n39);
    float n41 = n3 + n40;
    float n42 = dot(i.N, i.I);
    float n43 = abs(n42);
    float n44 = 1.0 - (n43);
    float n45 = saturate(n44 + 0.0);
    float n46 = pow(max(n45, 0.0), 1.4);
    float n47 = (n46) * (n22);
    float n48 = (n47) * (0.22);
    float n49 = n41 + n48;
    float n50 = CJStepAA(0.0, 0.34, i.ex.x);
    float n51 = (n49) * (n50);
    float n52 = CJStepAA(1.0, 0.8, i.ex.x);
    float n53 = (n51) * (n52);
    float n54 = CJStepAA(0.0, 0.22, i.a.y);
    float n55 = (n53) * (n54);
    float n56 = (n55) * (0.8);
    float n57 = n56 + 0.04;
    float n58 = saturate(n57 + 0.0);
    float3 n59 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n58 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n58 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n58 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n58 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n58 - 0.82) * 5.555555));
    float3 n60 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n58 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n58 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n58 - 0.62) * 2.631579));
    float n61 = CJStepAA(0.25, 0.85, i.a.x);
    float n62 = (n61) * (0.75);
    float n63 = CJStepAA(0.3, 0.0, i.a.x);
    float n64 = (n63) * (0.5);
    float n65 = 1.0 - (n64);
    float n66 = n65 - (n62);
    float n67 = (n66) * (i.a.w);
    float n68 = n62 + n67;
    float n69 = saturate(n68 + 0.0);
    float3 n70 = lerp(n59, n60, saturate(n69));
    float n71 = (n55) * (_P_gain);
    float n72 = max(n71, 0.0);
    float3 n73 = (n70) * (n72);
    float n74 = (n55) * (0.3);
    float n75 = 1.0 - (n74);
    float n76 = saturate(n75 + 0.0);
    float3 n77 = float3(n76, n76, n76);
    rgb = (n73 + float3(0, 0, 0));
    alpha = saturate(1.0 - ((0.0 + (n77).x)));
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
