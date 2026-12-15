// Translated from the Blender node tree "CJ2 Mantle" by export_unity.py. Edit the node tree, then export again.
// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
Shader "Celestial Judgment/Guard"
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
    float n1 = (i.a.y) * (1.5);
    float n2 = (_CJTime) * (0.22);
    float n3 = n1 - (n2);
    float n4 = (i.a.x) * (6.5);
    float n5 = (i.a.w) * (5.0);
    float3 n6 = float3(n3, n4, n5);
    float n7 = CJFbm((n6) * (2.2), 5, 0.0, 0.6);
    float n8 = n7 - (0.5);
    float n9 = (n8) * (0.9);
    float n10 = i.a.x + n9;
    float n11 = CJStepAA(1.02, 0.5, n10);
    float n12 = (i.a.w) * (-0.26);
    float n13 = n12 + 0.98;
    float n14 = (n11) * (n13);
    float n15 = CJStepAA(0.1, 0.035, i.a.x);
    float n16 = n14 + n15;
    float n17 = (_P_dissolve) * (1.5);
    float n18 = n17 - (0.25);
    float n19 = n18 + 0.12;
    float n20 = 1.0 - (i.a.y);
    float n21 = (n20) * (0.6);
    float n22 = CJFbm((i.P) * (2.2), 4, 0.0, 0.55);
    float n23 = n22 - (0.5);
    float n24 = (n23) * (1.5);
    float n25 = n24 + 0.5;
    float n26 = (n25) * (0.4);
    float n27 = n21 + n26;
    float n28 = CJStepAA(n18, n19, n27);
    float n29 = (n16) * (n28);
    float n30 = saturate(n29 + 0.0);
    float n31 = saturate(n30);
    float3 n32 = (i.I) * (-1.0);
    float3 n33 = reflect(n32, normalize(i.N));
    float n34 = ((n33).z) * (0.8);
    float n35 = ((n33).x) * (0.55);
    float n36 = n34 - (n35);
    float n37 = CJStepAA(0.15, 0.62, n36);
    float n38 = (n37) * (0.75);
    float n39 = ((n33).x) * (0.75);
    float n40 = ((n33).z) * (0.25);
    float n41 = n39 + n40;
    float n42 = CJStepAA(0.5, 0.9, n41);
    float n43 = (n42) * (0.45);
    float n44 = n38 + n43;
    float n45 = (n44) * (0.42);
    float n46 = CJStepAA(0.3, 0.72, n7);
    float n47 = (n46) * (0.45);
    float n48 = n45 + n47;
    float n49 = 1.0 - (i.a.x);
    float n50 = (n49) * (0.34);
    float n51 = n48 + n50;
    float n52 = n51 - (0.16);
    float n53 = saturate(n52 + 0.0);
    float3 n54 = lerp(lerp(lerp(lerp(float3(0.043735, 0.017642, 0.006049), float3(0.291771, 0.122139, 0.025187), saturate((n53 - 0.0) * 3.846154)), float3(0.693872, 0.323143, 0.035601), saturate((n53 - 0.26) * 3.571428)), float3(0.913099, 0.597202, 0.138432), saturate((n53 - 0.54) * 3.846154)), float3(1.0, 0.921582, 0.672443), saturate((n53 - 0.8) * 5.0));
    float3 n55 = lerp(lerp(lerp(float3(0.01096, 0.023153, 0.057805), float3(0.076185, 0.158961, 0.318547), saturate((n53 - 0.0) * 2.222222)), float3(0.48515, 0.665387, 0.913099), saturate((n53 - 0.45) * 2.222222)), float3(1.0, 0.982251, 0.904661), saturate((n53 - 0.9) * 9.999998));
    float n56 = CJStepAA(0.6, 1.0, i.a.x);
    float n57 = (n56) * (0.75);
    float n58 = i.a.w + n57;
    float n59 = saturate(n58 + 0.0);
    float3 n60 = lerp(n54, n55, saturate(n59));
    float n61 = (n15) * (0.9);
    float n62 = n18 + 0.06;
    float n63 = n18 + 0.12;
    float n64 = n63 + 0.02;
    float n65 = CJStepAA(n62, n64, n27);
    float n66 = 1.0 - (n65);
    float n67 = (n28) * (n66);
    float n68 = CJStepAA(0.0, 0.06, _P_dissolve);
    float n69 = (n67) * (n68);
    float n70 = (n69) * (0.55);
    float n71 = n61 + n70;
    float n72 = saturate(n71 + 0.0);
    float3 n73 = lerp(n60, float3(1.0, 0.982251, 0.904661), saturate(n72));
    float n74 = (n53) * (0.74);
    float n75 = n74 + 0.34;
    float n76 = (n15) * (0.75);
    float n77 = n75 + n76;
    float n78 = dot(i.N, i.I);
    float n79 = abs(n78);
    float n80 = 1.0 - (n79);
    float n81 = saturate(n80 + 0.0);
    float n82 = pow(max(n81, 0.0), 1.8);
    float n83 = (n82) * (0.1);
    float n84 = n77 + n83;
    float n85 = (n84) * (_P_gain);
    float n86 = (n70) * (0.5);
    float n87 = n85 + n86;
    float3 n88 = (n73) * (n87);
    rgb = lerp(float3(0, 0, 0), n88, n31);
    alpha = saturate(1.0 - (lerp((float3(1.0, 1.0, 1.0)).x, 0.0, n31)));
    }
    #include "CJPass.hlsl"
    ENDHLSL
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent-96" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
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
