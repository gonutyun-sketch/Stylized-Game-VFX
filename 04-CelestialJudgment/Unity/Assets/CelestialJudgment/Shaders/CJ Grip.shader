// Translated from the Blender node tree "CJ2 Grip" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Grip"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_dissolve ("dissolve", Float) = 0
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
        float _P_dissolve;
        float _P_gain;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = (_P_dissolve) * (1.5);
    float n2 = n1 - (0.25);
    float n3 = n2 + 0.05;
    float n4 = CJFbm((i.P) * (2.2), 4, 0.0, 0.55);
    float n5 = n4 - (0.5);
    float n6 = (n5) * (1.5);
    float n7 = n6 + 0.5;
    float n8 = CJStepAA(n2, n3, n7);
    float n9 = saturate(n8 + 0.0);
    float n10 = saturate(n9);
    float3 n11 = (i.I) * (-1.0);
    float3 n12 = reflect(n11, normalize(i.N));
    float n13 = ((n12).z) * (0.8);
    float n14 = ((n12).x) * (0.55);
    float n15 = n13 - (n14);
    float n16 = CJStepAA(0.15, 0.62, n15);
    float n17 = (n16) * (0.75);
    float n18 = ((n12).x) * (0.75);
    float n19 = ((n12).z) * (0.25);
    float n20 = n18 + n19;
    float n21 = CJStepAA(0.5, 0.9, n20);
    float n22 = (n21) * (0.45);
    float n23 = n17 + n22;
    float3 n24 = lerp(lerp(float3(0.043735, 0.017642, 0.006049), float3(0.291771, 0.122139, 0.025187), saturate((n23 - 0.0) * 2.5)), float3(0.913099, 0.597202, 0.138432), saturate((n23 - 0.4) * 2.0));
    float n25 = ((i.P).z) * (38.0);
    float n26 = atan2((i.P).y, (i.P).x);
    float n27 = n25 + n26;
    float n28 = sin(n27);
    float n29 = CJStepAA(0.86, 0.95, n28);
    float n30 = (n29) * (0.7);
    float n31 = n2 + 0.025;
    float n32 = n2 + 0.05;
    float n33 = n32 + 0.15;
    float n34 = CJStepAA(n31, n33, n7);
    float n35 = 1.0 - (n34);
    float n36 = (n8) * (n35);
    float n37 = CJStepAA(0.0, 0.06, _P_dissolve);
    float n38 = (n36) * (n37);
    float n39 = (n38) * (1.0);
    float n40 = n30 + n39;
    float n41 = saturate(n40 + 0.0);
    float3 n42 = lerp(n24, float3(1.0, 0.921582, 0.672443), saturate(n41));
    float n43 = (n23) * (0.6);
    float n44 = n43 + 0.4;
    float n45 = (n29) * (0.4);
    float n46 = n44 + n45;
    float n47 = (n46) * (_P_gain);
    float3 n48 = (n42) * (n47);
    rgb = lerp(float3(0, 0, 0), n48, n10);
    alpha = saturate(1.0 - (lerp((float3(1.0, 1.0, 1.0)).x, 0.0, n10)));
    }
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-97" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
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
        Pass
        {
            Name "Body"
            Tags { "LightMode" = "SRPDefaultUnlit" }
            ColorMask 0
            ZWrite On
            Cull Off
            HLSLPROGRAM
            #pragma vertex CJVert
            #pragma fragment CJBody
            ENDHLSL
        }
    }
}
