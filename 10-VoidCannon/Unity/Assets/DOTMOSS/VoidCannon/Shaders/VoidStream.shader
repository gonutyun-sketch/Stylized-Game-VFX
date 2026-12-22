// VOID CANNON - energy that breaks on a surface and streams over it. Works on shields and on plain walls or floors.
Shader "DOTMOSS/Void Cannon/Stream"
{
    Properties
    {
        [NoScaleOffset] _VCNoise ("Noise (3D)", 3D) = "gray" {}
        [HDR] _ColorCore ("Core Light", Color) = (0.74, 0.56, 1.0, 1)
        [HDR] _ColorMid ("Inner Glow", Color) = (0.90, 0.045, 0.74, 1)
        [HDR] _ColorEdge ("Outer Glow", Color) = (0.25, 0.030, 1.0, 1)
        [HDR] _HotCore ("Overheated Core", Color) = (1.0, 0.42, 0.09, 1)
        [HDR] _HotMid ("Overheated Glow", Color) = (1.0, 0.15, 0.02, 1)
        _Brightness ("Brightness", Range(0, 4)) = 1
        _Smoke ("Black Smoke", Range(0, 3)) = 1
        _Wisps ("Loose Wisps", Range(0, 2)) = 1
        _Glow ("Contact Glow", Range(0, 4)) = 0.6
        _Clear ("Keep Object Visible", Range(0, 1)) = 0.72
        _StepSize ("Step Size", Range(0.03, 0.3)) = 0.065
        _MaxSteps ("Max Steps", Range(6, 64)) = 42
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "VoidStream"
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
                half4 _ColorCore, _ColorMid, _ColorEdge, _HotCore, _HotMid;
                float _Brightness, _Smoke, _Wisps, _Glow, _Clear, _StepSize, _MaxSteps;
            CBUFFER_END

            // object space of this renderer: axes of the surface, centre of the shield or contact on a wall, effect units
            float4 _VCStreamHit;        // contact point
            float4 _VCStreamHull;       // centre and radius of the hull
            float4 _VCStreamN;          // direction back along the beam, projected basis below
            float4 _VCStreamE;          // tangent
            float4 _VCStreamHalf;       // half size of the shield

            VoidHullOut Vert(VoidHullIn v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                VoidHullOut o = VoidHull(_VCStreamHull.xyz + v.positionOS.xyz * _VCStreamHull.w * 1.03);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                return o;
            }

            struct Pt { float h, s, th, n1, n2, n3; };

            float SurfaceH(float3 p)
            {
                if (VC_SURFACE < 1.5) return p.y;
                float k = _VCShield.x;
                float3 a = pow(abs(p / _VCStreamHalf.xyz) + 1e-4, k);
                return (pow(a.x + a.y + a.z, 1.0 / k) - 1.0) * _VCShield.y;
            }

            Pt Eval(float3 p, float3 e2, float t, float lod)
            {
                Pt o;
                float h = SurfaceH(p);
                float3 rel = p - _VCStreamHit.xyz;
                float s = length(rel);
                float2 c = float2(dot(rel, _VCStreamE.xyz), dot(rel, e2));
                float w = sqrt(dot(c, c) + 0.03);
                c /= w;
                // streaks: the direction around the contact axis is stable, distance runs outwards
                float fl = s * 0.95 - t * 4.6;
                float n1 = VoidNoise(float3(c.x * 1.6 + h * 0.6, c.y * 1.6, fl * 0.75), lod + log2(1.6 / w)).r;
                float4 n2 = VoidNoise(float3(c.x * 3.9 + n1 * 1.1, c.y * 3.9 + h * 1.6, fl * 0.95), lod + log2(3.9 / w));
                o.h = h; o.s = s; o.n1 = n1; o.n2 = n2.b; o.n3 = n2.g;
                o.th = 0.040 + 0.062 * s;
                return o;
            }

            // Where the ray enters and leaves the shield, or twice the point where it passes closest. The samples are laid out
            // from there, dense at the surface and wider away from it, so neighbouring pixels sample alike and show no contour lines.
            float2 Through(float3 p, float3 d, float2 range)
            {
                if (VC_SURFACE < 1.5)
                {
                    float plane = -p.y / (abs(d.y) < 1e-4 ? 1e-4 : d.y), near = dot(_VCStreamHit.xyz - p, d);
                    return clamp(plane > range.x && plane < range.y ? plane : near, range.x, range.y);
                }
                float k = _VCShield.x;
                float3 u0 = p / _VCStreamHalf.xyz, v = d / _VCStreamHalf.xyz, u, w;
                float lo = range.x, hi = range.y, t = clamp(-dot(u0, v) / dot(v, v), lo, hi), t0 = t, hold = 0.06 * dot(v, v);
                // above a flat side many points are equally close: a weak pull to the middle keeps the choice steady
                for (int i = 0; i < 9; i++)
                {
                    u = u0 + v * t;
                    w = pow(abs(u) + 1e-4, k - 2.0);
                    float g = dot(w * u, v) + hold * (t - t0), n = t - g / ((k - 1.0) * dot(w, v * v) + hold);
                    if (g > 0.0) hi = t; else lo = t;
                    t = n > lo && n < hi ? n : 0.5 * (lo + hi);
                }
                u = u0 + v * t;
                if (dot(pow(abs(u) + 1e-4, k), 1.0) >= 1.0) return t;
                float2 e = range;
                for (int j = 0; j < 8; j++)
                {
                    float3 a = u0 + v * e.x, b = u0 + v * e.y, wa = pow(abs(a) + 1e-4, k - 2.0), wb = pow(abs(b) + 1e-4, k - 2.0);
                    float na = pow(max(dot(wa * a, a), 1e-6), 1.0 / k), nb = pow(max(dot(wb * b, b), 1e-6), 1.0 / k);
                    e.x = min(e.x - (na - 1.0) * pow(na, k - 1.0) / min(dot(wa * a, v), -1e-3), t);
                    e.y = max(e.y - (nb - 1.0) * pow(nb, k - 1.0) / max(dot(wb * b, v), 1e-3), t);
                }
                return e;
            }

            #define GROW 0.16
            float Place(float k, float s) { return s * k * (1.0 + GROW * k); }
            float Count(float x, float s) { return (sqrt(1.0 + 4.0 * GROW * max(x, 0.0) / s) - 1.0) / (2.0 * GROW); }

            #define MIXF(f) (0.5 * (A.f + B.f))

            half4 Frag(VoidHullOut IN) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
                VoidRay r = VoidMakeRay(IN.positionWS, GetNormalizedScreenSpaceUV(IN.positionCS), false);
                float2 h;
                float R = _VCStreamHull.w;
                if (VC_FLOW < 0.001 || !RayBall(r.p - _VCStreamHull.xyz, r.d, R, h)) discard;
                float2 surface = Through(r.p, r.d, h);
                h.x = max(h.x, r.tEye);
                h.y = min(h.y, r.tScene + 0.02);
                if (h.y <= h.x) discard;
                float t = VC_TIME, pw = VC_FLOW;
                float3 e2 = cross(_VCStreamN.xyz, _VCStreamE.xyz);
                float eyeAt = h.x - r.tEye;
                float push = 1.0 + VC_IMPACT * 0.8;
                float hotc = saturate(VC_HEAT * 1.1), beamOn = min(VC_CONTACT * 3.0, 1.0);
                float3 hotW = lerp(_ColorCore.rgb * float3(1.24, 1.32, 1.0), _HotCore.rgb * float3(1.0, 1.1, 1.1), hotc);
                float3 hotM = lerp(float3(0.80, 0.07, 1.0) * dot(_ColorMid.rgb, 0.6), _HotMid.rgb * float3(1.0, 1.43, 1.1), hotc);
                float rBoss = 0.10 * pw;
                float3 C = 0.0;
                float T = 1.0, at = h.x, smin = _StepSize * VC_STEP, number = -ceil(Count(surface.x - at, smin));
                if (at >= surface.x) { at = max(at, surface.y); number = floor(Count(at - surface.y, smin)); }
                Pt A = Eval(r.p + r.d * at, e2, t, VoidStepLod(eyeAt, smin));
                UNITY_LOOP
                for (float i = 0.0; i < _MaxSteps; i += 1.0)
                {
                    number += 1.0;
                    if (number == 1.0 && surface.y > surface.x + 1e-3)
                    {
                        // nothing flows inside: go on where the ray leaves the shield
                        at = surface.y;
                        if (at >= h.y) break;
                        A = Eval(r.p + r.d * at, e2, t, VoidStepLod(eyeAt, smin));
                    }
                    float next = min(number < 0.5 ? surface.x - Place(-number, smin) : surface.y + Place(number, smin), h.y), len = next - at;
                    if (len <= 1e-4) { if (at >= h.y - 1e-3) break; continue; }
                    float3 p = r.p + r.d * next;
                    Pt B = Eval(p, e2, t, VoidStepLod(eyeAt, len));
                    float s = MIXF(s), n1 = MIXF(n1), hp = max(MIXF(h), 0.0);
                    float env = ss(0.0, 0.7, VC_AGE * 7.5 - s) * (VC_GONE > 0.0 ? ss(0.0, 0.9, s - VC_GONE * 3.4) : 1.0);
                    float th = max(MIXF(th) * (1.0 + n1 * 1.1), 0.01);
                    float rg = SegRidge(A.n2, B.n2, 5.2);
                    float lay = SegAbove(A.h, B.h, th);
                    float wisp = SegAbove(A.h, B.h, th * 3.3) * ss(0.05, 0.40, n1 + 0.12) * _Wisps;
                    float hot = exp(s * -1.10);
                    float fade = 0.55 * exp(s * -0.42) * ss(3.6, 2.0, s) * ss(R, R * 0.70, length(p - _VCStreamHull.xyz));
                    float eW = rg * lay * (hot * 16.0 + fade * 1.5);
                    float eM = (rg * 10.0 + 0.20) * lay * fade * (0.30 + hot) + rg * wisp * fade * 1.1;
                    float eV = (rg * 4.5 + 0.12) * lay * fade + (rg * 2.2 + 0.03) * wisp * fade;
                    float red = saturate(VC_HEAT * 1.35) * exp(hp * -3.5);
                    float3 col = lerp(_ColorCore.rgb, _HotCore.rgb, red) * (eW * (1.0 - red * 0.35))
                               + lerp(_ColorMid.rgb, _HotMid.rgb, red) * eM + _ColorEdge.rgb * (eV * (1.0 - red * 0.8));
                    // black smoke riding on the stream, dense black boss under the beam, burning rim around it
                    float hh = hp / th, above = SegPositive(A.h - 0.03, B.h - 0.03);
                    float thin = max(hh - 1.5, 0.0) * 0.05 + 0.12;
                    float dark = SegSmooth((A.n3 - thin) / 0.24, (B.n3 - thin) / 0.24) * ss(3.2, 0.4, s) * above * ss(8.0, 1.5, hh) * _Smoke;
                    float rc = 0.50 + 0.15 * pw + n1 * 0.12;
                    float corona = SegBell1(A.s - rc, B.s - rc, 82.6) * SegAbove(A.h, B.h, 0.10);
                    float flare = exp(max(s - rc, 0.0) * -3.6) * SegAbove(A.h, B.h, 0.20) * ss(rc - 0.10, rc + 0.06, s);
                    col += hotW * (corona * (0.20 + rg * 2.4) * (22.0 - 8.0 * hotc) * beamOn) + hotM * (flare * (0.35 + rg * 1.8) * 6.0 * beamOn);
                    float boss = SegSmooth((0.42 + rBoss - A.s) / 0.2, (0.42 + rBoss - B.s) / 0.2) * SegPositive(A.h - 0.015, B.h - 0.015);
                    float clr = 1.0;
                    if (VC_SURFACE > 1.5)
                    {
                        float3 g = p / _VCStreamHalf.xyz;
                        float facing = -dot(normalize(g * abs(g) * abs(g) + 1e-5), r.d);
                        clr = 1.0 - ss(0.10, 0.60, facing) * ss(0.55, 1.25, s) * _Clear;
                    }
                    VoidStep(col * (pw * push * env * clr), (dark * 5.0 * clr + boss * 26.0 * beamOn) * env * min(pw * 4.0, 1.0), len, C, T);
                    if (T < 0.015) break;
                    A = B; at = next;
                }
                // glare of the contact over everything around it
                {
                    float3 q = r.p - _VCStreamHit.xyz;
                    q += r.d * clamp(-dot(q, r.d), h.x, h.y);
                    float3 c2 = r.p + r.d * clamp(-dot(r.p - _VCStreamHull.xyz, r.d), h.x, h.y) - _VCStreamHull.xyz;
                    float b2 = dot(q, q), g = (exp(b2 * -2.4) * 0.17 + exp(b2 * -0.62) * 0.075) * ss(R * R, R * R * 0.45, dot(c2, c2));
                    C += (hotW * (0.45 + 0.55 * hotc) + hotM * 0.6) * (g * _Glow * pw * push * beamOn);
                }
                return VoidOutput(C * _Brightness, T, IN.fog);
            }
            ENDHLSL
        }
    }
}
