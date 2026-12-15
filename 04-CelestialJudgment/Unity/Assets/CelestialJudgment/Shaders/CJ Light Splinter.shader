// Translated from the Blender node tree "CJ5 Light Splinter" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Light Splinter"
{
    Properties
    {
        [NoScaleOffset] _CJNoise ("Noise", 3D) = "gray" {}
        [HideInInspector] _P_dissolve ("dissolve", Float) = 0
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
        float _P_dissolve;
        float _P_gain;
        float _P_seed;
    CBUFFER_END
    #include "CJCommon.hlsl"
    void CJSurface(CJSurf i, out float3 rgb, out float alpha)
    {
    float n1 = ((i.P).x) * (3.0);
    float n2 = (_P_seed) * (9.0);
    float n3 = n1 + n2;
    float n4 = ((i.P).y) * (3.0);
    float n5 = ((i.P).z) * (1.3);
    float n6 = (_CJTime) * (0.22);
    float n7 = n5 - (n6);
    float3 n8 = float3(n3, n4, n7);
    float n9 = CJFbm(CJWarp((n8) * (1.5), 0.5), 4, 0.0, 0.5);
    float n10 = n9 - (0.5);
    float n11 = (n10) * (0.35);
    float n12 = i.a.x + n11;
    float n13 = (n12) * (-5.5);
    float n14 = exp(n13);
    float n15 = (n14) * (0.8);
    float n16 = CJStepAA(0.4, 0.72, n9);
    float n17 = (n16) * (0.3);
    float n18 = n15 + n17;
    float3 n19 = (i.I) * (-1.0);
    float3 n20 = reflect(n19, normalize(i.N));
    float n21 = ((n20).z) * (0.8);
    float n22 = ((n20).x) * (0.55);
    float n23 = n21 - (n22);
    float n24 = CJStepAA(0.15, 0.62, n23);
    float n25 = (n24) * (0.75);
    float n26 = ((n20).x) * (0.75);
    float n27 = ((n20).z) * (0.25);
    float n28 = n26 + n27;
    float n29 = CJStepAA(0.5, 0.9, n28);
    float n30 = (n29) * (0.45);
    float n31 = n25 + n30;
    float n32 = (n31) * (0.3);
    float n33 = n18 + n32;
    float n34 = n33 + 0.06;
    float n35 = saturate(n34 + 0.0);
    float3 n36 = lerp(lerp(lerp(lerp(float3(0.391572, 0.162029, 0.011612), float3(0.745404, 0.391572, 0.048172), saturate((n35 - 0.0) * 5.0)), float3(1.0, 0.672443, 0.194618), saturate((n35 - 0.2) * 3.846154)), float3(1.0, 0.921582, 0.672443), saturate((n35 - 0.46) * 3.571429)), float3(1.0, 0.982251, 0.904661), saturate((n35 - 0.74) * 3.846154));
    float n37 = (n35) * (0.8);
    float n38 = dot(i.N, i.I);
    float n39 = abs(n38);
    float n40 = 1.0 - (n39);
    float n41 = saturate(n40 + 0.0);
    float n42 = pow(max(n41, 0.0), 1.4);
    float n43 = (n42) * (0.3);
    float n44 = n37 + n43;
    float n45 = saturate(n44 + 0.0);
    float3 n46 = lerp(lerp(lerp(float3(0.049707, 0.158961, 0.434154), float3(0.266356, 0.467784, 0.822786), saturate((n45 - 0.0) * 2.857143)), float3(0.715693, 0.83077, 1.0), saturate((n45 - 0.35) * 3.030303)), float3(1.0, 0.982251, 0.904661), saturate((n45 - 0.68) * 3.125));
    float n47 = CJStepAA(0.45, 1.0, i.a.y);
    float n48 = (n47) * (0.7);
    float n49 = CJStepAA(0.58, 0.66, _P_seed);
    float n50 = (n49) * (0.9);
    float n51 = n48 + n50;
    float n52 = saturate(n51 + 0.0);
    float3 n53 = lerp(n36, n46, saturate(n52));
    float n54 = (n35) * (1.05);
    float n55 = n54 + 0.1;
    float n56 = CJStepAA(0.9, 1.0, i.a.x);
    float n57 = (n56) * (0.75);
    float n58 = n55 + n57;
    float n59 = (n42) * (0.15);
    float n60 = n58 + n59;
    float n61 = (n31) * (0.45);
    float n62 = n60 + n61;
    float n63 = CJStepAA(0.1, 0.02, i.a.x);
    float n64 = CJStepAA(0.0, 0.12, i.a.y);
    float n65 = (n63) * (n64);
    float n66 = CJStepAA(1.0, 0.7, i.a.y);
    float n67 = (n65) * (n66);
    float n68 = (n67) * (2.4);
    float n69 = n62 + n68;
    float n70 = (n69) * (_P_gain);
    float n71 = (_P_seed) * (7.3);
    float n72 = frac(n71);
    float n73 = (n72) * (0.55);
    float n74 = n73 + 0.55;
    float n75 = (n70) * (n74);
    float n76 = (_P_dissolve) * (1.3);
    float n77 = n76 - (0.25);
    float n78 = (_P_dissolve) * (1.3);
    float n79 = CJStepAA(n77, n78, n9);
    float n80 = (n75) * (n79);
    float n81 = max(n80, 0.0);
    float3 n82 = (n53) * (n81);
    float n83 = (n35) * (0.4);
    float n84 = n83 + 0.1;
    float n85 = (n42) * (0.1);
    float n86 = n84 + n85;
    float n87 = saturate(n86 + 0.0);
    float n88 = saturate(_P_gain + 0.0);
    float n89 = (n87) * (n88);
    float n90 = (n89) * (n79);
    float n91 = (_P_seed) * (3.7);
    float n92 = frac(n91);
    float n93 = (n92) * (0.35);
    float n94 = n93 + 0.65;
    float n95 = (n90) * (n94);
    float n96 = 1.0 - (n95);
    float n97 = saturate(n96 + 0.0);
    float3 n98 = float3(n97, n97, n97);
    rgb = (n82 + float3(0, 0, 0));
    alpha = saturate(1.0 - ((0.0 + (n98).x)));
    }
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+10" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Pass
        {
            Name "Light"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Back
            HLSLPROGRAM
            #pragma vertex CJVert
            #pragma fragment CJFrag
            ENDHLSL
        }
    }
}
