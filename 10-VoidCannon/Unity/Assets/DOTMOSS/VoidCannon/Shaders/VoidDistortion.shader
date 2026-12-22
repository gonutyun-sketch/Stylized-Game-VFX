// VOID CANNON - bent space: redraws the opaque scene behind the effect with an offset and takes a little light away.
// Needs the Opaque Texture of URP; without it only the darkening remains.
Shader "DOTMOSS/Void Cannon/Distortion"
{
    Properties
    {
        [NoScaleOffset] _VCNoise ("Noise (3D)", 3D) = "gray" {}
        [Enum(Beam, 0, Source, 1, Shield, 2)] _Part ("Part", Float) = 0
        _Strength ("Strength", Range(0, 4)) = 1
        _Darken ("Darken", Range(0, 1)) = 0.55
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent-20" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "VoidDistortion"
            Tags { "LightMode" = "UniversalForward" }
            Blend One [_VCBlend]
            ZWrite Off
            ZTest [_VCZTest]
            Cull [_VCCull]
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            #include "VoidCommon.hlsl"
            #include "VoidShieldState.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float _Part, _Strength, _Darken;
            CBUFFER_END

            float4 _VDState;        // seconds since the shot, hull radius

            VoidHullOut Vert(VoidHullIn v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                float3 p = v.positionOS.xyz;
                if (_Part < 0.5) p = float3(p.xy * _VDState.y * 1.02, lerp(0.4, VC_LENGTH + 0.6, p.z));
                else p *= _VDState.y * 1.03;
                VoidHullOut o = VoidHull(p);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                return o;
            }

            float3 Unit(float3 v) { return v / max(length(v), 1e-4); }

            half4 Frag(VoidHullOut IN) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
                float2 uv = GetNormalizedScreenSpaceUV(IN.positionCS);
                bool shield = _Part > 1.5;
                float unit = shield ? _VSContact.w : VC_SCALE;
                float3 dWS = -GetWorldSpaceNormalizeViewDir(IN.positionWS);
                float3 p = TransformWorldToObject(IN.positionWS), d = normalize(TransformWorldToObjectDir(dWS, false));
                if (!shield) { p = VoidToBeam(p); d = VoidToBeam(d); }
                float3 off = 0.0, at;       // offset in effect units, place on the ray where it applies
                float dark = 0.0;
                if (_Part < 0.5)
                {
                    // along the beam: a pull towards the axis plus fast turbulence in the space around it
                    float b = d.x, t = VC_TIME, pw = VC_POWER;
                    float tc = (p.x - b * dot(d, p)) / max(1.0 - b * b, 1e-3);
                    float live = ss(0.0, 1.2, VC_HEAD - tc) * ss(0.0, 1.6, tc - VC_TAIL) * ss(0.6, 2.0, tc);
                    if (VC_SURFACE < 0.5) live *= ss(VC_LENGTH, VC_LENGTH * 0.7, tc);
                    tc = clamp(tc, 0.0, VC_LENGTH);
                    float3 a = float3(tc, 0, 0);
                    at = p + d * dot(d, a - p);
                    float3 dl = at - a;
                    float r = length(dl), w = 0.62 + 0.26 * pw + 0.35 * bell(tc - VC_PULSE, 0.8) * VC_PAMP, q = r / w;
                    float shell = bell(r - w * 1.05, 0.42), edge = ss(_VDState.y, _VDState.y * 0.8, r);
                    float2 n = VoidNoise(dl * 1.7 + float3(tc * 0.75 - t * 8.0, 0, 0), 0.0).rg * 0.333;
                    float3 u = Unit(dl), v = cross(d, u);
                    off = (u * (((q * exp(-q * q) * 0.35 + shell * 0.65) * 0.115) + n.x * shell * 0.23) + v * (n.y * shell * 0.23)) * (pw * live * edge);
                    float near = ss(_VDState.y, _VDState.y * 0.35, r);
                    dark = near * near * min(pw, 1.3) * live * 0.62;
                }
                else if (_Part < 1.5)
                {
                    // the source: a lens that also drags the picture around itself; the shot throws a ring of bent space
                    float t = VC_TIME, ch = VC_CHARGE;
                    at = p - d * dot(d, p);
                    float r = length(at), k = ss(2.7, 1.45, r) * ss(0.75, 1.45, r) * ch * (1.0 + VC_LAUNCH * 0.5);
                    float3 u = Unit(at), v = cross(d, u);
                    float2 n = VoidNoise(at * 1.3 + float3(0, 0, t * 1.3), 0.0).rg * 0.333;
                    off = u * (k * (0.101 + n.x * 0.095)) + v * (k * (0.068 + n.y * 0.095));
                    float a = max(_VDState.x, 0.0), x = (r - 0.55 - a * 8.5) / 0.40;
                    off += u * (x * exp(-x * x) * exp(a * -3.6) * step(1e-4, a) * 0.27 * ss(_VDState.y, _VDState.y * 0.85, r));
                    float near = ss(2.75, 0.9, r);
                    dark = near * near * ch * 0.60;
                }
                else
                {
                    // around a shield: pressure wave of every hit and heat haze
                    float t = VS_TIME;
                    float3 c = p - d * dot(d, p);
                    float solid = 0.22 + 0.78 * ss(1.35, 2.25, length(c));
                    at = c;
                    for (int i = 0; i < VS_HITS; i++)
                    {
                        float3 h = _VSHits[i].xyz, m = p + d * dot(d, h - p) - h;
                        float a = _VSHits[i].w, r = length(m), x = (r - 0.25 - a * 7.0) / 0.34;
                        off += Unit(m) * (x * exp(-x * x) * _VSHitPower[i] * exp(a * -3.4) * 0.27 * solid);
                    }
                    float3 hc = _VSUp.xyz * 0.9, m = p + d * dot(d, hc - p) - hc;
                    float2 n = VoidNoise(m * 1.9 - _VSUp.xyz * (t * 2.2), 0.0).rg * 0.333;
                    float3 u = normalize(cross(_VSUp.xyz, d) + 1e-4), v = cross(d, u);
                    off += (u * n.x + v * n.y) * (ss(2.6, 0.9, length(m)) * VS_HEAT * 0.26);
                    off *= ss(_VDState.y, _VDState.y * 0.8, length(c));
                }
                off *= _Strength;
                dark = saturate(dark * _Darken);
                bool add = _VCTone.y > 0.5;
                if (_VCCamera.w < 0.5) return half4(0, 0, 0, add ? 1.0 - dark : dark);
                float3 a = shield ? at : VoidFromBeam(at), o = shield ? off : VoidFromBeam(off);
                float3 w0 = TransformObjectToWorld(a), w1 = TransformObjectToWorld(a + o);
                float2 uv2 = uv + ComputeNormalizedDeviceCoordinates(w1, UNITY_MATRIX_VP) - ComputeNormalizedDeviceCoordinates(w0, UNITY_MATRIX_VP);
                uv2 = clamp(uv2, 0.002, 0.998);
                float mask = saturate(length((uv2 - uv) * _ScaledScreenParams.xy) * 1.2 - 0.3);
                if (_VCCamera.x > 0.5)
                {
                    // nothing in front of the effect may be dragged into it, and the effect does not bend what is nearer
                    float eye = -TransformWorldToView(w0).z, s0 = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams), s1 = LinearEyeDepth(SampleSceneDepth(uv2), _ZBufferParams);
                    if (unity_OrthoParams.w < 0.5)
                    {
                        mask *= step(eye - 1.2 * unit, s1);
                        float front = step(eye - 1.2 * unit, s0);
                        mask *= front; dark *= front;
                    }
                }
                float3 bent = SAMPLE_TEXTURE2D_X(_CameraOpaqueTexture, sampler_LinearClamp, UnityStereoTransformScreenSpaceTex(uv2)).rgb;
                if (!add) return half4(bent * (mask * (1.0 - dark)), 1.0 - (1.0 - mask) * (1.0 - dark));
                float3 straight = SAMPLE_TEXTURE2D_X(_CameraOpaqueTexture, sampler_LinearClamp, UnityStereoTransformScreenSpaceTex(uv)).rgb;
                return half4((bent - straight) * (mask * (1.0 - dark)), 1.0 - dark);
            }
            ENDHLSL
        }
    }
}
