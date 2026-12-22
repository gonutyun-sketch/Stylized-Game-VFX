// VOID CANNON - streaks. Every particle is a closed formula of time that runs in the vertex shader:
// no simulation, one draw call per system, any moment can be shown at once.
Shader "DOTMOSS/Void Cannon/Particles"
{
    Properties
    {
        [NoScaleOffset] _VCNoise ("Noise (3D)", 3D) = "gray" {}
        [Enum(Inflow, 0, Motes, 1, Sparks, 2, Embers, 3)] _Kind ("System", Float) = 0
        [HDR] _ColorA ("Core", Color) = (0.74, 0.55, 1.0, 1)
        [HDR] _ColorB ("Glow", Color) = (0.36, 0.05, 1.0, 1)
        [HDR] _HotA ("Overheated Core", Color) = (1.0, 0.62, 0.26, 1)
        [HDR] _HotB ("Overheated Glow", Color) = (1.0, 0.13, 0.015, 1)
        _GainA ("Core Strength", Range(0, 20)) = 7
        _GainB ("Glow Strength", Range(0, 20)) = 5
        _Trail ("Trail Time", Range(0.005, 0.5)) = 0.17
        _Size ("Size", Range(0.1, 4)) = 1
        _Amount ("Amount", Range(0, 1)) = 1
        _MinPixels ("Minimum Width (pixels)", Range(0.5, 3)) = 1.3
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "VoidParticles"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Cull Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "VoidCommon.hlsl"
            #include "VoidShieldState.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _ColorA, _ColorB, _HotA, _HotB;
                float _Kind, _GainA, _GainB, _Trail, _Size, _Amount, _MinPixels;
            CBUFFER_END

            float4 _VPTimes;            // shot, stop, first contact, last contact on the clock of the cannon
            float4 _VPHits[VS_HITS];    // impacts of the power pulses: time, strength
            float4 _VPUp;               // world up in beam space, w: height of the ground below the source (effect units)

            float Hash(float id, float seed)
            {
                uint h = (uint)(int)id * 747796405u + (uint)seed * 2891336453u + 1013904223u;
                h = ((h >> ((h >> 28u) + 4u)) ^ h) * 277803737u;
                h = (h >> 22u) ^ h;
                return (float)(h >> 8u) * (1.0 / 16777216.0);
            }
            float Hash(float id, float seed, float lo, float hi) { return lerp(lo, hi, Hash(id, seed)); }

            struct Life { float pf, ph, key, birth; };

            // particles repeat with their own period; all points of a trail stay on the same life
            Life Cycle(float id, float period, float now, float t)
            {
                Life l;
                float a = (now + 40.0) / period + Hash(id, 2), c = floor(a);
                l.pf = a - c;
                l.ph = max((t + 40.0) / period + Hash(id, 2) - c, 0.0);
                l.key = id + c * 997.0;
                l.birth = now - l.pf * period;
                return l;
            }

            // position (effect units), radius and glow at the time t of a particle seen at the time now
            void Path(float id, float now, float t, out float3 pos, out float rad, out float glow)
            {
                pos = 0.0; rad = 0.0; glow = 0.0;
                if (_Kind < 0.5)
                {
                    // matter that spirals into the source, dense while charging, thin while the beam feeds
                    Life l = Cycle(id, Hash(id, 1, 0.85, 1.60), now, t);
                    float r0 = 0.70 + 0.84 * pow(max(Hash(l.key, 3), 1e-4), 1.35), qd = 1.0 - pow(abs(l.ph), 1.9);
                    float r = 0.20 + (r0 - 0.20) * qd, x = Hash(l.key, 6, -0.6, 0.6) * r0 * qd;
                    float a = Hash(l.key, 4, 0.0, 6.2832) + (0.9 * l.ph + l.ph * l.ph * l.ph) * Hash(l.key, 5, 2.4, 4.2);
                    pos = float3(x, r * cos(a), r * sin(a));
                    float amount = lerp(0.25 + 0.75 * VC_CHARGE, 0.38, saturate(VC_POWER)) * _Amount;
                    float live = saturate((amount - Hash(id, 7)) * 14.0) * ss(0.0, 0.2, VC_CHARGE);
                    float fade = ss(0.0, 0.22, l.pf) * ss(1.0, 0.86, l.pf) * live * ss(1.62, 1.12, sqrt(x * x + r * r));
                    rad = Hash(l.key, 8, 0.0022, 0.0068) * fade;
                    glow = fade * (0.25 + 0.75 * l.pf) * Hash(l.key, 9, 0.35, 1.0);
                }
                else if (_Kind < 1.5)
                {
                    // fast matter dragged along by the beam
                    float len = max(VC_LENGTH - 0.12, 0.5);
                    float per = len / Hash(id, 1, 9.0, 24.0);
                    Life l = Cycle(id, per, now, t);
                    float x = len * l.ph;
                    float rho = 0.36 + 0.75 * pow(max(Hash(l.key, 3), 1e-4), 1.6) + 0.05 * sin(x * 3.0 + l.key);
                    float a = Hash(l.key, 4, 0.0, 6.2832) + x * 0.62 - t * 0.5;
                    pos = float3(x, rho * cos(a), rho * sin(a));
                    float live = step(_VPTimes.x - 0.02, l.birth) * step(l.birth, _VPTimes.y) * step(Hash(id, 7), _Amount);
                    float fade = ss(0.0, 0.14, l.pf) * ss(1.0, 0.90, l.pf) * live;
                    rad = Hash(l.key, 5, 0.0024, 0.0070) * fade;
                    glow = fade * Hash(l.key, 6, 0.20, 1.0);
                }
                else if (_Kind < 2.5)
                {
                    // spray thrown off the surface: a thin constant stream plus a burst for every impact
                    Life l = Cycle(id, Hash(id, 1, 0.50, 1.15), now, t);
                    float age = max(t - l.birth, 0.0), a = Hash(l.key, 3, 0.0, 6.2832);
                    float3 n = VC_SURFACE > 0.5 ? lerp(_VCHit.xyz, float3(-1, 0, 0), VC_SURFACE > 1.5 ? 0.6 : 0.0) : float3(-1, 0, 0);
                    float3 e1 = normalize(cross(n, abs(n.z) < 0.9 ? float3(0, 0, 1) : float3(0, 1, 0))), e2 = cross(n, e1);
                    float3 d = normalize(e1 * cos(a) + e2 * sin(a) + n * Hash(l.key, 4, 0.10, 0.85));
                    pos = float3(VC_LENGTH, 0, 0) + n * 0.10 + d * ((1.0 - exp(age * -1.9)) / 1.9 * Hash(l.key, 5, 2.2, 7.5)) - _VPUp.xyz * (age * age * 2.6);
                    pos += VoidNoise(float3(Hash(l.key, 9) * 8.0, age * 1.7, 0.3), 0.0).rga * (age * 0.23);
                    pos += _VPUp.xyz * max(_VPUp.w + 0.012 - dot(pos, _VPUp.xyz), 0.0);
                    float g = 0.12 + VC_HEAT * VC_HEAT * 0.30;
                    for (int i = 0; i < VS_HITS; i++)
                    {
                        float dt = l.birth - _VPHits[i].x;
                        g += dt > 0.0 ? exp(dt / -0.13) * _VPHits[i].y * 0.85 : 0.0;
                    }
                    g = saturate(g) * step(_VPTimes.z - 0.01, l.birth) * step(l.birth, _VPTimes.w) * _Amount;
                    float fade = ss(0.0, 0.05, l.pf) * ss(1.0, 0.45, l.pf) * step(Hash(l.key, 6), g);
                    fade *= ss(0.35, 0.80, length(pos.yz));         // not out of the middle of the beam
                    rad = Hash(l.key, 7, 0.004, 0.0105) * fade;
                    glow = fade * Hash(l.key, 8, 0.35, 1.0);
                }
                else
                {
                    // glowing specks that rise from an overheated shield
                    Life l = Cycle(id, Hash(id, 1, 1.3, 2.6), now, t);
                    float age = max(t - l.birth, 0.0), a = Hash(l.key, 3, 0.0, 6.2832);
                    float3 up = _VSUp.xyz, e1 = normalize(cross(up, abs(up.z) < 0.9 ? float3(0, 0, 1) : float3(0, 1, 0))), e2 = cross(up, e1);
                    float3 d = normalize(e1 * cos(a) + e2 * sin(a) + up * (Hash(l.key, 4, -0.2, 1.0) * 1.2));
                    float3 start = ShieldWrap(d) * Hash(l.key, 5, 1.02, 1.12);
                    pos = start + up * (age * Hash(l.key, 6, 0.45, 1.35)) + d * (age * 0.22);
                    pos += VoidNoise(start * 0.9 + up * (age * 0.7), 0.0).rga * (age * 0.42);
                    float then = VS_HEAT - _VSUp.w * (now - l.birth);
                    float g = ss(0.18, 0.95, then) * _Amount * step(0.001, VS_PRESENCE);
                    float fade = ss(0.0, 0.12, l.pf) * ss(1.0, 0.45, l.pf) * step(Hash(l.key, 7), g);
                    rad = Hash(l.key, 8, 0.0045, 0.0110) * fade;
                    glow = fade * (0.65 + 0.35 * sin(now * Hash(l.key, 9, 8.0, 21.0) + l.key));
                }
            }

            // how much of a point stays visible behind the black core of beam and source; eye and p in the space of a beam along x
            float Seen(float3 eye, float3 p, float length, float power, float charge)
            {
                float3 d = p - eye;
                float s = -dot(eye.yz, d.yz) / max(dot(d.yz, d.yz), 1e-5), x = eye.x + s * d.x, r = sqrt(dot(eye.yz + s * d.yz, eye.yz + s * d.yz));
                float rc = 0.30 * (0.26 + 0.80 * power);
                float hidden = ss(rc + 0.34, rc, r) * ss(-0.1, 0.4, x) * ss(length + 0.3, length, x) * min(power * 4.0, 1.0);
                s = -dot(eye, d) / max(dot(d, d), 1e-5);
                float rs = 0.05 + 0.31 * charge;
                hidden = max(hidden, ss(rs + 0.05, rs - 0.02, sqrt(dot(eye + s * d, eye + s * d))) );
                return 1.0 - hidden;
            }

            struct Attributes
            {
                float4 positionOS : POSITION;       // particle number, place on the trail 0..1, side -1..1
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 color : TEXCOORD0;           // colour, cover
                float2 edge : TEXCOORD1;            // side, half width in pixels
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vert(Attributes v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                Varyings o = (Varyings)0;
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float id = v.positionOS.x, f = v.positionOS.y, side = v.positionOS.z;
                bool ember = _Kind > 2.5;
                float now = ember ? VS_TIME : VC_TIME, unit = ember ? _VSContact.w : VC_SCALE;
                float3 p, p2;
                float rad, glow, r2, g2, dim0 = 1.0;
                Path(id, now, now - f * _Trail, p, rad, glow);
                Path(id, now, now - (f + 0.06) * _Trail, p2, r2, g2);
                rad *= pow(max(1.0 - f, 1e-4), 0.7) * ss(-0.05, 0.10, f + 0.02) * _Size;
                glow *= 1.0 - f * 0.65;
                o.positionCS = float4(0.0, 0.0, -10.0, 1.0);
                if (glow < 1e-3 || rad < 1e-5) return o;
                float3 posOS = ember ? p : VoidFromBeam(p), prevOS = ember ? p2 : VoidFromBeam(p2);
                float3 w = TransformObjectToWorld(posOS), w2 = TransformObjectToWorld(prevOS);
                float3 view = GetWorldSpaceViewDir(w), along = w - w2, eye = TransformWorldToObject(w + view);
                if (!ember)
                {
                    float3 e = VoidToBeam(eye);
                    dim0 = Seen(e, p, VC_LENGTH, VC_POWER, VC_CHARGE);
                    if (_Kind > 1.5)
                    {
                        float3 c = float3(VC_LENGTH, 0, 0) - e, dir = normalize(p - e);
                        dim0 *= ss(0.40, 0.90, length(c - dir * dot(c, dir)));      // sparks leave the dark centre of the impact free
                    }
                }
                else if (_VSBeamDir.w > 0.01)
                {
                    float3 bx = _VSBeamDir.xyz, by = normalize(cross(bx, abs(bx.y) < 0.9 ? float3(0, 1, 0) : float3(1, 0, 0))), bz = cross(bx, by);
                    float3x3 m = float3x3(bx, by, bz);
                    dim0 = Seen(mul(m, eye - _VSBeamPos.xyz), mul(m, p - _VSBeamPos.xyz), dot(_VSContact.xyz - _VSBeamPos.xyz, bx), _VSBeamDir.w, 1.0);
                }
                float dist = max(dot(view, -GetViewForwardDir()), 0.01);
                float3 across = normalize(cross(along + 1e-6, view));
                float width = rad * unit, minimum = dist * _VCCamera.z * _MinPixels * 0.5;
                float dim = saturate(width / max(minimum, 1e-7)) * dim0;
                width = max(width, minimum) + dist * _VCCamera.z * 0.5;
                w += across * (side * width);
                o.positionCS = TransformWorldToHClip(w);
                float h = 0.0;
                if (_Kind > 1.5) h = ember ? 1.0 : ss(0.10, 0.62, VC_HEAT + (frac(id * 0.618) - 0.5) * 0.35);
                float3 a = lerp(_ColorA.rgb, _HotA.rgb, h) * (glow * glow * _GainA), b = lerp(_ColorB.rgb, _HotB.rgb, h) * (glow * _GainB);
                float fog = ComputeFogFactor(o.positionCS.z);
            #if defined(FOG_LINEAR) || defined(FOG_EXP) || defined(FOG_EXP2)
                dim *= ComputeFogIntensity(fog);
            #endif
                o.color = float4(VoidTone(a + b), VoidCover(VoidFilm(a + b))) * dim;
                o.edge = float2(side, width / (dist * _VCCamera.z));
                return o;
            }

            half4 Frag(Varyings IN) : SV_Target
            {
                return IN.color * saturate((1.0 - abs(IN.edge.x)) * IN.edge.y);
            }
            ENDHLSL
        }
    }
}
