// Translated from the Blender node tree "CJ5 Blast Wall" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Blast Wall"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_cool ("cool", Float) = 0
        [HideInInspector] _P_erode ("erode", Float) = 0
        [HideInInspector] _P_gain ("gain", Float) = 0
        [HideInInspector] _P_seed ("seed", Float) = 0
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
        float _P_seed;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = ((i.P).z) * (-13.0);
    float n2 = exp(n1);
    float3 n3 = float3((i.P).x, (i.P).y, 0.0);
    float n4 = length(n3);
    float n5 = max(n4, 0.05);
    float n6 = CJDiv((i.P).x, n5);
    float n7 = (n6) * (2.6);
    float n8 = n7 + _P_seed;
    float n9 = CJDiv((i.P).y, n5);
    float n10 = (n9) * (2.6);
    float n11 = (_CJTime) * (0.5);
    float3 n12 = float3(n8, n10, n11);
    float n13 = CJFbm((n12) * (1.0), 3, 0.0, 0.5);
    float n14 = (n13) * (0.6);
    float n15 = (n6) * (11.0);
    float n16 = (n9) * (11.0);
    float n17 = n16 + _P_seed;
    float n18 = ((i.P).z) * (0.45);
    float n19 = (_CJTime) * (1.6);
    float n20 = n18 - (n19);
    float3 n21 = float3(n15, n17, n20);
    float n22 = CJFbm((n21) * (1.0), 4, 0.0, 0.6);
    float n23 = (n22) * (0.4);
    float n24 = n14 + n23;
    float n25 = CJStepAA(0.36, 0.66, n24);
    float n26 = CJStepAA(0.46, 0.64, n22);
    float n27 = (n26) * (0.95);
    float n28 = n27 + 0.55;
    float n29 = (n25) * (n28);
    float n30 = n29 + 0.1;
    float n31 = (n2) * (n30);
    float n32 = ((i.P).z) * (-4.5);
    float n33 = exp(n32);
    float n34 = (n33) * (0.35);
    float n35 = (n34) * (n25);
    float n36 = n31 + n35;
    float n37 = (n26) * (0.62);
    float n38 = (n6) * (38.0);
    float n39 = (n9) * (38.0);
    float n40 = n39 - (_P_seed);
    float n41 = ((i.P).z) * (0.6);
    float n42 = (_CJTime) * (2.6);
    float n43 = n41 - (n42);
    float3 n44 = float3(n38, n40, n43);
    float n45 = CJFbm((n44) * (1.0), 3, 0.5, 0.6);
    float n46 = CJStepAA(0.5, 0.66, n45);
    float n47 = (n26) * (0.8);
    float n48 = n47 + 0.25;
    float n49 = (n46) * (n48);
    float n50 = n37 + n49;
    float n51 = (n25) * (0.8);
    float n52 = n51 + 0.35;
    float n53 = (n50) * (n52);
    float n54 = n36 + n53;
    float n55 = (n22) * (0.55);
    float n56 = (n13) * (0.45);
    float n57 = n55 + n56;
    float n58 = CJStepAA(0.28, 0.72, n57);
    float n59 = (n58) * (0.85);
    float n60 = n59 + 0.15;
    float n61 = (n60) * (0.25);
    float n62 = CJStepAA(n60, n61, (i.P).z);
    float n63 = (n54) * (n62);
    float n64 = (_P_erode) * (1.2);
    float n65 = n64 - (0.2);
    float n66 = n65 + 0.22;
    float n67 = (n22) * (0.45);
    float n68 = (n45) * (0.25);
    float n69 = n67 + n68;
    float n70 = 1.0 - ((i.P).z);
    float n71 = (n70) * (0.45);
    float n72 = n69 + n71;
    float n73 = CJStepAA(n65, n66, n72);
    float n74 = (n63) * (n73);
    float n75 = (n74) * (0.55);
    float n76 = saturate(n75 + 0.0);
    float3 n77 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n76 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n76 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n76 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n76 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n76 - 0.82) * 5.555555));
    float3 n78 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n76 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n76 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n76 - 0.62) * 2.631579));
    float n79 = CJStepAA(0.16, 0.62, (i.P).z);
    float n80 = (n79) * (0.95);
    float n81 = n80 + _P_cool;
    float n82 = saturate(n81 + 0.0);
    float3 n83 = lerp(n77, n78, saturate(n82));
    float n84 = dot(i.N, i.I);
    float n85 = abs(n84);
    float n86 = CJStepAA(0.02, 0.35, n85);
    float n87 = (n74) * (n86);
    float3 n88 = float3((i.W).x, (i.W).y, 0.0);
    float3 n89 = CJToCamera(n88);
    float n90 = CJStepAA(-2.5, 1.5, (n89).z);
    float n91 = (n90) * (0.58);
    float n92 = n91 + 0.42;
    float n93 = (n87) * (n92);
    float n94 = (n93) * (_P_gain);
    float n95 = max(n94, 0.0);
    float3 n96 = (n83) * (n95);
    float n97 = (n74) * (0.22);
    float n98 = saturate(n97 + 0.0);
    float n99 = (n98) * (n92);
    float n100 = saturate(_P_gain + 0.0);
    float n101 = (n99) * (n100);
    float n102 = 1.0 - (n101);
    float n103 = saturate(n102 + 0.0);
    float3 n104 = float3(n103, n103, n103);
    rgb = (n96 + float3(0, 0, 0));
    alpha = saturate(1.0 - ((0.0 + (n104).x)));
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
