// Explosion demo - dark studio floor with a Blender-style grid, lit by the main light and the
// explosion's point light so the flash reads on the ground. Copyright (C) 2026 Dotmoss.
// Explosion Asset License v1.0.
Shader "Dotmoss/Explosion/Showcase Grid"
{
    Properties
    {
        _Base ("Base", Color) = (0.016, 0.017, 0.02, 1)
        _Line ("Line", Color) = (0.16, 0.17, 0.19, 1)
        _Cell ("Cell Size", Float) = 1
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            Name "Grid"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _FORWARD_PLUS
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial)
                half4 _Base; half4 _Line; float _Cell;
            CBUFFER_END
            struct A { float4 pos : POSITION; float3 nrm : NORMAL; };
            struct V { float4 pos : SV_POSITION; float3 w : TEXCOORD0; float3 n : TEXCOORD1; };
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.pos.xyz); o.pos = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.nrm); return o; }
            half4 frag(V i) : SV_Target
            {
                float2 g = i.w.xz / _Cell;
                float2 d = abs(frac(g - 0.5) - 0.5) / fwidth(g);
                float lineMask = 1.0 - saturate(min(d.x, d.y) - 0.5);
                half3 alb = lerp(_Base.rgb, _Line.rgb, lineMask);
                Light ml = GetMainLight();
                half3 lit = alb * (ml.color * saturate(dot(i.n, ml.direction)) + 0.35);
                #if defined(_ADDITIONAL_LIGHTS)
                uint n = GetAdditionalLightsCount();
                InputData inputData = (InputData)0;
                inputData.positionWS = i.w;
                inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.pos);
                LIGHT_LOOP_BEGIN(n)
                    Light l = GetAdditionalLight(lightIndex, i.w);
                    lit += alb * l.color * l.distanceAttenuation * saturate(dot(i.n, l.direction)) * 3.0;
                LIGHT_LOOP_END
                #endif
                return half4(lit, 1);
            }
            ENDHLSL
        }
        // depth for URP's depth prepass, so soft particles and distortion see the floor
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct A { float4 pos : POSITION; };
            float4 vert(A i) : SV_POSITION { return TransformObjectToHClip(i.pos.xyz); }
            half frag() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }
            ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            struct A { float4 pos : POSITION; float3 nrm : NORMAL; };
            struct V { float4 pos : SV_POSITION; float3 n : TEXCOORD0; };
            V vert(A i) { V o; o.pos = TransformObjectToHClip(i.pos.xyz); o.n = TransformObjectToWorldNormal(i.nrm); return o; }
            half4 frag(V i) : SV_Target { return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
