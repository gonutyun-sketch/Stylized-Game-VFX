// HOLY SHIELD - Dotmoss. The corona: streamers like those of the sun in an eclipse. They stand on the outline of the shield, broad at the foot and drawn to a point, long ones beside short ones.
// Drawn on a flat ring that always faces the camera; the matter itself lives in the space of the shield.
Shader "Dotmoss/Holy Shield/Corona"
{
    Properties
    {
        [NoScaleOffset] _HSNoise ("Noise (3D)", 3D) = "" {}
        [KeywordEnum(Low, Medium, High)] _HS_Quality ("Quality", Float) = 1
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+1" "RenderType" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "Holy Shield Corona"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off ZTest LEqual Cull Off

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_local_fragment _HS_QUALITY_LOW _HS_QUALITY_MEDIUM _HS_QUALITY_HIGH
            #pragma multi_compile_fog
            #include "HolyCommon.hlsl"

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };      // xy: direction on the ring, z: 0 inside .. 1 outside
            struct Varyings { float4 positionCS : SV_POSITION; float3 shield : TEXCOORD0; float fog : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };

            float Room() { return (0.62 + 0.80 * smoothstep(0.55, 1.05, _HSLevel.w)) * max(_HSCorona.x, 0.05) + _HSCorona.w * 0.9; }

            Varyings Vert(Attributes v)
            {
                Varyings o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float3 eye; float ortho = unity_OrthoParams.w;
                eye = ortho > 0.5 ? normalize(mul((float3x3)UNITY_MATRIX_I_M, UNITY_MATRIX_V[2].xyz) / _HSShape.xyz) * 1000.0 : WorldToShield(GetCameraPositionWS());
                float e = length(eye); float3 a = eye / max(e, 1e-4), u = normalize(cross(abs(a.y) > 0.95 ? float3(1, 0, 0) : float3(0, 1, 0), a)), w = cross(a, u); float reach = lerp(0.93, 1.04 + Room(), v.positionOS.z);
                float limit = e * 0.97, hold = min(reach, limit), flat_ = hold * e / sqrt(max(e * e - hold * hold, 1e-3)); float3 p = (u * v.positionOS.x + w * v.positionOS.y) * min(flat_, 40.0);
                o.shield = p; o.positionCS = e < 1.12 || _HSLevel.w < 0.005 ? float4(2, 2, 2, 1) : TransformObjectToHClip(ShieldToObject(p)); o.fog = ComputeFogFactor(o.positionCS.z); return o;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 o, d; ViewRay(i.shield, o, d); float3 across = o - d * dot(o, d); float h = length(across); float3 n = across / h, a = normalize(o); Answer hit = ReadAnswer(n);
                float t = _HSTime.x * 1.15, amount = _HSLevel.w, size = max(_HSCorona.x, 0.05), full = smoothstep(0.62, 1.02, amount), e = max(h - 1.0 - hit.dent, 0.0) / size;
                float3 side = normalize(cross(d, n)), slow = float3(0, t * 0.055, 0); float4 s0 = Noise4(n * 1.25 + slow), s1 = Noise4((n + a * (e * 0.9 - t * 0.22)) * 2.7);
                float sweep = (s0.y - 0.5) * 2.6 * e / (1.0 + e * 0.9 * full) + (s1.z - 0.5) * 0.95 * min(e * 2.0, 0.55); float3 q = normalize(n + side * sweep);      // bent like field lines
                float3 rise = q + a * (e * lerp(0.95, 0.60, full) - t * 0.21);
                #if defined(_HS_QUALITY_LOW)
                    float matter = Noise(rise * 2.55);
                #else
                    float matter = Noise(rise * 2.55 + Warp(rise * 2.08) * 0.94);
                #endif
                float tongue = Crest(matter, 0.455, 0.085, 5.0); float4 c0 = Noise4(q * 1.55 + slow * 3.0), c1 = Noise4(q * 6.0 + slow * 9.0 + 3.0);
                float dense = _HSCorona.y, mass = smoothstep(0.62 - 0.26 * dense, 0.80 - 0.14 * dense, c0.y), mid = smoothstep(0.34, 0.68, c1.y);
                #if defined(_HS_QUALITY_HIGH)
                    float fine = smoothstep(0.34, 0.68, Noise4(q * 21.0 + slow * 21.0).z);
                #else
                    float fine = smoothstep(0.34, 0.68, c1.x);
                #endif
                float breath = 0.84 + 0.16 * sin(t * 1.1 + mass * 9.0 + mid * 4.0), room = lerp(0.66, 1.42, smoothstep(-0.15, 0.85, n.y)); amount += hit.wave * 0.22 + hit.pure * 0.10;
                float reach = amount * (0.055 + 0.40 * (0.12 + 0.16 * full + (0.80 + 0.30 * full) * mass) * (0.30 + 0.75 * mid) * lerp(1.0, room * 1.15, full)) * breath + 0.012;
                float stream = exp(-e / (reach * lerp(1.0, 1.55, full))) * smoothstep(room, room * 0.35, e), rays = stream * (0.10 + 0.95 * mid) * (0.35 + 0.85 * fine) * (0.25 + 0.85 * mass);
                float plasma = tongue * exp(-e * 0.80 / reach) * smoothstep(room, room * 0.30, e) * (0.25 + 1.15 * mass) * (0.45 + 0.85 * mid) * smoothstep(0.0, 0.05, e), foot = exp(-e * 13.0) * (0.10 + 0.75 * mid * mass + 0.95 * tongue) * (0.55 + 0.60 * fine);
                float air = (exp(-e * 3.2) * 0.05 + full * exp(-e * 2.0) * (0.10 + 0.16 * mass) * smoothstep(room * 1.2, 0.0, e)) * amount;
                // the radiant wave of full activation
                float run = h - _HSCorona.z - (mass - 0.5) * 0.30 - (matter - 0.5) * 0.35, wave = exp(-max(run, 0.0) * 10.0) * exp(min(run, 0.0) * 2.4) * (0.10 + 0.9 * mid) * (0.10 + 1.1 * fine) * (0.4 + 0.9 * tongue) * _HSCorona.w * 1.3;
                float on = smoothstep(0.955, 1.010, h - hit.dent); on *= on; float g = (rays * lerp(1.05, 1.45, full) + plasma * lerp(0.75, 1.75, full) + foot * (0.25 + 0.6 * amount) + air) * on * saturate(_HSLevel.w * 8.0) + wave * on;
                float line_, up = Reveal(n, line_), ground = _HSShape.w; float3 p = i.shield; g *= up * smoothstep(ground - 0.02, ground + 0.22, p.y) * smoothstep(1.04 + Room(), 0.98 + Room() * 0.75, h);
                float3 c = DivineColour(0.16 + g * lerp(0.60, 0.62, full) - full * e * 0.42) ; g = lerp(g, (1.0 - exp(-0.85 * g * (0.40 + g * 0.8))) * 1.25 * (0.62 + 0.50 * fine), full); c = lerp(c, PureColour(0.35 + g * 0.6), _HSSurface.w * 0.45);
                c = lerp(c, ForeignColour(hit.foreign, 0.4 + g * 0.4), saturate(hit.alien * 0.9 - hit.pure) * exp(-e * 5.0));
                float scene = SceneDistance(i.positionCS, o, d), here = dot(i.shield - o, d); g *= smoothstep(0.0, 0.30, scene - here);      // soft where the ring meets the ground
                float3 light = c * (g * _HSSurface.z * _HSTime.w * 1.55 * (1.0 + 0.4 * _HSSurface.w)); float alpha = saturate(g * 0.22) * _HSTime.w;
                #if defined(FOG_LINEAR) || defined(FOG_EXP) || defined(FOG_EXP2)
                    float fog = saturate(ComputeFogIntensity(i.fog)); light *= fog; alpha *= fog;
                #endif
                return half4(max(light, 0.0), alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
