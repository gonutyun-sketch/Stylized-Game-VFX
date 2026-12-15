// Translated from the Blender node tree "CJ5 Pillar" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Pillar"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_cool ("cool", Float) = 0
        [HideInInspector] _P_front ("front", Float) = 0
        [HideInInspector] _P_gain ("gain", Float) = 0
        [HideInInspector] _P_head ("head", Float) = 0
        [HideInInspector] _P_heat ("heat", Float) = 0
        [HideInInspector] _P_open ("open", Float) = 0
        [HideInInspector] _P_seed ("seed", Float) = 0
        [HideInInspector] _P_speed ("speed", Float) = 0
        [HideInInspector] _P_tail ("tail", Float) = 0
        [HideInInspector] _P_twist ("twist", Float) = 0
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
        float _P_front;
        float _P_gain;
        float _P_head;
        float _P_heat;
        float _P_open;
        float _P_seed;
        float _P_speed;
        float _P_tail;
        float _P_twist;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float3 n1 = float3((i.P).x, (i.P).y, 0.0);
    float n2 = length(n1);
    float n3 = max(n2, 0.05);
    float n4 = CJDiv((i.P).x, n3);
    float n5 = (i.a.y) * (_P_twist);
    float n6 = cos(n5);
    float n7 = (n4) * (n6);
    float n8 = CJDiv((i.P).y, n3);
    float n9 = sin(n5);
    float n10 = (n8) * (n9);
    float n11 = n7 - (n10);
    float n12 = (n11) * (5.5);
    float n13 = (n4) * (n9);
    float n14 = (n8) * (n6);
    float n15 = n13 + n14;
    float n16 = (n15) * (5.5);
    float n17 = n16 + _P_seed;
    float n18 = ((i.W).z) * (0.03);
    float n19 = (_CJTime) * (_P_speed);
    float n20 = (n19) * (0.16);
    float n21 = n18 - (n20);
    float3 n22 = float3(n12, n17, n21);
    float n23 = CJFbm((n22) * (1.0), 4, 0.0, 0.55);
    float n24 = CJStepAA(0.47, 0.66, n23);
    float n25 = (n24) * (0.26);
    float n26 = n25 + 0.07;
    float n27 = (n11) * (19.0);
    float n28 = (n15) * (19.0);
    float n29 = n28 + _P_seed;
    float n30 = ((i.W).z) * (0.04);
    float n31 = (_CJTime) * (_P_speed);
    float n32 = (n31) * (0.3);
    float n33 = n30 - (n32);
    float3 n34 = float3(n27, n29, n33);
    float n35 = CJFbm((n34) * (1.0), 3, 0.5, 0.6);
    float n36 = CJStepAA(0.56, 0.7, n35);
    float n37 = (n24) * (0.7);
    float n38 = n37 + 0.34;
    float n39 = (n36) * (n38);
    float n40 = n26 + n39;
    float n41 = (n11) * (44.0);
    float n42 = (n15) * (44.0);
    float n43 = n42 + _P_seed;
    float n44 = ((i.W).z) * (0.05);
    float n45 = (_CJTime) * (_P_speed);
    float n46 = (n45) * (0.42);
    float n47 = n44 - (n46);
    float3 n48 = float3(n41, n43, n47);
    float n49 = CJFbm((n48) * (1.0), 3, 0.0, 0.6);
    float n50 = CJStepAA(0.46, 0.64, n49);
    float n51 = (n24) * (0.34);
    float n52 = n51 + 0.16;
    float n53 = (n50) * (n52);
    float n54 = n40 + n53;
    float n55 = CJStepAA(0.6, 0.72, n23);
    float n56 = (n55) * (0.22);
    float n57 = n54 + n56;
    float n58 = (n11) * (7.0);
    float n59 = (n15) * (7.0);
    float n60 = n59 - (_P_seed);
    float n61 = ((i.W).z) * (0.34);
    float n62 = (_CJTime) * (_P_speed);
    float n63 = (n62) * (1.35);
    float n64 = n61 - (n63);
    float3 n65 = float3(n58, n60, n64);
    float n66 = CJFbm((n65) * (1.0), 3, 0.0, 0.5);
    float n67 = CJStepAA(0.48, 0.68, n66);
    float n68 = (n67) * (1.15);
    float n69 = n68 + 0.3;
    float n70 = (n57) * (n69);
    float3 n71 = float3((i.W).x, (i.W).y, 0.0);
    float3 n72 = CJToCamera(n71);
    float n73 = abs((n72).x);
    float n74 = n73 - (1.35);
    float n75 = max(n74, 0.0);
    float n76 = (n75) * (-1.2);
    float n77 = exp(n76);
    float n78 = (n77) * (0.95);
    float n79 = n78 + 0.55;
    float n80 = (n70) * (n79);
    float n81 = (n80) * (0.55);
    float n82 = n81 + _P_heat;
    float n83 = (n77) * (0.22);
    float n84 = n82 + n83;
    float n85 = saturate(n84 + 0.0);
    float3 n86 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n85 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n85 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n85 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n85 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n85 - 0.82) * 5.555555));
    float3 n87 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n85 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n85 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n85 - 0.62) * 2.631579));
    float3 n88 = lerp(n86, n87, saturate(_P_cool));
    float n89 = dot(i.N, i.I);
    float n90 = abs(n89);
    float n91 = CJStepAA(0.03, 0.55, n90);
    float n92 = _P_head - (2.4);
    float n93 = CJStepAA(_P_head, n92, (i.W).z);
    float n94 = _P_tail - (0.01);
    float n95 = _P_tail + 3.0;
    float n96 = CJStepAA(n94, n95, (i.W).z);
    float n97 = (n93) * (n96);
    float n98 = (n91) * (n97);
    float n99 = CJStepAA(34.0, 9.0, (i.W).z);
    float n100 = (n99) * (0.75);
    float n101 = n100 + 0.25;
    float n102 = (n98) * (n101);
    float n103 = 1.0 - (_P_front);
    float n104 = CJStepAA(-0.7, 0.5, (n72).z);
    float n105 = (n103) * (n104);
    float n106 = _P_front + n105;
    float n107 = CJStepAA(-2.2, -0.8, (n72).z);
    float n108 = (n106) * (n107);
    float n109 = (n102) * (n108);
    float3 n110 = float3((i.W).x, (i.W).y, 0.0);
    float3 n111 = CJToCamera(n110);
    float n112 = abs((n111).x);
    float n113 = CJStepAA(1.24, 1.66, n112);
    float n114 = 1.0 - (n113);
    float n115 = CJStepAA(5.8, 8.0, (i.W).z);
    float n116 = (n114) * (n115);
    float n117 = n113 + n116;
    float n118 = max(n117, _P_open);
    float n119 = (n109) * (n118);
    float n120 = (n80) * (n119);
    float n121 = (n120) * (_P_gain);
    float n122 = max(n121, 0.0);
    float3 n123 = (n88) * (n122);
    float n124 = (n80) * (0.45);
    float n125 = saturate(n124 + 0.0);
    float n126 = (n125) * (n119);
    float n127 = saturate(_P_gain + 0.0);
    float n128 = (n126) * (n127);
    float n129 = 1.0 - (n128);
    float n130 = saturate(n129 + 0.0);
    float3 n131 = float3(n130, n130, n130);
    rgb = (n123 + float3(0, 0, 0));
    alpha = saturate(1.0 - ((0.0 + (n131).x)));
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
