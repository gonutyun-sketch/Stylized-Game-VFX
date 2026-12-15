// Translated from the Blender node tree "CJ5 Descent Wake" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Descent Wake"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_cool ("cool", Float) = 0
        [HideInInspector] _P_coolback ("coolback", Float) = 0
        [HideInInspector] _P_front ("front", Float) = 0
        [HideInInspector] _P_gain ("gain", Float) = 0
        [HideInInspector] _P_heat ("heat", Float) = 0
        [HideInInspector] _P_seed ("seed", Float) = 0
        [HideInInspector] _P_speed ("speed", Float) = 0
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
        float _P_coolback;
        float _P_front;
        float _P_gain;
        float _P_heat;
        float _P_seed;
        float _P_speed;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float3 n1 = float3((i.P).x, (i.P).y, 0.0);
    float n2 = length(n1);
    float n3 = max(n2, 0.05);
    float n4 = CJDiv((i.P).x, n3);
    float n5 = (n4) * (4.5);
    float n6 = CJDiv((i.P).y, n3);
    float n7 = (n6) * (4.5);
    float n8 = n7 + _P_seed;
    float n9 = (i.a.y) * (1.6);
    float n10 = (_CJTime) * (_P_speed);
    float n11 = n9 - (n10);
    float3 n12 = float3(n5, n8, n11);
    float n13 = CJFbm((n12) * (1.0), 4, 0.0, 0.55);
    float n14 = CJStepAA(0.45, 0.64, n13);
    float n15 = (n14) * (0.34);
    float n16 = n15 + 0.05;
    float n17 = (n4) * (15.0);
    float n18 = (n6) * (15.0);
    float n19 = n18 + _P_seed;
    float n20 = (i.a.y) * (2.2);
    float n21 = (_CJTime) * (_P_speed);
    float n22 = (n21) * (1.5);
    float n23 = n20 - (n22);
    float3 n24 = float3(n17, n19, n23);
    float n25 = CJFbm((n24) * (1.0), 3, 0.5, 0.6);
    float n26 = CJStepAA(0.48, 0.66, n25);
    float n27 = (n14) * (0.6);
    float n28 = n27 + 0.28;
    float n29 = (n26) * (n28);
    float n30 = n16 + n29;
    float n31 = (n4) * (34.0);
    float n32 = (n6) * (34.0);
    float n33 = n32 - (_P_seed);
    float n34 = (i.a.y) * (2.6);
    float n35 = (_CJTime) * (_P_speed);
    float n36 = (n35) * (2.0);
    float n37 = n34 - (n36);
    float3 n38 = float3(n31, n33, n37);
    float n39 = CJFbm((n38) * (1.0), 3, 0.0, 0.6);
    float n40 = CJStepAA(0.48, 0.64, n39);
    float n41 = (n14) * (0.35);
    float n42 = n41 + 0.14;
    float n43 = (n40) * (n42);
    float n44 = n30 + n43;
    float n45 = n13 - (0.5);
    float n46 = (n45) * (0.55);
    float n47 = i.a.y + n46;
    float n48 = CJStepAA(1.02, 0.12, n47);
    float n49 = (n44) * (n48);
    float n50 = CJStepAA(0.0, 0.16, i.a.y);
    float n51 = (n49) * (n50);
    float n52 = i.a.y - (0.3);
    float n53 = abs(n52);
    float n54 = (n53) * (-4.5);
    float n55 = exp(n54);
    float n56 = (n55) * (1.25);
    float n57 = n56 + 0.5;
    float n58 = (n51) * (n57);
    float n59 = (n58) * (0.55);
    float n60 = n59 + _P_heat;
    float n61 = saturate(n60 + 0.0);
    float3 n62 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n61 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n61 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n61 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n61 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n61 - 0.82) * 5.555555));
    float3 n63 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n61 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n61 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n61 - 0.62) * 2.631579));
    float n64 = CJStepAA(0.3, 0.95, i.a.y);
    float n65 = (n64) * (_P_coolback);
    float n66 = _P_cool + n65;
    float n67 = saturate(n66 + 0.0);
    float3 n68 = lerp(n62, n63, saturate(n67));
    float n69 = dot(i.N, i.I);
    float n70 = abs(n69);
    float n71 = CJStepAA(0.04, 0.55, n70);
    float n72 = 1.0 - (_P_front);
    float3 n73 = float3((i.W).x, (i.W).y, 0.0);
    float3 n74 = CJToCamera(n73);
    float n75 = CJStepAA(-0.5, 0.4, (n74).z);
    float n76 = (n72) * (n75);
    float n77 = _P_front + n76;
    float n78 = (n71) * (n77);
    float3 n79 = float3((i.W).x, (i.W).y, 0.0);
    float3 n80 = CJToCamera(n79);
    float n81 = abs((n80).x);
    float n82 = CJStepAA(0.55, 1.5, n81);
    float n83 = (n82) * (0.85);
    float n84 = n83 + 0.15;
    float n85 = 1.0 - (n84);
    float n86 = CJStepAA(0.36, 0.56, i.a.y);
    float n87 = (n85) * (n86);
    float n88 = n84 + n87;
    float n89 = (n78) * (n88);
    float n90 = (n89) * (_P_gain);
    float n91 = (n58) * (n90);
    float n92 = max(n91, 0.0);
    float3 n93 = (n68) * (n92);
    float n94 = (n58) * (0.35);
    float n95 = saturate(n94 + 0.0);
    float n96 = saturate(n90 + 0.0);
    float n97 = (n95) * (n96);
    float n98 = 1.0 - (n97);
    float n99 = saturate(n98 + 0.0);
    float3 n100 = float3(n99, n99, n99);
    rgb = (n93 + float3(0, 0, 0));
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
