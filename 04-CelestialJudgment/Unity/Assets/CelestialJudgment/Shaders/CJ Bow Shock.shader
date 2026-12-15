// Translated from the Blender node tree "CJ5 Bow Shock" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Bow Shock"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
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
        float _P_gain;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = dot(i.N, i.I);
    float n2 = abs(n1);
    float n3 = 1.0 - (n2);
    float n4 = saturate(n3 + 0.0);
    float n5 = pow(max(n4, 0.0), 1.0);
    float n6 = CJStepAA(0.35, 0.97, n5);
    float3 n7 = float3((i.P).x, (i.P).y, 0.0);
    float n8 = length(n7);
    float n9 = max(n8, 0.05);
    float n10 = CJDiv((i.P).x, n9);
    float n11 = (n10) * (9.0);
    float n12 = CJDiv((i.P).y, n9);
    float n13 = (n12) * (9.0);
    float n14 = (i.a.y) * (1.8);
    float n15 = (_CJTime) * (5.0);
    float n16 = n14 - (n15);
    float3 n17 = float3(n11, n13, n16);
    float n18 = CJFbm((n17) * (1.0), 4, 0.0, 0.6);
    float n19 = CJStepAA(0.46, 0.66, n18);
    float n20 = (n19) * (0.6);
    float n21 = (n10) * (28.0);
    float n22 = (n12) * (28.0);
    float n23 = (i.a.y) * (2.2);
    float n24 = (_CJTime) * (7.0);
    float n25 = n23 - (n24);
    float3 n26 = float3(n21, n22, n25);
    float n27 = CJFbm((n26) * (1.0), 3, 0.0, 0.6);
    float n28 = CJStepAA(0.5, 0.66, n27);
    float n29 = (n28) * (0.5);
    float n30 = n20 + n29;
    float n31 = (n30) * (1.1);
    float n32 = n31 + 0.3;
    float n33 = (n6) * (n32);
    float n34 = (n30) * (0.22);
    float n35 = n33 + n34;
    float n36 = n18 - (0.5);
    float n37 = (n36) * (0.5);
    float n38 = i.a.y + n37;
    float n39 = CJStepAA(1.0, 0.12, n38);
    float n40 = (n35) * (n39);
    float n41 = (i.a.y) * (-16.0);
    float n42 = exp(n41);
    float n43 = (n42) * (0.8);
    float n44 = n40 + n43;
    float n45 = (n44) * (0.62);
    float n46 = saturate(n45 + 0.0);
    float3 n47 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n46 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n46 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n46 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n46 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n46 - 0.82) * 5.555555));
    float3 n48 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n46 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n46 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n46 - 0.62) * 2.631579));
    float n49 = CJStepAA(0.05, 0.5, i.a.y);
    float n50 = (n49) * (0.95);
    float n51 = saturate(n50 + 0.0);
    float3 n52 = lerp(n47, n48, saturate(n51));
    float n53 = (n44) * (_P_gain);
    float n54 = max(n53, 0.0);
    float3 n55 = (n52) * (n54);
    rgb = (n55 + float3(0, 0, 0));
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
