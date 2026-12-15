// Translated from the Blender node tree "CJ5 Ground Wave" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Ground Wave"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_calm ("calm", Float) = 0
        [HideInInspector] _P_cool ("cool", Float) = 0
        [HideInInspector] _P_coolback ("coolback", Float) = 0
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
        float _P_calm;
        float _P_cool;
        float _P_coolback;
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
    float n1 = (_P_calm) * (0.85);
    float n2 = 1.0 - (n1);
    float n3 = i.a.x - (0.13);
    float n4 = abs(n3);
    float n5 = (n4) * (-42.0);
    float n6 = exp(n5);
    float n7 = (n6) * (1.2);
    float n8 = i.a.x - (0.17);
    float n9 = abs(n8);
    float n10 = (n9) * (-9.0);
    float n11 = exp(n10);
    float n12 = (n11) * (0.42);
    float n13 = n7 + n12;
    float n14 = (n2) * (n13);
    float n15 = CJStepAA(0.2, 0.95, i.ex.x);
    float n16 = (n14) * (n15);
    float3 n17 = float3((i.P).x, (i.P).y, 0.0);
    float n18 = length(n17);
    float n19 = max(n18, 0.05);
    float n20 = CJDiv((i.P).x, n19);
    float n21 = (n20) * (13.0);
    float n22 = CJDiv((i.P).y, n19);
    float n23 = (n22) * (13.0);
    float n24 = n23 + _P_seed;
    float n25 = (i.a.x) * (0.55);
    float n26 = (_CJTime) * (0.55);
    float n27 = n25 - (n26);
    float3 n28 = float3(n21, n24, n27);
    float n29 = CJFbm((n28) * (1.0), 4, 0.0, 0.6);
    float n30 = (n29) * (0.5);
    float n31 = (n20) * (2.4);
    float n32 = (n22) * (2.4);
    float n33 = (_CJTime) * (0.2);
    float n34 = _P_seed + n33;
    float3 n35 = float3(n31, n32, n34);
    float n36 = CJFbm((n35) * (1.0), 3, 0.0, 0.5);
    float n37 = (n36) * (0.5);
    float n38 = n30 + n37;
    float n39 = CJStepAA(0.42, 0.58, n38);
    float n40 = (n39) * (1.0);
    float n41 = n40 + 0.3;
    float n42 = (n16) * (n41);
    float n43 = CJStepAA(0.5, 0.68, n29);
    float n44 = (n43) * (0.75);
    float n45 = (n20) * (34.0);
    float n46 = (n22) * (34.0);
    float n47 = n46 - (_P_seed);
    float n48 = (i.a.x) * (0.8);
    float n49 = (_CJTime) * (0.9);
    float n50 = n48 - (n49);
    float3 n51 = float3(n45, n47, n50);
    float n52 = CJFbm((n51) * (1.0), 3, 0.0, 0.55);
    float n53 = CJStepAA(0.52, 0.66, n52);
    float n54 = (n53) * (n43);
    float n55 = (n54) * (1.05);
    float n56 = n44 + n55;
    float n57 = (n53) * (0.16);
    float n58 = n56 + n57;
    float n59 = CJStepAA(1.0, 0.22, i.a.x);
    float n60 = (n58) * (n59);
    float n61 = CJStepAA(0.05, 0.26, i.a.x);
    float n62 = (n60) * (n61);
    float n63 = n42 + n62;
    float n64 = CJStepAA(0.0, 0.12, i.a.x);
    float n65 = (n63) * (n64);
    float n66 = (n65) * (0.6);
    float n67 = saturate(n66 + 0.0);
    float3 n68 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n67 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n67 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n67 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n67 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n67 - 0.82) * 5.555555));
    float3 n69 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n67 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n67 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n67 - 0.62) * 2.631579));
    float n70 = CJStepAA(0.35, 0.9, i.a.x);
    float n71 = (n70) * (_P_coolback);
    float n72 = _P_cool + n71;
    float n73 = saturate(n72 + 0.0);
    float3 n74 = lerp(n68, n69, saturate(n73));
    float n75 = (_P_erode) * (1.25);
    float n76 = n75 - (0.25);
    float n77 = n76 + 0.3;
    float n78 = (n29) * (0.55);
    float n79 = (n52) * (0.2);
    float n80 = n78 + n79;
    float n81 = 1.0 - (i.a.x);
    float n82 = (n81) * (0.4);
    float n83 = n80 + n82;
    float n84 = CJStepAA(n76, n77, n83);
    float n85 = (n65) * (n84);
    float n86 = (n85) * (_P_gain);
    float n87 = max(n86, 0.0);
    float3 n88 = (n74) * (n87);
    float n89 = (n43) * (n59);
    float n90 = (n89) * (0.25);
    float n91 = (n42) * (0.35);
    float n92 = n90 + n91;
    float n93 = saturate(n92 + 0.0);
    float n94 = (n93) * (n64);
    float n95 = (n94) * (n84);
    float n96 = saturate(_P_gain + 0.0);
    float n97 = (n95) * (n96);
    float n98 = 1.0 - (n97);
    float n99 = saturate(n98 + 0.0);
    float3 n100 = float3(n99, n99, n99);
    rgb = (n88 + float3(0, 0, 0));
    alpha = saturate(1.0 - ((0.0 + (n100).x)));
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
