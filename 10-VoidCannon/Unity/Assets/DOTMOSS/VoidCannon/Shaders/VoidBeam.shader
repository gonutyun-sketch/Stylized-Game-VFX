// VOID CANNON - the dark beam: a volume, marched from entry to core. Black centre, flowing membranes, ribbons, filaments.
Shader "DOTMOSS/Void Cannon/Beam"
{
    Properties
    {
        [NoScaleOffset] _VCNoise ("Noise (3D)", 3D) = "gray" {}
        [HDR] _ColorCore ("Core Light", Color) = (0.74, 0.56, 1.0, 1)
        [HDR] _ColorMid ("Inner Glow", Color) = (0.90, 0.045, 0.74, 1)
        [HDR] _ColorEdge ("Outer Glow", Color) = (0.25, 0.030, 1.0, 1)
        _Brightness ("Brightness", Range(0, 4)) = 1
        _CoreRadius ("Core Radius", Range(0.05, 0.6)) = 0.335
        _Plasma ("Membranes", Range(0, 3)) = 1
        _Ribbons ("Ribbons", Range(0, 3)) = 1
        _Filaments ("Filaments", Range(0, 3)) = 1
        _Smoke ("Black Smoke", Range(0, 3)) = 1.5
        _Glow ("Soft Glow", Range(0, 4)) = 0.35
        _StepSize ("Step Size", Range(0.03, 0.3)) = 0.075
        _MaxSteps ("Max Steps", Range(6, 64)) = 40
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "VoidBeam"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            ZTest [_VCZTest]
            Cull [_VCCull]
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "VoidCommon.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _ColorCore, _ColorMid, _ColorEdge;
                float _Brightness, _CoreRadius, _Plasma, _Ribbons, _Filaments, _Smoke, _Glow, _StepSize, _MaxSteps;
            CBUFFER_END

            #define R_HULL 1.35
            #define BEAM_END min(VC_LENGTH + 0.35, VC_HEAD + 0.4)

            VoidHullOut Vert(VoidHullIn v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                // unit cylinder: xy on the circle, z 0 or 1
                float3 p = float3(v.positionOS.xy * R_HULL * 1.02, lerp(-0.6, BEAM_END, v.positionOS.z));
                VoidHullOut o = VoidHull(p);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                return o;
            }

            struct Pt
            {
                float x, rho, limb, env, dc, bulge, n1, n2, n3, ndl, smoke, ang, rh;
                float2 s, ring;
            };

            // la, lb: mip levels of the five noise fields, add: blur for wide steps
            Pt Eval(float3 p, float3 d, float t, float4 la, float lb, float add)
            {
                Pt o;
                float x = p.x;
                float rho = sqrt(dot(p.yz, p.yz) + 1e-6);
                // the whole field winds around the axis while it flows
                float sa, ca;
                sincos(x * 0.62 - t * 3.4, sa, ca);
                float2 q = float2(p.y * ca - p.z * sa, p.y * sa + p.z * ca);
                // 0 where the ray looks straight at the core, 1 where it grazes the silhouette
                float ndv = dot(p.yz, d.yz) / (rho * sqrt(dot(d.yz, d.yz) + 1e-6));
                float limb = 1.0 - ndv * ndv;
                o.limb = limb * limb * limb;
                float4 a = VoidNoise(float3(x * 0.50 - t * 5.2, q * 1.75), la.x + add);
                float n1 = VoidNoise(float3(x * 0.55 - t * 6.5, q * 1.25), la.y + add).r;
                // opening at the source, spear-shaped head, collapsing tail
                float env = ss(-0.05, 0.60, x) * ss(0.0, 1.8, VC_HEAD - x) * max(ss(0.0, 2.2, x - VC_TAIL), VC_RESIDUE);
                env *= VC_SURFACE > 0.5 ? 1.0 : ss(VC_LENGTH, VC_LENGTH * 0.75, x);
                o.env = env = sqrt(env + 1e-5);
                o.bulge = bell(x - VC_PULSE, 0.62) * VC_PAMP;
                float flare = 1.0 + 0.40 * bell(x - 0.15, 0.45) + (VC_SURFACE > 0.5 ? 0.45 * bell(VC_LENGTH - x, 0.50) : 0.0) + o.bulge * 0.70;
                float rc = (_CoreRadius * (0.26 + 0.80 * VC_POWER) * flare * (1.0 + 0.09 * sin(x * 2.1 - t * 19.0)) + n1 * 0.15) * env;
                float dc = rho - rc;
                float dp = max(dc, 0.0);
                float n2 = VoidNoise(float3(x * 0.80 - t * 8.5, q.x * 3.0 + n1 * 0.8, q.y * 3.0), la.z + add).b;
                float n3 = VoidNoise(float3(x * 0.62 - t * 13.0, q.x * 4.7 + n2 * 0.5, q.y * 4.7 + n1), la.w + add).b;
                float n4 = VoidNoise(float3(x * 0.16 - t * 5.0, q * 6.5), lb + add).g;
                o.smoke = (n2 - dp * 0.55 - 0.06) * 5.0;
                o.ndl = max(n4 * 2.05 - 0.62, 0.0) * exp(dp * -4.2) * _Plasma;
                o.ang = atan2(q.y, q.x) + x * 0.55 + t * 1.6 + n1 * 0.55;
                o.rh = rc + 0.15 + n2 * 0.11 + 0.05 * sin(x * 1.7 + t * 5.0);
                o.ring = float2((x - VC_PULSE - 0.10) * 1.14, rho - 0.78 - n1 * 0.10);
                o.x = x; o.rho = rho; o.dc = dc; o.n1 = n1; o.n2 = n2; o.n3 = n3; o.s = a.rg;
                return o;
            }

            #define MIXF(f) (0.5 * (A.f + B.f))

            half4 Frag(VoidHullOut IN) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
                VoidRay r = VoidMakeRay(IN.positionWS, GetNormalizedScreenSpaceUV(IN.positionCS), true);
                float2 h;
                if (VC_POWER < 0.001 || !RayCylinder(r.p, r.d, R_HULL, -0.6, BEAM_END, h)) discard;
                h.x = max(h.x, r.tEye);
                h.y = min(h.y, r.tScene);
                float path = h.y - h.x;
                if (path <= 0.0) discard;
                // even steps through the core and its bright shell, wider ones outside, where there is only soft light
                float across = max(dot(r.d.yz, r.d.yz), 1e-4), close = -dot(r.p.yz, r.d.yz) / across;
                float3 pc = r.p + r.d * close;
                float s0 = _StepSize * VC_STEP, s = s0 / max(sqrt(across), 0.35), b2 = dot(pc.yz, pc.yz);
                float coreR = _CoreRadius * (0.26 + 0.80 * VC_POWER), dense = (coreR + 0.32) * ss(sq(coreR + 0.32), 0.0, b2) / sqrt(across);
                float total = VoidCount(close - h.x, dense / s, s) + VoidCount(h.y - close, dense / s, s) * ss(sq(0.4 * coreR), sq(coreR), b2);
                float over = max(total / _MaxSteps, 1.0);
                s *= over * over;                                                           // looking along the beam
                float inner = dense / s;
                // whole mip levels near the core cost the graphics card half as much as levels in between
                float4 la = float4(0.81, 0.32, 1.58, 2.23);
                float lb = 2.70, lodStep = log2(s0 * (10.0 + 40.0 * s0)), lodEye = VoidBaseLod(h.x - r.tEye), lodOver = 2.0 * log2(over);
                la = max(max(round(lodStep + la), 0.0), lodEye + la);
                lb = max(max(round(lodStep + lb), 0.0), lodEye + lb);
                #define WIDE(k) (lodOver + log2(1.0 + 2.0 * VOID_GROW * max((k) - inner, 0.0)))
                float t = VC_TIME;
                float3 C = 0.0;
                float T = 1.0;
                float at = h.x, first = VoidCount(abs(close - h.x), inner, s), number = h.x < close ? -ceil(first) : floor(first);
                Pt A = Eval(r.p + r.d * at, r.d, t, la, lb, WIDE(first));
                if (A.dc < 0.0 && A.env > 0.05) return VoidOutput(0.0, 0.0, IN.fog);         // the camera is inside the core
                float powerGain = (0.25 + 0.75 * VC_POWER) * min(VC_POWER * 6.0, 1.0);
                float dens = min(VC_POWER * 8.0, 1.0);
                UNITY_LOOP
                for (float i = 0.0; i <= _MaxSteps; i += 1.0)
                {
                    number += 1.0;
                    float k0 = abs(number), next = min(close + sign(number) * VoidPlace(k0, inner, s), h.y);
                    float len = next - at;
                    if (len <= 1e-4) { if (at >= h.y - 1e-3) break; continue; }
                    float3 p = r.p + r.d * next;
                    Pt B = Eval(p, r.d, t, la, lb, WIDE(k0));
                    bool core = B.dc < 0.0 && B.env > 0.05;
                    float cut = 1.0;
                    if (core) { cut = saturate(A.dc / max(A.dc - B.dc, 1e-5)); len *= cut; }
                    // --- averages along the step
                    float limb = MIXF(limb), k = limb * 0.96 + 0.04, front = limb * 0.62 + 0.38;
                    float dcB = core ? 0.0 : B.dc;
                    float dp = max(0.5 * (A.dc + dcB), 0.0), x = MIXF(x), env = MIXF(env), bulge = MIXF(bulge);
                    float n3B = lerp(A.n3, B.n3, cut);
                    float r1 = SegRidge(A.n3, n3B, 4.4);
                    float outside = ss(-0.005, 0.03, dp + 0.012);
                    float body = exp(dp * -6.0) * _Plasma, halo = exp(dp * -2.9) * _Plasma;
                    float edge = SegBell1(A.dc - 0.016, dcB - 0.016, 3086.0);
                    // three ribbons that spiral around the core
                    float dAng = B.ang - A.ang;
                    dAng -= 6.2831853 * round(dAng / 6.2831853);
                    float mid = A.ang + dAng * 0.5;
                    float sector = (floor(mid / 2.0943951) + 0.5) * 2.0943951;
                    float a0 = A.ang - sector, a1 = A.ang + dAng - sector;
                    float2 e0 = float2(A.rho * cos(a0) - A.rh, A.rho * sin(a0)), e1 = float2(B.rho * cos(a1) - B.rh, B.rho * sin(a1));
                    float ribMod = ss(-0.45, 0.20, MIXF(n2) + MIXF(n1) * 0.7) * _Ribbons * ss(0.1, 0.9, x) * front;
                    float2 rib2 = SegBell2(e0, e1, float2(1500.0, 150.0)) * ribMod;
                    float rib = rib2.x, ribG = rib2.y;
                    // free filaments: where two noise fields are zero at once
                    float filM = ss(0.05, 0.22, dp) * ss(1.15, 0.55, MIXF(rho)) * _Filaments * (limb * 0.70 + 0.30);
                    float2 fil2 = SegBell2(A.s, B.s, float2(1300.0, 170.0)) * filM;
                    float fil = fil2.x, filG = fil2.y;
                    // ring that rides on every power pulse
                    float shock = VC_PAMP > 0.01 ? dot(SegBell2(A.ring, B.ring, float2(420.0, 38.0)), float2(16.0, 1.6)) * VC_PAMP * (0.55 + r1) : 0.0;
                    float ndl = MIXF(ndl) * outside, tend = SegSmooth(A.smoke, lerp(A.smoke, B.smoke, cut)) * ss(0.85, 0.12, dp) * _Smoke;
                    float eW = ndl * 6.0 * k + edge * (0.55 + r1) * 14.0 * limb + r1 * body * outside * 3.6 * k + rib * 13.0 + fil * 11.0 + shock;
                    float eM = shock * 0.5 + (r1 * 5.6 + 0.24) * body * outside * k + ndl * 5.0 * k + ribG * 5.5 + filG * 1.6;
                    float eV = (r1 * 2.6 + 0.42) * halo * outside * k + filG * 1.7 + tend * 0.20;
                    float3 col = _ColorCore.rgb * eW + _ColorMid.rgb * eM + _ColorEdge.rgb * eV;
                    float stop = 1.0;
                    if (VC_SURFACE > 0.5 && x > VC_LENGTH - 1.6) stop = ss(-0.02, 0.06, VoidSurface(r.p + r.d * (at + len * 0.5)));
                    float gain = powerGain * (1.0 + bulge * 1.9) * env * stop * ss(R_HULL, R_HULL * 0.45, MIXF(rho));
                    float sig = (tend * 20.0 + saturate(0.5 - dp * 25.0) * 90.0 * step(0.0, 0.02 - dp)) * env * stop * dens;
                    VoidStep(col * gain, sig, len, C, T);
                    if (core)
                    {
                        // veins that crawl over the black surface
                        float vein = saturate(1.0 - abs(n3B) * 12.0);
                        C += _ColorEdge.rgb * float3(2.4, 3.3, 1.0) * (vein * 0.22 * gain * T);
                        T *= 1.0 - stop * dens * saturate(env * 4.0 - 0.2);
                    }
                    if (T < 0.015) break;
                    A = B; at = next;
                }
                // light scattered in front of the black core and around the beam: part of the look, whatever bloom the camera has
                {
                    float3 q = r.p + r.d * clamp(close, h.x, h.y);
                    float x = q.x;
                    b2 = dot(q.yz, q.yz);
                    float env = ss(-0.5, 0.8, x) * ss(-0.2, 1.8, VC_HEAD - x) * max(ss(0.0, 2.2, x - VC_TAIL), VC_RESIDUE) * (VC_SURFACE > 0.5 ? ss(VC_LENGTH + 0.3, VC_LENGTH - 0.5, x) : ss(VC_LENGTH, VC_LENGTH * 0.75, x));
                    float g = (exp(b2 * -2.6) * 0.034 + exp(b2 * -1.1) * 0.022) * ss(R_HULL * R_HULL, 0.35, b2) * lerp(0.10, 1.0, ss(0.01, 0.32, b2));
                    C += (_ColorMid.rgb + _ColorEdge.rgb * 1.1) * (g * _Glow * env * powerGain * (1.0 + 1.5 * bell(x - VC_PULSE, 0.8) * VC_PAMP));
                }
                return VoidOutput(C * _Brightness, T, IN.fog);
            }
            ENDHLSL
        }
    }
}
