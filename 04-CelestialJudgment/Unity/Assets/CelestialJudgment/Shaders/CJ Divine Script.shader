// Translated from the Blender node tree "CJ5 Ground Script" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Divine Script"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_dissolve ("dissolve", Float) = 0
        [HideInInspector] _P_front ("front", Float) = 0
        [HideInInspector] _P_gain ("gain", Float) = 0
        [HideInInspector] _P_idle ("idle", Float) = 0
        [HideInInspector] _P_pen ("pen", Float) = 0
        [HideInInspector] _P_written ("written", Float) = 0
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
        float _P_dissolve;
        float _P_front;
        float _P_gain;
        float _P_idle;
        float _P_pen;
        float _P_written;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = _P_written - (0.06);
    float n2 = CJStepAA(_P_written, n1, i.a.z);
    float n3 = CJStepAA(0.62, 0.93, i.a.x);
    float n4 = (n3) * (0.26);
    float n5 = n4 + 0.1;
    float n6 = (n2) * (n5);
    float n7 = (n6) * (_P_idle);
    float n8 = i.a.z - (_P_written);
    float n9 = n8 + 0.04;
    float n10 = abs(n9);
    float n11 = (n10) * (-30.0);
    float n12 = exp(n11);
    float n13 = (n12) * (n2);
    float n14 = (n13) * (_P_pen);
    float n15 = (n14) * (0.9);
    float n16 = n7 + n15;
    float n17 = _P_front - (0.05);
    float n18 = CJStepAA(_P_front, n17, i.a.z);
    float n19 = (n18) * (_P_gain);
    float n20 = (n3) * (0.5);
    float n21 = n20 + 0.24;
    float n22 = ((i.W).x) * (0.9);
    float n23 = ((i.W).y) * (0.9);
    float n24 = (i.a.z) * (5.0);
    float n25 = (_CJTime) * (2.6);
    float n26 = n24 - (n25);
    float3 n27 = float3(n22, n23, n26);
    float n28 = CJFbm((n27) * (1.0), 3, 0.0, 0.5);
    float n29 = CJStepAA(0.44, 0.66, n28);
    float n30 = (n29) * (0.6);
    float n31 = n21 + n30;
    float n32 = (n19) * (n31);
    float n33 = n16 + n32;
    float n34 = _P_front - (i.a.z);
    float n35 = max(n34, 0.0);
    float n36 = (n35) * (-5.0);
    float n37 = exp(n36);
    float n38 = (n37) * (n18);
    float n39 = (n38) * (_P_gain);
    float n40 = (n39) * (1.3);
    float n41 = n33 + n40;
    float n42 = (n41) * (0.62);
    float n43 = saturate(n42 + 0.0);
    float3 n44 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n43 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n43 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n43 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n43 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n43 - 0.82) * 5.555555));
    float3 n45 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n43 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n43 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n43 - 0.62) * 2.631579));
    float n46 = (i.a.w) * (0.88);
    float3 n47 = lerp(n44, n45, saturate(n46));
    float n48 = (_P_dissolve) * (1.3);
    float n49 = n48 - (0.15);
    float n50 = n49 + 0.15;
    float n51 = ((i.W).x) * (2.2);
    float n52 = ((i.W).y) * (2.2);
    float n53 = (_CJTime) * (0.5);
    float3 n54 = float3(n51, n52, n53);
    float n55 = CJFbm((n54) * (1.3), 4, 0.0, 0.55);
    float n56 = (n55) * (0.45);
    float n57 = 1.0 - (i.a.z);
    float n58 = (n57) * (0.55);
    float n59 = n56 + n58;
    float n60 = CJStepAA(n49, n50, n59);
    float n61 = (n41) * (n60);
    float n62 = max(n61, 0.0);
    float3 n63 = (n47) * (n62);
    rgb = (n63 + float3(0, 0, 0));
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
