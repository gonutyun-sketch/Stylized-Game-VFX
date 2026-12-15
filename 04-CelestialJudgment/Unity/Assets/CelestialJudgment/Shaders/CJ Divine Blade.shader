// Translated from the Blender node tree "CJ2 Divine Blade" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Divine Blade"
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
    float3 n1 = CJToObject(i.I);
    float3 n2 = (n1) * (0.0);
    float3 n3 = i.P - n2;
    float n4 = ((n3).x) * (3.1);
    float n5 = ((n3).y) * (3.1);
    float n6 = ((n3).z) * (0.62);
    float n7 = (_CJTime) * (0.55);
    float n8 = n6 + n7;
    float3 n9 = float3(n4, n5, n8);
    float n10 = CJFbm(CJWarp((n9) * (1.75), 0.5), 5, 0.0, 0.58);
    float n11 = (n10) * (0.42);
    float3 n12 = (n1) * (0.16);
    float3 n13 = i.P - n12;
    float n14 = ((n13).x) * (3.1);
    float n15 = ((n13).y) * (3.1);
    float n16 = ((n13).z) * (0.62);
    float n17 = (_CJTime) * (0.87);
    float n18 = n16 + n17;
    float3 n19 = float3(n14, n15, n18);
    float n20 = CJFbm(CJWarp((n19) * (1.75), 0.5), 5, 0.0, 0.58);
    float n21 = (n20) * (0.34);
    float n22 = n11 + n21;
    float3 n23 = (n1) * (0.36);
    float3 n24 = i.P - n23;
    float n25 = ((n24).x) * (3.1);
    float n26 = ((n24).y) * (3.1);
    float n27 = ((n24).z) * (0.62);
    float n28 = (_CJTime) * (1.27);
    float n29 = n27 + n28;
    float3 n30 = float3(n25, n26, n29);
    float n31 = CJFbm(CJWarp((n30) * (1.75), 0.5), 5, 0.0, 0.58);
    float n32 = (n31) * (0.24);
    float n33 = n22 + n32;
    float n34 = 1.0 - (i.a.x);
    float n35 = (n34) * (0.12);
    float n36 = n33 + n35;
    float n37 = (_P_charge) * (0.05);
    float n38 = n36 + n37;
    float n39 = CJStepAA(0.3, 0.68, n38);
    float n40 = (n39) * (0.18);
    float n41 = n40 + 0.8;
    float n42 = CJStepAA(0.7, 0.82, i.a.x);
    float n43 = (n42) * (0.15);
    float n44 = n41 + n43;
    float3 n45 = (i.I) * (-1.0);
    float3 n46 = reflect(n45, normalize(i.N));
    float n47 = ((n46).z) * (0.8);
    float n48 = ((n46).x) * (0.55);
    float n49 = n47 - (n48);
    float n50 = CJStepAA(0.15, 0.62, n49);
    float n51 = (n50) * (0.75);
    float n52 = ((n46).x) * (0.75);
    float n53 = ((n46).z) * (0.25);
    float n54 = n52 + n53;
    float n55 = CJStepAA(0.5, 0.9, n54);
    float n56 = (n55) * (0.45);
    float n57 = n51 + n56;
    float n58 = (n57) * (0.1);
    float n59 = n44 + n58;
    float n60 = (_P_dissolve) * (1.5);
    float n61 = n60 - (0.25);
    float n62 = n61 + 0.05;
    float n63 = 1.0 - (i.a.y);
    float n64 = (n63) * (0.6);
    float n65 = CJFbm((i.P) * (2.2), 4, 0.0, 0.55);
    float n66 = n65 - (0.5);
    float n67 = (n66) * (1.5);
    float n68 = n67 + 0.5;
    float n69 = (n68) * (0.4);
    float n70 = n64 + n69;
    float n71 = CJStepAA(n61, n62, n70);
    float n72 = (n59) * (n71);
    float n73 = saturate(n72 + 0.0);
    float n74 = saturate(n73);
    float3 n75 = lerp(lerp(lerp(lerp(float3(0.01096, 0.023153, 0.057805), float3(0.076185, 0.158961, 0.318547), saturate((n39 - 0.0) * 3.571429)), float3(0.346704, 0.445201, 0.564712), saturate((n39 - 0.28) * 4.166667)), float3(0.814847, 0.723055, 0.496933), saturate((n39 - 0.52) * 4.166667)), float3(1.0, 0.982251, 0.904661), saturate((n39 - 0.76) * 4.166667));
    float3 n76 = lerp(lerp(float3(0.291771, 0.122139, 0.025187), float3(0.913099, 0.597202, 0.138432), saturate((n57 - 0.0) * 2.222222)), float3(1.0, 0.982251, 0.904661), saturate((n57 - 0.45) * 1.818182));
    float n77 = (n42) * (0.72);
    float3 n78 = lerp(n75, n76, saturate(n77));
    float n79 = n61 + 0.025;
    float n80 = n61 + 0.05;
    float n81 = n80 + 0.02;
    float n82 = CJStepAA(n79, n81, n70);
    float n83 = 1.0 - (n82);
    float n84 = (n71) * (n83);
    float n85 = CJStepAA(0.0, 0.06, _P_dissolve);
    float n86 = (n84) * (n85);
    float n87 = (n86) * (0.55);
    float n88 = CJStepAA(0.1, 0.0, i.a.x);
    float n89 = (n88) * (0.8);
    float n90 = n87 + n89;
    float n91 = saturate(n90 + 0.0);
    float3 n92 = lerp(n78, float3(1.0, 0.982251, 0.904661), saturate(n91));
    float n93 = dot(i.N, i.I);
    float n94 = abs(n93);
    float n95 = 1.0 - (n94);
    float n96 = saturate(n95 + 0.0);
    float n97 = pow(max(n96, 0.0), 2.2);
    float n98 = (n97) * (0.45);
    float n99 = 1.0 - (n42);
    float n100 = (n98) * (n99);
    float3 n101 = lerp(n92, float3(0.48515, 0.665387, 0.913099), saturate(n100));
    float n102 = (n39) * (0.55);
    float n103 = n102 + 0.26;
    float n104 = (n57) * (0.4);
    float n105 = n103 + n104;
    float n106 = (n42) * (0.22);
    float n107 = n105 + n106;
    float n108 = CJStepAA(0.1, 0.0, i.a.x);
    float n109 = (n108) * (0.4);
    float n110 = n107 + n109;
    float n111 = (n97) * (0.12);
    float n112 = n110 + n111;
    float n113 = (_P_charge) * (0.25);
    float n114 = n113 + 1.0;
    float n115 = (n112) * (n114);
    float n116 = (n115) * (_P_gain);
    float n117 = (n87) * (1.8);
    float n118 = n116 + n117;
    float3 n119 = (n101) * (n118);
    rgb = lerp(float3(0, 0, 0), n119, n74);
    alpha = saturate(1.0 - (lerp((float3(1.0, 1.0, 1.0)).x, 0.0, n74)));
    }
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-100" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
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
        Pass
        {
            Name "Body"
            Tags { "LightMode" = "SRPDefaultUnlit" }
            ColorMask 0
            ZWrite On
            Cull Back
            HLSLPROGRAM
            #pragma vertex CJVert
            #pragma fragment CJBody
            ENDHLSL
        }
    }
}
