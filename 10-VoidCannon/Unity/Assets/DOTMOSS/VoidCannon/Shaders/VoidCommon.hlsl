// VOID CANNON - shared code of the volume shaders: state written by the components, noise, closed-form integrals over one step.
#ifndef DOTMOSS_VOID_COMMON_INCLUDED
#define DOTMOSS_VOID_COMMON_INCLUDED

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.core/ShaderLibrary/ACES.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"

TEXTURE3D(_VCNoise);
SAMPLER(sampler_VCNoise);

// ---- state of one cannon, written by VoidCannon.cs as a property block. Lengths are effect units: metres at scale 1.
float4 _VCState0;           // charge, power, launch flash, time
float4 _VCState1;           // head, tail, pulse position, pulse strength
float4 _VCState2;           // beam length, residue, world units per effect unit, energy at the contact
float4 _VCState3;           // surface flow, impact flash, seconds since contact, seconds since the beam ran out (negative: still on)
float4 _VCHit;              // beam space: surface normal at the contact, w: surface type (0 none, 1 plane, 2 shield)
float4 _VCShield;           // squareness, mean half size, heat, step length factor (quality)
float4x4 _VCBeamToShield;   // beam space -> shield space with half size 1

// ---- set per camera by VoidCannon.cs
float4 _VCCamera;           // x: depth texture available, z: world size of one pixel at distance 1, w: opaque texture available

float4 _VCTone;             // y: 1 when the camera draws in HDR; x: 0 raw HDR colours, 1 finished colours, 2 finished colours for a camera with Neutral, 3 with ACES tone mapping

#define VC_CHARGE  _VCState0.x
#define VC_POWER   _VCState0.y
#define VC_LAUNCH  _VCState0.z
#define VC_TIME    _VCState0.w
#define VC_HEAD    _VCState1.x
#define VC_TAIL    _VCState1.y
#define VC_PULSE   _VCState1.z
#define VC_PAMP    _VCState1.w
#define VC_LENGTH  _VCState2.x
#define VC_RESIDUE _VCState2.y
#define VC_SCALE   _VCState2.z
#define VC_CONTACT _VCState2.w
#define VC_FLOW    _VCState3.x
#define VC_IMPACT  _VCState3.y
#define VC_AGE     _VCState3.z
#define VC_GONE    _VCState3.w
#define VC_SURFACE _VCHit.w
#define VC_HEAT    _VCShield.z
#define VC_STEP    _VCShield.w

float ss(float a, float b, float x) { x = saturate((x - a) / (b - a)); return x * x * (3.0 - 2.0 * x); }
float sq(float x) { return x * x; }
float bell(float x, float w) { x /= w; return exp(-x * x); }

// Tileable noise, period 8. R, G, A: independent 2-octave fields, B: 3 octaves. Values about -1..1.
// Smaller mip levels lose contrast (measured: 1.02, 1.09, 1.31, 2.1, 5.5 times from level 1 to 5). It is given back here,
// otherwise the bright ridges at the zero crossings would grow wide and the effect would get brighter with fewer steps.
float4 VoidNoise(float3 p, float lod)
{
    lod = max(lod, 0.0);
    return (SAMPLE_TEXTURE3D_LOD(_VCNoise, sampler_VCNoise, p * 0.125, lod) * 2.0 - 1.0) * (1.0 + 0.01 * exp2(1.7 * min(lod, 5.0)));
}

// Mip level when one noise unit spans one effect unit (16 texels per noise unit).
float VoidBaseLod(float eyeDistance) { return log2(max(eyeDistance * _VCCamera.z * 16.0, 1e-4)); }
// The same for a march step: detail finer than two steps would turn into ripples, so it is filtered out.
float VoidStepLod(float eyeDistance, float ds) { return log2(max(max(eyeDistance * _VCCamera.z * 16.0, ds * (10.0 + 40.0 * ds)), 1e-4)); }

// ------------------------------------------------------------------------------------------------------------------------
// Averages over one march step. The fields are taken as linear between two samples and the sharp functions are integrated
// exactly, so thin filaments stay continuous and free of grain with few steps.
float erfFast(float x) { return sign(x) * sqrt(saturate(1.0 - exp(-1.2732395 * x * x))); }
float2 erfFast(float2 x) { return sign(x) * sqrt(saturate(1.0 - exp(-1.2732395 * x * x))); }

// average of exp(-k |a..b|^2) for two sharpness values at once
float2 SegBell2(float2 a, float2 b, float2 k)
{
    float2 d = b - a;
    float dd = max(dot(d, d), 1e-7);
    float t = dot(a, d) / dd;
    float2 s = sqrt(k * dd);
    return exp(-k * max(dot(a, a) - t * t * dd, 0.0)) * (erfFast(s * (1.0 + t)) - erfFast(s * t)) * 0.8862269 / s;
}

float SegBell1(float a, float b, float k)
{
    float d = b - a;
    d = abs(d) < 3e-4 ? 3e-4 : d;
    float s = sqrt(k);
    return (erfFast(s * (a + d)) - erfFast(s * a)) * 0.8862269 / (s * d);
}

// average of max(1 - w |a..b|, 0)^3 : ridges where a noise field crosses zero
float SegRidge(float a, float b, float w)
{
    float d = b - a;
    float2 m = saturate(1.0 - w * abs(float2(a, b)));
    float2 m4 = m * m; m4 *= m4;
    float2 F = sign(float2(a, b)) * (1.0 - m4) / (4.0 * w);
    float c = saturate(1.0 - w * abs(a + b) * 0.5);
    return abs(d) > 2e-3 ? (F.y - F.x) / d : c * c * c;
}

// average of smoothstep(0, 1, u0..u1)
float SegSmooth(float u0, float u1)
{
    float2 u = float2(u0, u1), s = saturate(u);
    float2 F = s * s * s * (1.0 - 0.5 * s) + max(u - 1.0, 0.0);
    float d = u1 - u0, m = saturate(0.5 * (u0 + u1));
    return abs(d) > 0.02 ? (F.y - F.x) / d : m * m * (3.0 - 2.0 * m);
}

// share of the step that lies above zero
float SegPositive(float a, float b) { float2 p = max(float2(a, b), 0.0); return saturate((p.x + p.y) / max(abs(a) + abs(b), 1e-5)); }

// average of exp(-|a..b| / h) : a thin sheet
float SegSheet(float a, float b, float h)
{
    float d = b - a;
    d = abs(d) < 1e-4 ? 1e-4 : d;
    float F1 = sign(a + d) * (1.0 - exp(-abs(a + d) / h));
    float F0 = sign(a) * (1.0 - exp(-abs(a) / h));
    return (F1 - F0) * h / d;
}

// average of exp(-x / h) above a surface at 0, nothing below it
float SegAbove(float a, float b, float h)
{
    float d = b - a;
    d = abs(d) < 1e-4 ? 1e-4 : d;
    return (exp(-max(a, 0.0) / h) - exp(-max(a + d, 0.0) / h)) * h / d;
}

// ------------------------------------------------------------------------------------------------------------------------
struct VoidRay
{
    float3 p;           // a point on the ray, effect units
    float3 d;           // direction, normalised
    float tEye;         // camera position on the ray, relative to p
    float tScene;       // first opaque surface on the ray
};

// Beam space has +x along the beam (object z), +z up (object y).
float3 VoidToBeam(float3 v) { return float3(v.z, -v.x, v.y); }
float3 VoidFromBeam(float3 e) { return float3(-e.y, e.z, e.x); }

VoidRay VoidMakeRay(float3 positionWS, float2 screenUV, bool beamSpace)
{
    VoidRay r;
    float3 dWS = -GetWorldSpaceNormalizeViewDir(positionWS);
    r.p = TransformWorldToObject(positionWS);
    r.d = normalize(TransformWorldToObjectDir(dWS, false));
    if (beamSpace) { r.p = VoidToBeam(r.p); r.d = VoidToBeam(r.d); }
    float inv = 1.0 / VC_SCALE;
    r.tEye = unity_OrthoParams.w > 0.5 ? -1e4 : -distance(positionWS, _WorldSpaceCameraPos) * inv;
    r.tScene = 1e4;
    if (_VCCamera.x > 0.5)
    {
        float raw = SampleSceneDepth(screenUV);
        float3 s = ComputeWorldSpacePosition(screenUV, raw, UNITY_MATRIX_I_VP);
        r.tScene = dot(s - positionWS, dWS) * inv;
    }
    return r;
}

// entry and exit of a ray through a capped cylinder along x
bool RayCylinder(float3 p, float3 d, float radius, float x0, float x1, out float2 t)
{
    float a = max(dot(d.yz, d.yz), 1e-6);
    float b = dot(p.yz, d.yz);
    float c = dot(p.yz, p.yz) - radius * radius;
    float q = b * b - a * c;
    float r = sqrt(max(q, 0.0));
    float inv = 1.0 / (abs(d.x) < 1e-5 ? 1e-5 : d.x);
    float2 e = (float2(x0, x1) - p.x) * inv;
    t = float2(max((-b - r) / a, min(e.x, e.y)), min((r - b) / a, max(e.x, e.y)));
    return q > 0.0 && t.y > t.x;
}

bool RayBall(float3 p, float3 d, float radius, out float2 t)
{
    float b = dot(p, d);
    float q = b * b - dot(p, p) + radius * radius;
    float r = sqrt(max(q, 0.0));
    t = float2(-b - r, r - b);
    return q > 0.0;
}

// Places of the samples on a ray, counted from its closest point to the axis: "inner" even steps of length s on both sides, then wider
// and wider ones. All of it changes smoothly from pixel to pixel, so no contour lines appear.
#define VOID_GROW 0.2
float VoidPlace(float k, float inner, float s) { float j = max(k - inner, 0.0); return s * (min(k, inner) + j * (1.0 + VOID_GROW * j)); }
float VoidCount(float x, float inner, float s) { x = max(x, 0.0) / s; return min(x, inner) + (sqrt(1.0 + 4.0 * VOID_GROW * max(x - inner, 0.0)) - 1.0) / (2.0 * VOID_GROW); }

// beam space: distance to the surface the beam hits; far away when there is none
float VoidSurface(float3 p)
{
    if (VC_SURFACE > 1.5)
    {
        float3 a = abs(mul(_VCBeamToShield, float4(p, 1.0)).xyz) + 1e-4;
        float k = _VCShield.x;
        a = pow(a, k);
        return (pow(a.x + a.y + a.z, 1.0 / k) - 1.0) * _VCShield.y;
    }
    return VC_SURFACE > 0.5 ? dot(p - float3(VC_LENGTH, 0, 0), _VCHit.xyz) : 1e3;
}

// one front-to-back step with exact absorption over the segment
void VoidStep(float3 emission, float density, float ds, inout float3 C, inout float T)
{
    float x = density * ds;
    float tr = exp(-x);
    C += emission * (T * (x > 1e-3 ? (1.0 - tr) / density : ds));
    T *= tr;
}

// ------------------------------------------------------------------------------------------------------------------------
// Per-channel tone mapping bends bright violet to white and orange to yellow. The effect therefore finishes its colours
// itself, with a curve that keeps the hue (Khronos PBR Neutral), and hands the camera the value that ends up as this colour.
float3 VoidFilm(float3 c)
{
    float lo = min(c.r, min(c.g, c.b));
    c -= lo < 0.08 ? lo - 6.25 * lo * lo : 0.04;
    float peak = max(c.r, max(c.g, c.b));
    if (peak < 0.76) return c;
    float top = 1.0 - 0.0576 / (peak - 0.52);
    return lerp(c * (top / peak), top, 1.0 - 1.0 / (0.15 * (peak - top) + 1.0));
}

float3 VoidRoot(float3 a, float3 b, float3 c) { return max(sqrt(max(b * b - 4.0 * a * c, 0.0)) - b, 0.0) / (2.0 * a); }

float3 VoidUntone(float3 c)
{
    if (_VCTone.x > 2.5)
    {
        // inverse of URP's ACES approximation
        const float3 luma = float3(0.27223, 0.67408, 0.05369);
        c = mul(sRGB_2_AP1, c);
        c = clamp(lerp(dot(c, luma).xxx, c, 1.0 / 0.93), 0.0, 0.90);
        c = VoidRoot(1.0 - 0.983729 * c, 0.0245786 - 0.432951 * c, -0.000090537 - 0.238081 * c);
        c = max(mul(AP1_2_sRGB, lerp(dot(c, luma).xxx, c, 1.0 / 0.96)), 0.0);
    }
    else if (_VCTone.x > 1.5)
    {
        // inverse of URP's Neutral curve
        c = min(c, 0.95) * 0.761391 + 0.0666667;
        c = VoidRoot(0.2 - 0.2 * c, 0.0696 - 0.29 * c, 0.00544 - 0.0816 * c) * 0.761391;
    }
    return c;
}

float3 VoidTone(float3 c)
{
    c = max(c, 0.0);
    return _VCTone.x < 0.5 ? min(c, 60.0) : VoidUntone(VoidFilm(c));
}

// Finished colours of overlapping parts would add up to white. What is already bright therefore covers what lies behind it.
float VoidCover(float3 finished) { return _VCTone.x < 0.5 ? 0.0 : 0.95 * ss(0.20, 0.95, max(finished.r, max(finished.g, finished.b))); }

half4 VoidOutput(float3 C, float T, float fog)
{
    C = max(C, 0.0);
    T = saturate(T * 1.03 - 0.03);          // what is almost opaque is opaque: bright things must not shine through the black
    if (_VCTone.x > 0.5)
    {
        C = VoidFilm(C);
        T *= 1.0 - VoidCover(C);
        C = VoidUntone(C);
    }
    else C = min(C, 60.0);
#if defined(FOG_LINEAR) || defined(FOG_EXP) || defined(FOG_EXP2)
    float f = ComputeFogIntensity(fog);
    return half4(C * f, (1.0 - T) * f);
#else
    return half4(C, 1.0 - T);
#endif
}

struct VoidHullIn
{
    float4 positionOS : POSITION;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};

struct VoidHullOut
{
    float4 positionCS : SV_POSITION;
    float3 positionWS : TEXCOORD0;
    float fog : TEXCOORD1;
    UNITY_VERTEX_OUTPUT_STEREO
};

VoidHullOut VoidHull(float3 positionOS)
{
    VoidHullOut o = (VoidHullOut)0;
    o.positionWS = TransformObjectToWorld(positionOS);
    o.positionCS = TransformWorldToHClip(o.positionWS);
    o.fog = ComputeFogFactor(o.positionCS.z);
    return o;
}
#endif
