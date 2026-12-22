// VOID CANNON demo - polished dark floor. Mirrors beam and shield with a closed formula, so it needs no reflection probe or SSR.
Shader "DOTMOSS/Void Cannon/Demo/Floor"
{
    Properties
    {
        [NoScaleOffset] _VCNoise ("Noise (3D)", 3D) = "gray" {}
        _Tint ("Tint", Color) = (1, 0.98, 1.05, 1)
        _Albedo ("Brightness", Range(0, 3)) = 1
        _Slab ("Slab Size", Range(0.5, 10)) = 3
        _Roughness ("Roughness", Range(0.05, 0.8)) = 0.19
        _Mirror ("Beam Reflection", Range(0, 8)) = 0.38
        _Stage ("Stage Light", Range(0, 4)) = 1
        _Grid ("Grid Origin (xz) and Angle", Vector) = (-1.291, -2.657, 0.57596, 0)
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
            half4 _Tint;
            float4 _Grid;
            float _Albedo, _Slab, _Roughness, _Mirror, _Stage;
        CBUFFER_END
        struct A { float4 positionOS : POSITION; float3 normalOS : NORMAL; };
        struct V { float4 positionCS : SV_POSITION; float3 positionWS : TEXCOORD0; };
        V Vert(A v) { V o; o.positionWS = TransformObjectToWorld(v.positionOS.xyz); o.positionCS = TransformWorldToHClip(o.positionWS); return o; }
        ENDHLSL
        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForwardOnly" }
            HLSLPROGRAM
            #define _SPECULAR_SETUP 1
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT

            float4x4 _VDWorldToBeam;        // world -> beam space
            float4 _VDShield;               // centre, w: 1 / units
            float4 _VDContact;              // world position of the contact
            float4 _VDHaze;                 // colour of the far end, equal to the background of the camera

            float3 HeatColor(float h)
            {
                float3 c = lerp(float3(0.15, 0.30, 1.0), float3(0.33, 0.10, 1.0), saturate(h / 0.13));
                c = lerp(c, float3(0.80, 0.02, 0.26), saturate((h - 0.13) / 0.13));
                c = lerp(c, float3(0.90, 0.010, 0.012), saturate((h - 0.26) / 0.12));
                c = lerp(c, float3(1.0, 0.150, 0.010), sq(saturate((h - 0.38) / 0.34)));
                return lerp(c, float3(1.0, 0.78, 0.42), pow(saturate((h - 0.72) / 0.28), 1.5));
            }

            // light of the beam along a mirror ray, blurred by the width of the reflection lobe
            float3 MirrorBeam(float3 P, float3 R, float alpha)
            {
                if (VC_POWER < 0.001) return 0.0;
                float3 p = mul(_VDWorldToBeam, float4(P, 1.0)).xyz, d = normalize(mul((float3x3)_VDWorldToBeam, R));
                float b = d.x, x0 = (p.x - b * dot(d, p)) / max(1.0 - b * b, 1e-3), x = clamp(x0, 0.0, VC_LENGTH), along = dot(d, float3(x, 0, 0) - p);
                if (along <= 0.0) return 0.0;
                float r = length(p + d * along - float3(x, 0, 0)), blur = along * alpha * 1.6;
                float wide = sqrt(0.36 + blur * blur), core = 0.30 * (0.26 + 0.80 * VC_POWER), cw = sqrt(core * core + blur * blur * 0.35);
                float live = ss(0.0, 1.8, VC_HEAD - x) * max(ss(0.0, 2.2, x - VC_TAIL), VC_RESIDUE) * ss(-0.3, 0.6, x) * ss(VC_LENGTH + 0.5, VC_LENGTH - 0.6, x0);
                float n = VoidNoise(float3(x * 0.55 - VC_TIME * 5.2, p.y * 0.05, r * 1.4), 1.0).r, n2 = VoidNoise(float3(x * 0.9 - VC_TIME * 8.0, r * 2.2, 3.0), 1.0).b;
                float body = exp(-r * r / (wide * wide)) * 0.6 / wide * (1.0 - 0.92 * exp(-r * r / (cw * cw)) * core / cw);
                float3 c = (float3(0.25, 0.03, 1.0) * 2.2 + float3(0.90, 0.045, 0.74) * (0.9 + 1.2 * max(n, 0.0)) + float3(0.74, 0.56, 1.0) * (0.35 + 2.2 * max(n2, 0.0))) * (body * live * VC_POWER * (0.8 + 0.8 * n));
                float3 h = mul(_VDWorldToBeam, float4(_VDContact.xyz, 1.0)).xyz;
                float a2 = dot(d, h - p), r2 = length(p + d * a2 - h), w2 = sqrt(0.30 + blur * blur);
                c += lerp(float3(0.85, 0.62, 1.0), float3(1.0, 0.45, 0.12), VC_HEAT) * (exp(-r2 * r2 / (w2 * w2)) * 0.55 / w2 * step(0.0, a2) * VC_CONTACT * 1.1 * max(0.4 + n2 * 2.2, 0.0));
                return c;
            }

            // the glowing shield as a soft ball; it stands in front of the mirrored beam
            float3 MirrorShield(float3 P, float3 R, float alpha, out float open)
            {
                open = 1.0;
                float3 o = (P - _VDShield.xyz) * _VDShield.w;
                float b = -dot(o, R);
                if (b < 0.0) return 0.0;
                float3 q = o + R * b;
                float r = length(q), w = 0.32 + b * alpha * 1.6, m = saturate((1.55 + w * 0.5 - r) / w);
                open = 1.0 - saturate((lerp(1.0, 1.75, VS_PRESENCE) + w * 0.5 - r) / w);
                if (VS_PRESENCE < 0.001) return 0.0;
                float H = saturate(VS_HEAT * (0.55 + 0.45 * exp(-length(q - float3(0, 0.9, 0)))));
                return HeatColor(H) * (m * (0.16 + 0.35 * H + 1.1 * H * H) * exp(max(b - 1.2, 0.0) * -0.35) * VS_PRESENCE);
            }

            half4 Frag(V IN) : SV_Target
            {
                float3 P = IN.positionWS, view = GetWorldSpaceNormalizeViewDir(P);
                float dist = distance(P, _WorldSpaceCameraPos), far = exp(max(dist - 16.0, 0.0) * -0.14), lod = VoidBaseLod(dist);
                float big = VoidNoise(float3(P.xz * 0.20, 0.5), lod - 2.3).b * 0.26 * far;
                float mid = VoidNoise(float3(P.xz * 0.9 + 3.1, 2.5), lod - 0.15).b * 0.26 * far;
                float fine = VoidNoise(float3(P.xz * 7.0, 4.5), lod + 2.8).b * 0.26 * far;
                float s, c;
                sincos(_Grid.z, s, c);
                float2 q = P.xz - _Grid.xy, g = float2(q.x * c + q.y * s, q.y * c - q.x * s) / _Slab + 0.5, f = frac(g);
                float jd = min(min(f.x, 1.0 - f.x), min(f.y, 1.0 - f.y)) * _Slab, px = dist * _VCCamera.z / max(view.y, 0.2);
                float joint = saturate((0.014 - jd) / max(px, 0.006) + 0.5) * min(0.014 / max(px * 0.5, 0.004), 1.0);
                float slab = frac(sin(dot(floor(g), float2(12.9898, 78.233))) * 43758.5453) - 0.5;
                float base = (0.033 + 0.016 * mid + 0.010 * slab * far + 0.012 * fine) * (1.0 - joint * 0.75) * _Albedo;
                float rough = clamp(_Roughness + big * 0.18 + mid * 0.12 + fine * 0.08 + slab * 0.05 * far, 0.08, 0.8);
                float3 N = float3(0, 1, 0);

                InputData id = (InputData)0;
                id.positionWS = P;
                id.positionCS = IN.positionCS;
                id.normalWS = N;
                id.viewDirectionWS = view;
                id.shadowCoord = TransformWorldToShadowCoord(P);
                id.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(IN.positionCS);
                id.shadowMask = half4(1, 1, 1, 1);
                SurfaceData sd = (SurfaceData)0;
                sd.albedo = base * _Tint.rgb;
                sd.specular = 0.0;              // the mirror image is added below
                sd.smoothness = 0.0;
                sd.occlusion = 1.0;
                sd.alpha = 1.0;
                sd.normalTS = half3(0, 0, 1);

                float3 wob = (VoidNoise(float3(P.xz * 1.6, 1.5), lod + 0.7).rgb * 0.010 + VoidNoise(float3(P.xz * 6.0, 6.5), lod + 2.6).rgb * 0.008) * far;
                float3 R = reflect(-view, normalize(N + float3(wob.x, 0, wob.y)));
                float alpha = rough * rough, fresnel = 0.055 + 0.945 * pow(1.0 - saturate(view.y), 5.0);
                // two wide studio lamps, diffuse and mirrored light together; the cube takes some of it away
                float3 stage = float3(0.0065, 0.0040, 0.0125) + float3(0.011, 0.0, 0.001) * (VS_HEAT * VS_HEAT * VS_PRESENCE)
                             + float3(0.0395, 0.0445, 0.0545) * exp(-sq((P.x - 1.24) / 10.06) - sq((P.z - 6.76) / 10.79))
                             + float3(0.0385, 0.0420, 0.0550) * exp(-sq((P.x + 4.13) / 20.93) - sq((P.z - 25.49) / 23.09));
                float2 box = float2(q.x * c + q.y * s, q.y * c - q.x * s), side = float2(-c, s) * 0.55;
                float near = length(max(abs(box) - 0.74, 0.0)), cast = length(max(abs(box - side) - 0.62, 0.0));
                stage *= (1.0 - 0.50 * exp(near * -2.4)) * (1.0 - 0.42 * exp(-cast * cast * 1.7)) * (base / 0.0295) * _Stage;
                float open;
                float3 glow = MirrorShield(P, R, alpha, open) * 3.0;
                float3 mirror = (MirrorBeam(P, R, alpha) * (3.6 * open) + glow) * _Mirror;
                sd.emission = mirror * (fresnel * (1.0 - joint * 0.8)) + stage;
                return half4(lerp(VoidTone(UniversalFragmentPBR(id, sd).rgb), _VDHaze.rgb, ss(40.0, 105.0, dist)), 1.0);
            }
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
            half4 Frag(V IN) : SV_Target { return half4(0, 1, 0, 0); }
            ENDHLSL
        }
    }
}
