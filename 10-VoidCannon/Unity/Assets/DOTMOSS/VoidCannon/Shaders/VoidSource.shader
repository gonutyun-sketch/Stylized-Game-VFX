// VOID CANNON - the source: a black sun with photon ring, matter winding into it, precessing broken rings.
Shader "DOTMOSS/Void Cannon/Source"
{
    Properties
    {
        [NoScaleOffset] _VCNoise ("Noise (3D)", 3D) = "gray" {}
        [HDR] _ColorCore ("Core Light", Color) = (0.74, 0.56, 1.0, 1)
        [HDR] _ColorMid ("Inner Glow", Color) = (0.90, 0.045, 0.74, 1)
        [HDR] _ColorEdge ("Outer Glow", Color) = (0.25, 0.030, 1.0, 1)
        _Brightness ("Brightness", Range(0, 4)) = 1
        _Vortex ("Vortex", Range(0, 3)) = 1
        _Rings ("Rings", Range(0, 3)) = 1
        _Smoke ("Black Smoke", Range(0, 3)) = 1
        _Glow ("Soft Glow", Range(0, 4)) = 0.35
        _RingAxis ("Ring Axis (beam space)", Vector) = (0.883, -0.419, 0.211, 0)
        _StepSize ("Step Size", Range(0.04, 0.4)) = 0.11
        _MaxSteps ("Max Steps", Range(6, 64)) = 32
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "VoidSource"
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
                float4 _RingAxis;
                float _Brightness, _Vortex, _Rings, _Smoke, _Glow, _StepSize, _MaxSteps;
            CBUFFER_END

            #define R_SRC 1.5

            VoidHullOut Vert(VoidHullIn v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                VoidHullOut o = VoidHull(v.positionOS.xyz * R_SRC * 1.03);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                return o;
            }

            struct Pt
            {
                float r, dc, limb, sheet, rho, n1, n2, n3;
                float2 g0, g1, g2, g3, g4;
                float3 brk;
            };

            struct Setup
            {
                float3 b0, b1, b2, radius;      // axes and radii of the precessing rings
                float2 fall, fallGain;          // rings that keep collapsing into the sun
            };

            float2 RingPlane(float3 p, float r2, float3 axis, float radius)
            {
                float h = dot(p, axis);
                return float2(sqrt(max(r2 - h * h, 1e-5)) - radius, h);
            }

            Pt Eval(float3 p, float3 d, float t, float lod, float whole, Setup S)
            {
                Pt o;
                float ch = VC_CHARGE;
                float r2 = dot(p, p);
                float r = sqrt(r2 + 1e-6);
                float rho = sqrt(dot(p.yz, p.yz) + 1e-5);
                float4 nb = VoidNoise(p * 1.9 + float3(t * 1.3, 4.1, 1.7), whole);
                float ndv = dot(p, d) / r;
                float limb = 1.0 - ndv * ndv;
                // log-spiral coordinates turn plain noise into matter that winds inwards
                float lr = log(r + 0.03), lz = lod - log2(r + 0.05);
                float sa, ca;
                sincos(t * 2.4 + 2.5 * lr, sa, ca);
                float3 dir = float3(p.x, p.y * ca - p.z * sa, p.y * sa + p.z * ca) / r;
                float4 na = VoidNoise(float3(dir.x * 1.7 + lr * 1.7 + t * 1.8, dir.yz * 1.7), lz + 0.77);
                float n1 = na.r;
                float n2 = VoidNoise(float3(dir.x * 3.6 + lr * 2.6 + t * 3.0, dir.yz * 3.6) + n1 * 0.5, lz + 1.85).b;
                o.r = r; o.rho = rho; o.n1 = n1; o.n2 = n2; o.n3 = na.g;
                o.limb = limb * limb * limb;
                o.dc = r - ((0.05 + 0.31 * ch) * (1.0 + VC_LAUNCH * 0.14) + nb.b * 0.04 * ch);
                o.sheet = p.x + n1 * 0.10;
                float w = n1 * 0.05;
                o.g0 = RingPlane(p, r2, S.b0, S.radius.x + w);
                o.g1 = RingPlane(p, r2, S.b1, S.radius.y + w);
                o.g2 = RingPlane(p, r2, S.b2, S.radius.z + w);
                o.g3 = float2(rho - S.fall.x - n1 * 0.10, p.x);
                o.g4 = float2(rho - S.fall.y - n1 * 0.10, p.x);
                o.brk = smoothstep(-0.24, 0.20, nb.rga);
                return o;
            }

            float Glow(float2 a, float2 b, float2 k, float2 gain) { return dot(SegBell2(a, b, k), gain); }

            #define MIXF(f) (0.5 * (A.f + B.f))

            half4 Frag(VoidHullOut IN) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
                float ch = VC_CHARGE, t = VC_TIME;
                VoidRay r = VoidMakeRay(IN.positionWS, GetNormalizedScreenSpaceUV(IN.positionCS), true);
                float2 h;
                if (ch < 0.0005 || !RayBall(r.p, r.d, R_SRC, h)) discard;
                h.x = max(h.x, r.tEye);
                h.y = min(h.y, r.tScene);
                float path = h.y - h.x;
                if (path <= 0.0) discard;

                Setup S;
                float3 axis = normalize(_RingAxis.xyz);
                float3 a1 = normalize(cross(axis, float3(0, 0, 1))), a2 = cross(axis, a1);
                float3 w = t * float3(2.3, -1.5, 1.05) + float3(0.0, 2.1, 4.0), cw = cos(w), sw = sin(w), tilt = float3(0.30, -0.44, 0.52);
                S.b0 = normalize(axis + (a1 * cw.x + a2 * sw.x) * tilt.x);
                S.b1 = normalize(axis + (a1 * cw.y + a2 * sw.y) * tilt.y);
                S.b2 = normalize(axis + (a1 * cw.z + a2 * sw.z) * tilt.z);
                S.radius = float3(0.66, 0.90, 1.14) * (1.22 - 0.22 * ch) * (1.0 - 0.20 * min(VC_LAUNCH, 2.0));
                float2 q = frac(t * 0.95 + float2(0.0, 0.5));
                S.fall = 1.45 - 1.12 * q * sqrt(q);
                S.fallGain = sin(q * 3.14159) * (1.0 - min(VC_POWER, 1.0) * 0.7);

                // even steps through the sun and the disc close to it, wider ones outside
                float close = -dot(r.p, r.d), b2 = dot(r.p + r.d * close, r.p + r.d * close), s = _StepSize * VC_STEP;
                float inner = 0.62 * ss(sq(0.62), 0.0, b2) / s;
                float lod = VoidStepLod(h.x - r.tEye, s), whole = max(max(round(log2(s * (10.0 + 40.0 * s)) + 0.93), 0.0), VoidBaseLod(h.x - r.tEye) + 0.93);
                #define WIDE(k) log2(1.0 + 2.0 * VOID_GROW * max((k) - inner, 0.0))
                float3 C = 0.0;
                float T = 1.0, at = h.x, first = VoidCount(abs(close - h.x), inner, s), number = h.x < close ? -ceil(first) : floor(first);
                float gain = 1.0 + VC_LAUNCH * 0.8;
                float2 rk = float2(1500.0, 110.0), rg2 = float2(15.2, 1.7);      // ring: sharpness of core and glow, their strength
                float ringGain = ch * (0.5 + 0.5 * ch) * _Rings;
                Pt A = Eval(r.p + r.d * at, r.d, t, lod + WIDE(first), whole + WIDE(first), S);
                if (A.dc < 0.0) return VoidOutput(0.0, 0.0, IN.fog);
                UNITY_LOOP
                for (float i = 0.0; i <= _MaxSteps; i += 1.0)
                {
                    number += 1.0;
                    float k0 = abs(number), blur = WIDE(k0), next = min(close + sign(number) * VoidPlace(k0, inner, s), h.y), len = next - at;
                    if (len <= 1e-4) { if (at >= h.y - 1e-3) break; continue; }
                    Pt B = Eval(r.p + r.d * next, r.d, t, lod + blur, whole + blur, S);
                    bool core = B.dc < 0.0;
                    if (core) len *= saturate(A.dc / max(A.dc - B.dc, 1e-5));
                    float dcB = max(B.dc, 0.0), dp = 0.5 * (A.dc + dcB), rho = MIXF(rho), limb = MIXF(limb), n1 = MIXF(n1);
                    float outer = ss(-0.01, 0.03, dp + 0.01);
                    float ring = SegBell1(A.dc - 0.016, dcB - 0.016, 4444.0) * limb * 15.0;
                    float rg = SegRidge(A.n2, B.n2, 4.6) * _Vortex;
                    float disc = SegSheet(A.sheet, B.sheet, 0.040 + rho * 0.13) * exp((rho - 0.3) * -2.5) * outer * (limb * 0.95 + 0.05);
                    float veil = exp(dp * -3.4) * outer * (limb * 0.97 + 0.03);
                    float3 brk = MIXF(brk);
                    float eR = Glow(A.g0, B.g0, rk, rg2) * brk.x
                             + Glow(A.g1, B.g1, rk, rg2) * brk.y
                             + Glow(A.g2, B.g2, rk, rg2) * brk.z;
                    float fb = ss(-0.25, 0.20, n1);
                    eR += (Glow(A.g3, B.g3, float2(1500.0, 110.0), float2(9.0, 1.0)) * S.fallGain.x
                         + Glow(A.g4, B.g4, float2(1500.0, 110.0), float2(9.0, 1.0)) * S.fallGain.y) * fb;
                    eR *= ringGain;
                    float smoke = ss(0.10, 0.34, MIXF(n3) - dp * 0.25) * ss(1.1, 0.15, dp) * outer * _Smoke;
                    float eW = ring + rg * disc * 7.0 + rg * veil * 1.6;
                    float eM = (rg * 6.0 + 0.22) * disc + rg * veil * 3.2 + bell(dp - 0.03, 0.05) * 1.6 * limb;
                    float eV = veil * (0.18 + rg * 3.0) + disc * (0.9 + rg * 4.5);
                    float3 col = _ColorCore.rgb * (eW * ch + eR * 0.72) + _ColorMid.rgb * (eM * ch + eR * 0.35) + _ColorEdge.rgb * (eV * ch + eR * 0.9);
                    float k = ss(R_SRC, R_SRC * 0.62, MIXF(r)) * ss(0.0, 0.05, ch);
                    VoidStep(col * (k * gain), smoke * 9.0 * ch * k, len, C, T);
                    if (core) { T *= 1.0 - ss(0.0, 0.05, ch); break; }
                    if (T < 0.015) break;
                    A = B; at = next;
                }
                float3 near = r.p + r.d * clamp(close, h.x, h.y);
                b2 = dot(near, near);
                C += (_ColorMid.rgb * 0.7 + _ColorEdge.rgb * 1.3) * ((exp(b2 * -3.2) * 0.030 + exp(b2 * -1.0) * 0.026) * ss(R_SRC * R_SRC, 0.5, b2) * lerp(0.15, 1.0, ss(0.02, 0.35, b2)) * _Glow * ch * ch * gain);
                return VoidOutput(C * _Brightness, T, IN.fog);
            }
            ENDHLSL
        }
    }
}
