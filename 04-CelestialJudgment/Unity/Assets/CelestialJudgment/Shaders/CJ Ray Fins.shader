// Translated from the Blender node tree "CJ5 Ray Fins" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Ray Fins"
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
    float n1 = (i.a.x) * (-7.0);
    float n2 = exp(n1);
    float n3 = (n2) * (0.8);
    float n4 = (i.a.y) * (15.0);
    float n5 = (i.a.w) * (61.0);
    float n6 = n4 + n5;
    float n7 = (i.a.w) * (23.0);
    float n8 = (i.a.x) * (0.35);
    float n9 = (_CJTime) * (1.5);
    float n10 = n8 - (n9);
    float3 n11 = float3(n6, n7, n10);
    float n12 = CJFbm((n11) * (1.0), 4, 0.0, 0.55);
    float n13 = CJStepAA(0.48, 0.66, n12);
    float n14 = (n13) * (0.8);
    float n15 = n3 + n14;
    float n16 = (i.a.y) * (44.0);
    float n17 = (i.a.w) * (37.0);
    float n18 = n16 + n17;
    float n19 = (i.a.w) * (11.0);
    float n20 = (i.a.x) * (0.5);
    float n21 = (_CJTime) * (2.4);
    float n22 = n20 - (n21);
    float3 n23 = float3(n18, n19, n22);
    float n24 = CJFbm((n23) * (1.0), 3, 0.0, 0.5);
    float n25 = CJStepAA(0.54, 0.68, n24);
    float n26 = (n25) * (0.65);
    float n27 = n15 + n26;
    float n28 = (i.a.y) * (9.0);
    float n29 = (i.a.w) * (29.0);
    float n30 = n28 + n29;
    float n31 = (i.a.w) * (7.0);
    float n32 = (_CJTime) * (0.8);
    float3 n33 = float3(n30, n31, n32);
    float n34 = CJFbm((n33) * (1.0), 3, 0.0, 0.5);
    float n35 = CJStepAA(0.3, 0.7, n34);
    float n36 = (n35) * (0.85);
    float n37 = n36 + 0.12;
    float n38 = (n37) * (0.15);
    float n39 = CJStepAA(n37, n38, i.a.x);
    float n40 = (n27) * (n39);
    float n41 = CJStepAA(0.0, 0.06, i.a.y);
    float n42 = (n40) * (n41);
    float n43 = CJStepAA(1.0, 0.65, i.a.y);
    float n44 = (n42) * (n43);
    float n45 = (n44) * (0.62);
    float n46 = saturate(n45 + 0.0);
    float3 n47 = lerp(lerp(lerp(lerp(lerp(float3(0.027321, 0.015996, 0.005182), float3(0.208637, 0.116971, 0.025187), saturate((n46 - 0.0) * 6.25)), float3(0.597202, 0.376262, 0.093059), saturate((n46 - 0.16) * 5.0)), float3(0.871367, 0.665387, 0.287441), saturate((n46 - 0.36) * 4.166667)), float3(1.0, 0.921582, 0.672443), saturate((n46 - 0.6) * 4.545455)), float3(1.0, 0.982251, 0.904661), saturate((n46 - 0.82) * 5.555555));
    float3 n48 = lerp(lerp(lerp(float3(0.006995, 0.016807, 0.046665), float3(0.090842, 0.215861, 0.47932), saturate((n46 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n46 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n46 - 0.62) * 2.631579));
    float n49 = CJStepAA(0.25, 0.85, i.a.x);
    float n50 = (n49) * (0.75);
    float n51 = saturate(n50 + 0.0);
    float3 n52 = lerp(n47, n48, saturate(n51));
    float n53 = (n44) * (_P_gain);
    float3 n54 = float3((i.W).x, (i.W).y, 0.0);
    float3 n55 = CJToCamera(n54);
    float n56 = CJStepAA(-1.4, 0.4, (n55).z);
    float n57 = (n56) * (0.65);
    float n58 = n57 + 0.35;
    float n59 = (n53) * (n58);
    float3 n60 = float3((i.W).x, (i.W).y, 0.0);
    float3 n61 = CJToCamera(n60);
    float n62 = abs((n61).x);
    float n63 = CJStepAA(0.75, 1.25, n62);
    float n64 = 1.0 - (n63);
    float n65 = CJStepAA(5.8, 8.0, (i.W).z);
    float n66 = (n64) * (n65);
    float n67 = n63 + n66;
    float n68 = n67 - (1.0);
    float n69 = (n68) * (0.95);
    float n70 = n69 + 1.0;
    float n71 = (n59) * (n70);
    float n72 = max(n71, 0.0);
    float3 n73 = (n52) * (n72);
    rgb = (n73 + float3(0, 0, 0));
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
