// Translated from the Blender node tree "CJ2 Blade Body" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Blade Body"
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
    float n5 = pow(max(n4, 0.0), 2.6);
    float n6 = (n5) * (0.3);
    float n7 = ((i.P).x) * (1.2);
    float n8 = ((i.P).y) * (1.2);
    float n9 = ((i.P).z) * (0.4);
    float n10 = (_CJTime) * (0.9);
    float n11 = n9 - (n10);
    float3 n12 = float3(n7, n8, n11);
    float n13 = CJFbm(CJWarp((n12) * (1.9), 0.8), 5, 0.0, 0.6);
    float n14 = (n5) * (0.12);
    float n15 = n13 + n14;
    float n16 = CJStepAA(0.46, 0.7, n15);
    float n17 = (n16) * (n5);
    float n18 = (n17) * (0.35);
    float n19 = n6 + n18;
    float n20 = CJStepAA(0.0, 0.16, i.a.y);
    float n21 = (n19) * (n20);
    float n22 = CJStepAA(1.0, 0.72, i.a.y);
    float n23 = (n21) * (n22);
    float n24 = (n23) * (_P_gain);
    float n25 = saturate(n24 + 0.0);
    float n26 = saturate(n25);
    float n27 = CJStepAA(0.5, 0.75, n13);
    float3 n28 = lerp(float3(0.48515, 0.665387, 0.913099), float3(0.913099, 0.597202, 0.138432), saturate(n27));
    float3 n29 = (n28) * (0.65);
    rgb = lerp(float3(0, 0, 0), n29, n26);
    alpha = saturate(1.0 - (lerp((float3(1.0, 1.0, 1.0)).x, 0.0, n26)));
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
