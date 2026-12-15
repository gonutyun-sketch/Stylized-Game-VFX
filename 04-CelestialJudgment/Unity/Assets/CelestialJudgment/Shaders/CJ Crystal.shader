// Translated from the Blender node tree "CJ2 Crystal" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Crystal"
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
    float n1 = dot(i.N, float3(2.3, 3.7, 4.1));
    float n2 = (_P_seed) * (3.0);
    float n3 = n1 + n2;
    float n4 = frac(n3);
    float n5 = (n4) * (0.42);
    float3 n6 = (i.I) * (-1.0);
    float3 n7 = reflect(n6, normalize(i.N));
    float n8 = ((n7).z) * (0.8);
    float n9 = ((n7).x) * (0.55);
    float n10 = n8 - (n9);
    float n11 = CJStepAA(0.15, 0.62, n10);
    float n12 = (n11) * (0.75);
    float n13 = ((n7).x) * (0.75);
    float n14 = ((n7).z) * (0.25);
    float n15 = n13 + n14;
    float n16 = CJStepAA(0.5, 0.9, n15);
    float n17 = (n16) * (0.45);
    float n18 = n12 + n17;
    float n19 = (n18) * (0.55);
    float n20 = n5 + n19;
    float n21 = dot(i.N, i.I);
    float n22 = abs(n21);
    float n23 = 1.0 - (n22);
    float n24 = saturate(n23 + 0.0);
    float n25 = pow(max(n24, 0.0), 1.6);
    float n26 = (n25) * (0.25);
    float n27 = n20 + n26;
    float n28 = saturate(n27 + 0.0);
    float n29 = (n28) * (0.4);
    float n30 = n29 + 0.52;
    float3 n31 = CJToObject(i.I);
    float3 n32 = (n31) * (0.16);
    float3 n33 = i.P - n32;
    float n34 = ((n33).x) * (2.6);
    float n35 = ((n33).y) * (2.6);
    float n36 = (_P_seed) * (9.0);
    float n37 = n35 + n36;
    float n38 = ((n33).z) * (1.1);
    float n39 = (_CJTime) * (0.1);
    float n40 = n38 - (n39);
    float3 n41 = float3(n34, n37, n40);
    float n42 = CJFbm(CJWarp((n41) * (1.9), 1.1), 4, 0.0, 0.55);
    float n43 = n42 - (0.5);
    float n44 = abs(n43);
    float n45 = CJStepAA(0.055, 0.0, n44);
    float n46 = (n45) * (0.3);
    float n47 = n30 + n46;
    float n48 = (n25) * (0.2);
    float n49 = n47 + n48;
    float n50 = (_P_dissolve) * (1.5);
    float n51 = n50 - (0.25);
    float n52 = n51 + 0.1;
    float n53 = 1.0 - (i.a.y);
    float n54 = (n53) * (0.6);
    float n55 = CJFbm((i.P) * (2.6), 4, 0.0, 0.55);
    float n56 = n55 - (0.5);
    float n57 = (n56) * (1.5);
    float n58 = n57 + 0.5;
    float n59 = (n58) * (0.4);
    float n60 = n54 + n59;
    float n61 = CJStepAA(n51, n52, n60);
    float n62 = (n49) * (n61);
    float n63 = saturate(n62 + 0.0);
    float n64 = saturate(n63);
    float3 n65 = lerp(lerp(lerp(float3(0.01096, 0.023153, 0.057805), float3(0.076185, 0.158961, 0.318547), saturate((n28 - 0.0) * 3.333333)), float3(0.48515, 0.665387, 0.913099), saturate((n28 - 0.3) * 3.125)), float3(1.0, 0.982251, 0.904661), saturate((n28 - 0.62) * 2.631579));
    float3 n66 = lerp(lerp(lerp(float3(0.291771, 0.122139, 0.025187), float3(0.693872, 0.323143, 0.035601), saturate((n28 - 0.0) * 3.333333)), float3(0.913099, 0.597202, 0.138432), saturate((n28 - 0.3) * 3.333333)), float3(1.0, 0.982251, 0.904661), saturate((n28 - 0.6) * 2.5));
    float n67 = _P_seed - (0.5);
    float n68 = (n67) * (0.5);
    float n69 = i.a.y + n68;
    float n70 = CJStepAA(0.62, 0.05, n69);
    float3 n71 = lerp(n65, n66, saturate(n70));
    float n72 = (n45) * (0.55);
    float3 n73 = lerp(n71, float3(1.0, 0.982251, 0.904661), saturate(n72));
    float n74 = n51 + 0.05;
    float n75 = n51 + 0.1;
    float n76 = n75 + 0.02;
    float n77 = CJStepAA(n74, n76, n60);
    float n78 = 1.0 - (n77);
    float n79 = (n61) * (n78);
    float n80 = CJStepAA(0.0, 0.06, _P_dissolve);
    float n81 = (n79) * (n80);
    float n82 = (n81) * (0.55);
    float n83 = (n82) * (0.35);
    float3 n84 = lerp(n73, float3(1.0, 0.982251, 0.904661), saturate(n83));
    float n85 = (n28) * (0.95);
    float n86 = n85 + 0.28;
    float n87 = (n45) * (0.5);
    float n88 = n86 + n87;
    float n89 = CJStepAA(0.4, 0.0, i.a.y);
    float n90 = (n89) * (0.55);
    float n91 = n88 + n90;
    float n92 = (n91) * (_P_gain);
    float n93 = (n83) * (1.5);
    float n94 = n92 + n93;
    float3 n95 = (n84) * (n94);
    rgb = lerp(float3(0, 0, 0), (n95 + float3(0, 0, 0)), n64);
    alpha = saturate(1.0 - (lerp((float3(1.0, 1.0, 1.0)).x, (0.0 + 0.0), n64)));
    }
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-98" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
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
