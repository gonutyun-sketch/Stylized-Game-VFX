// Translated from the Blender node tree "CJ2 Core" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Blade Core"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_charge ("charge", Float) = 0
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
        float _P_charge;
        float _P_dissolve;
        float _P_gain;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = (_P_dissolve) * (1.5);
    float n2 = n1 - (0.25);
    float n3 = n2 + 0.12;
    float n4 = 1.0 - (i.a.y);
    float n5 = (n4) * (0.6);
    float n6 = CJFbm((i.P) * (2.2), 4, 0.0, 0.55);
    float n7 = n6 - (0.5);
    float n8 = (n7) * (1.5);
    float n9 = n8 + 0.5;
    float n10 = (n9) * (0.4);
    float n11 = n5 + n10;
    float n12 = CJStepAA(n2, n3, n11);
    float n13 = saturate(n12 + 0.0);
    float n14 = saturate(n13);
    float n15 = dot(i.N, i.I);
    float n16 = abs(n15);
    float n17 = 1.0 - (n16);
    float n18 = saturate(n17 + 0.0);
    float n19 = pow(max(n18, 0.0), 1.6);
    float n20 = (n19) * (0.6);
    float3 n21 = lerp(float3(1.0, 0.982251, 0.904661), float3(0.48515, 0.665387, 0.913099), saturate(n20));
    float n22 = (_P_charge) * (1.3);
    float n23 = n22 + 1.7;
    float n24 = (n23) * (_P_gain);
    float3 n25 = (n21) * (n24);
    rgb = lerp(float3(0, 0, 0), n25, n14);
    alpha = saturate(1.0 - (lerp((float3(1.0, 1.0, 1.0)).x, 0.0, n14)));
    }
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-99" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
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
