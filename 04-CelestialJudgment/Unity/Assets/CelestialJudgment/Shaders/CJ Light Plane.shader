// Translated from the Blender node tree "CJ2 Light Plane" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Light Plane"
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
    float n1 = CJStepAA(0.4, 0.0, i.a.x);
    float n2 = (n1) * (0.5);
    float n3 = CJStepAA(0.45, 1.0, i.a.x);
    float n4 = (n3) * (0.46);
    float n5 = n2 + n4;
    float n6 = abs((i.P).x);
    float n7 = (n6) * (5.5);
    float n8 = ((i.P).z) * (0.55);
    float n9 = n7 + n8;
    float n10 = ((i.P).z) * (0.5);
    float n11 = (_CJTime) * (1.1);
    float n12 = n10 + n11;
    float3 n13 = float3(n9, 3.0, n12);
    float n14 = CJFbm(CJWarp((n13) * (2.1), 0.25), 5, 0.0, 0.6);
    float n15 = CJStepAA(0.4, 0.68, n14);
    float n16 = (n15) * (0.34);
    float n17 = n5 + n16;
    float n18 = (n6) * (1.6);
    float n19 = ((i.P).z) * (0.55);
    float n20 = (_CJTime) * (0.7);
    float n21 = n19 + n20;
    float3 n22 = float3(n18, 7.0, n21);
    float n23 = CJFbm(CJWarp((n22) * (1.7), 0.6), 4, 0.0, 0.5);
    float n24 = CJStepAA(0.4, 0.7, n23);
    float n25 = (n24) * (0.28);
    float n26 = n17 + n25;
    float n27 = n26 - (0.06);
    float n28 = (_P_charge) * (0.1);
    float n29 = n27 + n28;
    float n30 = saturate(n29 + 0.0);
    float n31 = (n30) * (0.8);
    float n32 = n31 + 0.2;
    float n33 = CJStepAA(0.955, 0.99, i.a.x);
    float n34 = (n33) * (0.45);
    float n35 = n32 + n34;
    float n36 = dot(i.N, i.I);
    float n37 = abs(n36);
    float n38 = 1.0 - (n37);
    float n39 = saturate(n38 + 0.0);
    float n40 = pow(max(n39, 0.0), 1.5);
    float n41 = (n40) * (0.12);
    float n42 = n35 + n41;
    float n43 = CJStepAA(0.0, 0.035, i.a.y);
    float n44 = (n42) * (n43);
    float n45 = (_P_dissolve) * (1.5);
    float n46 = n45 - (0.25);
    float n47 = n46 + 0.16;
    float n48 = 1.0 - (i.a.y);
    float n49 = (n48) * (0.6);
    float n50 = CJFbm((i.P) * (1.6), 4, 0.0, 0.55);
    float n51 = n50 - (0.5);
    float n52 = (n51) * (1.5);
    float n53 = n52 + 0.5;
    float n54 = (n53) * (0.4);
    float n55 = n49 + n54;
    float n56 = CJStepAA(n46, n47, n55);
    float n57 = (n44) * (n56);
    float n58 = saturate(n57 + 0.0);
    float n59 = saturate(n58);
    float3 n60 = lerp(lerp(lerp(lerp(float3(0.043735, 0.017642, 0.006049), float3(0.291771, 0.122139, 0.025187), saturate((n30 - 0.0) * 4.545455)), float3(0.693872, 0.323143, 0.035601), saturate((n30 - 0.22) * 3.846154)), float3(0.913099, 0.597202, 0.138432), saturate((n30 - 0.48) * 3.846154)), float3(1.0, 0.921582, 0.672443), saturate((n30 - 0.74) * 3.846154));
    float3 n61 = lerp(lerp(float3(0.01096, 0.023153, 0.057805), float3(0.076185, 0.158961, 0.318547), saturate((n30 - 0.0) * 2.222222)), float3(0.48515, 0.665387, 0.913099), saturate((n30 - 0.45) * 1.818182));
    float n62 = i.a.x - (0.42);
    float n63 = abs(n62);
    float n64 = (n63) * (2.4);
    float n65 = CJStepAA(0.75, 0.15, n64);
    float n66 = (n65) * (0.55);
    float3 n67 = lerp(n60, n61, saturate(n66));
    float n68 = (n33) * (0.55);
    float n69 = n46 + 0.08;
    float n70 = n46 + 0.16;
    float n71 = n70 + 0.02;
    float n72 = CJStepAA(n69, n71, n55);
    float n73 = 1.0 - (n72);
    float n74 = (n56) * (n73);
    float n75 = CJStepAA(0.0, 0.06, _P_dissolve);
    float n76 = (n74) * (n75);
    float n77 = (n76) * (0.55);
    float n78 = (n77) * (0.7);
    float n79 = n68 + n78;
    float n80 = saturate(n79 + 0.0);
    float3 n81 = lerp(n67, float3(1.0, 0.982251, 0.904661), saturate(n80));
    float n82 = (n30) * (0.72);
    float n83 = n82 + 0.42;
    float n84 = (n33) * (0.4);
    float n85 = n83 + n84;
    float n86 = (n85) * (_P_gain);
    float n87 = (n77) * (0.9);
    float n88 = n86 + n87;
    float3 n89 = (n81) * (n88);
    rgb = lerp(float3(0, 0, 0), n89, n59);
    alpha = saturate(1.0 - (lerp((float3(1.0, 1.0, 1.0)).x, 0.0, n59)));
    }
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-95" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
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
