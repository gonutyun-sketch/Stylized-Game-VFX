// VOID CANNON demo - dark metal cube. Its grooves and bevels gather the light of the shield, so it stays readable inside.
Shader "DOTMOSS/Void Cannon/Demo/Cube"
{
    Properties
    {
        [NoScaleOffset] _VCNoise ("Noise (3D)", 3D) = "gray" {}
        _BaseColor ("Colour", Color) = (0.54, 0.54, 0.56, 1)
        _Metallic ("Metallic", Range(0, 1)) = 0.3
        _Smoothness ("Smoothness", Range(0, 1)) = 0.62
        _Lines ("Line Glow", Range(0, 4)) = 1
        _Studio ("Studio Light", Range(0, 4)) = 1
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "Queue" = "Geometry" }
        HLSLINCLUDE
        #pragma target 3.5
        #include "../../Shaders/VoidCommon.hlsl"
        #include "../../Shaders/VoidShieldState.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor;
            float _Metallic, _Smoothness, _Lines, _Studio;
        CBUFFER_END
        float3 _LightDirection, _LightPosition;
        struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; float4 color : COLOR; };
        struct V { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; float3 normalWS : TEXCOORD1; float4 mask : TEXCOORD2; float3 positionOS : TEXCOORD3; };
        V Vert(A v)
        {
            V o;
            o.positionOS = v.positionOS.xyz;
            o.positionWS = TransformObjectToWorld(v.positionOS.xyz);
            o.normalWS = TransformObjectToWorldNormal(v.normalOS);
            o.positionCS = TransformWorldToHClip(o.positionWS);
            o.mask = v.color;
            return o;
        }
        ENDHLSL
        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT

            float3 HeatColor(float h)
            {
                float3 c = lerp(float3(0.15, 0.30, 1.0), float3(0.33, 0.10, 1.0), saturate(h / 0.13));
                c = lerp(c, float3(0.80, 0.02, 0.26), saturate((h - 0.13) / 0.13));
                c = lerp(c, float3(0.90, 0.010, 0.012), saturate((h - 0.26) / 0.12));
                c = lerp(c, float3(1.0, 0.150, 0.010), sq(saturate((h - 0.38) / 0.34)));
                return lerp(c, float3(1.0, 0.78, 0.42), pow(saturate((h - 0.72) / 0.28), 1.5));
            }

            half4 Frag(V IN) : SV_Target
            {
                float3 P = IN.positionWS, N = normalize(IN.normalWS), view = GetWorldSpaceNormalizeViewDir(P);
                float n = VoidNoise(IN.positionOS * 4.0, VoidBaseLod(distance(P, _WorldSpaceCameraPos)) + 2.0).b * 0.26;
                InputData id = (InputData)0;
                id.positionWS = P;
                id.positionCS = IN.positionCS;
                id.normalWS = N;
                id.viewDirectionWS = view;
                id.shadowCoord = TransformWorldToShadowCoord(P);
                id.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(IN.positionCS);
                id.shadowMask = half4(1, 1, 1, 1);
                id.bakedGI = 0.004;
                SurfaceData sd = (SurfaceData)0;
                sd.albedo = _BaseColor.rgb;
                sd.metallic = _Metallic;
                sd.smoothness = _Smoothness - n * 0.14;
                sd.occlusion = 1.0;
                sd.alpha = 1.0;
                sd.normalTS = half3(0, 0, 1);
                float unit = max(_VSContact.w, 1e-3), on = min(VS_PRESENCE * 1.2, 1.0), heat = VS_HEAT;
                float q = length(IN.positionOS / unit - _VSContact.xyz), run = 0.0;
                for (int i = 0; i < VS_HITS; i++) run += bell(q - _VSHits[i].w * VS_WAVE, 0.22) * _VSHitPower[i] * step(_VSHits[i].w, 1.5);
                float3 col = HeatColor(saturate(heat * (0.52 + 0.55 * exp(q * -0.75))));
                float g = IN.mask.r * (0.80 + 1.7 * heat + 4.0 * run) + IN.mask.g * (0.24 + 0.36 * heat + 0.9 * run) + 0.012 + 0.030 * heat;
                // light of the glowing shield on the faces
                float3 fill = float3(1.0, 0.13, 0.05) * (heat * heat * 0.13 * (0.6 + 0.4 * N.y) + 0.010);
                // two soft lamps of the photo studio, for this cube only
                float3 L = normalize(float3(-0.686, 0.405, -0.604)), R = reflect(-view, N);
                float3 studio = float3(0.66, 0.74, 1.0) * (0.17 * sq(saturate(N.y)) + 0.10 * pow(saturate(dot(R, normalize(float3(-0.2, 0.86, 0.46)))), 12.0))
                              + float3(0.74, 0.80, 1.0) * (0.052 * saturate(dot(N, L)) + 0.55 * pow(saturate(dot(R, L)), 24.0));
                sd.emission = (col * (g * _Lines) + fill) * on + studio * (_Studio * (1.0 + n * 0.35));
                return half4(VoidTone(UniversalFragmentPBR(id, sd).rgb), 1.0);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex ShadowVert
            #pragma fragment Frag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            V ShadowVert(A v)
            {
                V o = Vert(v);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 l = normalize(_LightPosition - o.positionWS);
            #else
                float3 l = _LightDirection;
            #endif
                o.positionCS = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(o.positionWS, o.normalWS, l)));
                return o;
            }
            half4 Frag(V IN) : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            half4 Frag(V IN) : SV_Target { return IN.positionCS.z; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormalsOnly"
            Tags { "LightMode" = "DepthNormalsOnly" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            half4 Frag(V IN) : SV_Target { return half4(normalize(IN.normalWS), 0); }
            ENDHLSL
        }
    }
}
