// Translated from the Blender node tree "CJ5 Pressure Shell" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Pressure Shell"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_erode ("erode", Float) = 0
        [HideInInspector] _P_gain ("gain", Float) = 0
        [HideInInspector] _P_seed ("seed", Float) = 0
        [HideInInspector] _P_sweep ("sweep", Float) = 0
        [HideInInspector] _P_warm ("warm", Float) = 0
        [HideInInspector] _M_Amount ("Amount", Float) = 0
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
    #define CJ_SWELL
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    CBUFFER_START(UnityPerMaterial)
        float4x4 _CJWorldToEffect;
        float4x4 _CJEffectToWorld;
        float4 _CJLook, _CJWarm, _CJCool;
        float _CJTime;
        float _P_erode;
        float _P_gain;
        float _P_seed;
        float _P_sweep;
        float _P_warm;
        float _M_Amount;
        float _M_Seed;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = dot(i.N, i.I);
    float n2 = abs(n1);
    float n3 = 1.0 - (n2);
    float n4 = saturate(n3 + 0.0);
    float n5 = pow(max(n4, 0.0), 1.0);
    float n6 = CJStepAA(0.935, 0.985, n5);
    float3 n7 = float3((i.P).x, (i.P).y, 0.0);
    float n8 = length(n7);
    float n9 = max(n8, 0.05);
    float n10 = CJDiv((i.P).x, n9);
    float n11 = ((i.P).z) * (0.55);
    float n12 = cos(n11);
    float n13 = (n10) * (n12);
    float n14 = CJDiv((i.P).y, n9);
    float n15 = sin(n11);
    float n16 = (n14) * (n15);
    float n17 = n13 - (n16);
    float n18 = (n17) * (8.0);
    float n19 = (n10) * (n15);
    float n20 = (n14) * (n12);
    float n21 = n19 + n20;
    float n22 = (n21) * (8.0);
    float n23 = n22 + _P_seed;
    float n24 = ((i.P).z) * (0.5);
    float n25 = (_CJTime) * (0.9);
    float n26 = n24 - (n25);
    float3 n27 = float3(n18, n23, n26);
    float n28 = CJFbm((n27) * (1.0), 4, 0.0, 0.58);
    float n29 = CJStepAA(0.46, 0.66, n28);
    float n30 = (n29) * (0.75);
    float n31 = n30 + 0.3;
    float n32 = (n17) * (30.0);
    float n33 = (n21) * (30.0);
    float n34 = n33 + _P_seed;
    float n35 = ((i.P).z) * (0.65);
    float n36 = (_CJTime) * (1.5);
    float n37 = n35 - (n36);
    float3 n38 = float3(n32, n34, n37);
    float n39 = CJFbm((n38) * (1.0), 3, 0.5, 0.6);
    float n40 = CJStepAA(0.53, 0.68, n39);
    float n41 = (n40) * (0.65);
    float n42 = n31 + n41;
    float n43 = (n6) * (n42);
    float n44 = n5 - (0.86);
    float n45 = abs(n44);
    float n46 = CJStepAA(0.045, 0.0, n45);
    float n47 = (n40) * (0.4);
    float n48 = n47 + 0.1;
    float n49 = (n46) * (n48);
    float n50 = n43 + n49;
    float n51 = CJStepAA(0.7, 0.985, n5);
    float n52 = pow(max(n51, 0.0), 2.0);
    float n53 = (n29) * (0.45);
    float n54 = n53 + 0.2;
    float n55 = (n52) * (n54);
    float n56 = n50 + n55;
    float n57 = (n29) * (0.3);
    float n58 = (n29) * (0.6);
    float n59 = n58 + 0.2;
    float n60 = (n40) * (n59);
    float n61 = n57 + n60;
    float n62 = (n5) * (0.95);
    float n63 = n62 + 0.16;
    float n64 = (n61) * (n63);
    float n65 = n56 + n64;
    float n66 = (i.P).z - (_P_sweep);
    float n67 = abs(n66);
    float n68 = (n67) * (-11.0);
    float n69 = exp(n68);
    float n70 = (n40) * (0.75);
    float n71 = n70 + 0.18;
    float n72 = (n29) * (0.35);
    float n73 = n71 + n72;
    float n74 = (n69) * (n73);
    float n75 = n65 + n74;
    float n76 = ((i.P).z) * (-22.0);
    float n77 = exp(n76);
    float n78 = (n77) * (0.55);
    float n79 = n75 + n78;
    float n80 = (_P_erode) * (1.2);
    float n81 = n80 - (0.2);
    float n82 = n81 + 0.1;
    float n83 = (n28) * (0.5);
    float n84 = (n39) * (0.28);
    float n85 = n83 + n84;
    float n86 = 1.0 - ((i.P).z);
    float n87 = (n86) * (0.4);
    float n88 = n85 + n87;
    float n89 = CJStepAA(n81, n82, n88);
    float n90 = n81 + 0.17;
    float n91 = n81 + 0.05;
    float n92 = CJStepAA(n90, n91, n88);
    float n93 = (n89) * (n92);
    float n94 = (n93) * (0.4);
    float n95 = n79 + n94;
    float n96 = (n95) * (0.6);
    float n97 = saturate(n96 + 0.0);
    float3 n98 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n97 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n97 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n97 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n97 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n97 - 0.82) * 5.555555));
    float3 n99 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n97 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n97 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n97 - 0.62) * 2.631579));
    float n100 = CJStepAA(0.06, 0.42, (i.P).z);
    float n101 = (n100) * (0.92);
    float n102 = (_P_warm) * (0.9);
    float n103 = 1.0 - (n102);
    float n104 = (n101) * (n103);
    float n105 = saturate(n104 + 0.0);
    float3 n106 = lerp(n98, n99, saturate(n105));
    float n107 = (n95) * (n89);
    float n108 = CJStepAA(-0.005, 0.02, (i.P).z);
    float n109 = (n107) * (n108);
    float n110 = (n109) * (_P_gain);
    float n111 = max(n110, 0.0);
    float3 n112 = (n106) * (n111);
    float n113 = (n6) * (0.55);
    float n114 = (n52) * (0.25);
    float n115 = n113 + n114;
    float n116 = (n40) * (n5);
    float n117 = (n116) * (0.2);
    float n118 = n115 + n117;
    float n119 = saturate(n118 + 0.0);
    float n120 = (n119) * (n89);
    float n121 = saturate(_P_gain + 0.0);
    float n122 = (n120) * (n121);
    float n123 = 1.0 - (n122);
    float n124 = saturate(n123 + 0.0);
    float3 n125 = float3(n124, n124, n124);
    rgb = (n112 + float3(0, 0, 0));
    alpha = saturate(1.0 - ((0.0 + (n125).x)));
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
