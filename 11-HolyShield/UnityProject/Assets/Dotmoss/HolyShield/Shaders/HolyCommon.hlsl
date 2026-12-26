// HOLY SHIELD - Dotmoss. Shared by all shaders of the effect.
// "Shield space": the shield is a unit sphere around the origin, y is up, the ground cuts it at _HSShape.w. Everything is computed there,
// so position, rotation and scale of the object never matter.
#ifndef HOLY_COMMON_INCLUDED
#define HOLY_COMMON_INCLUDED

#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"

TEXTURE3D(_HSNoise); SAMPLER(sampler_HSNoise);
TEXTURE2D(_HSMap0); TEXTURE2D(_HSMap1); TEXTURE2D(_HSMap2); SAMPLER(sampler_linear_clamp);

float4 _HSShape;        // scale xyz (object units per shield unit), w: height of the ground cut in shield space (-1: none)
float4 _HSCenter;       // centre in object units, w: size of the impact map in texels (0: no impact is alive)
float4 _HSTime;         // x: flow clock  y: real clock  z: reveal (0..1)  w: opacity
float4 _HSLevel;        // x: outer  y: middle  z: inner  w: corona
float4 _HSSurface;      // x: plasma density  y: noise strength  z: emission  w: overdrive 0..1
float4 _HSCorona;       // x: size  y: density  z: radius of the radiant wave  w: its strength
float4 _HSRings;        // x: strength  y: gathering 0..1  z: discharges  w: energy 0..1
float4 _HSBase, _HSSecondary, _HSPure;
float4 _HSCamera;       // global. x: 1 = a depth texture is there

#define HS_TAU 6.2831853

// ---- small helpers ---------------------------------------------------------------------------------------------------------------------
float Gauss(float x, float w) { x /= w; return exp(-x * x); }
// A front: rises within a hair's breadth and fades slowly behind it. This is what makes a fold of plasma readable.
float Crest(float n, float at, float sharp, float fall) { return smoothstep(at, at + sharp, n) * exp(-max(n - at - sharp, 0.0) * fall); }
float3 Turn(float3 p, float3 axis, float angle) { float s, c; sincos(angle, s, c); return p * c + cross(axis, p) * s + axis * dot(axis, p) * (1.0 - c); }

// One texture read. x: four octaves  yzw: three independent fields. Mean 0.5, the same spread as the noise of the Blender version.
float4 Noise4(float3 p) { return (SAMPLE_TEXTURE3D_LOD(_HSNoise, sampler_HSNoise, p * 0.25, 0) - 0.5) * 0.4 + 0.5; }
float Noise(float3 p) { return Noise4(p).x; }
float3 Warp(float3 p) { return Noise4(p).yzw - 0.5; }

// ---- colour ----------------------------------------------------------------------------------------------------------------------------
// White only where the energy is dense, champagne gold where it is thin, amber in the shade.
float3 DivineColour(float heat)
{
    heat = saturate(heat);
    float3 deep = _HSSecondary.rgb * float3(0.86, 0.60, 0.42), mid = _HSSecondary.rgb;
    float3 c = lerp(deep, mid, smoothstep(0.0, 0.42, heat));
    return lerp(c, _HSBase.rgb, smoothstep(0.34, 1.0, heat));
}
float3 PureColour(float heat) { heat = saturate(heat); return lerp(_HSPure.rgb * float3(0.90, 0.66, 0.46), lerp(_HSPure.rgb, 1.0, 0.55), heat * heat); }
// The attacker's magic: dark in the shade, its own colour in the body, white only in the core.
float3 ForeignColour(float3 tint, float heat) { heat = saturate(heat); float3 c = lerp(tint * 0.16, tint, smoothstep(0.0, 0.62, heat)); return lerp(c, lerp(tint, 1.0, 0.82), smoothstep(0.62, 1.0, heat)); }

// ---- impact map: what happens in every direction of the shield, octahedral, one border texel -------------------------------------------
float3 OctDirection(float2 p)
{
    // outside of the square lies the neighbour across the edge
    if (abs(p.x) > 1.0) p = float2(sign(p.x) * 2.0 - p.x, -p.y);
    if (abs(p.y) > 1.0) p = float2(-p.x, sign(p.y) * 2.0 - p.y);
    float3 n = float3(p.x, 1.0 - abs(p.x) - abs(p.y), p.y); float t = saturate(-n.y);
    n.x += n.x >= 0.0 ? -t : t; n.z += n.z >= 0.0 ? -t : t; return normalize(n);
}
float2 OctCoordinate(float3 n)
{
    n /= abs(n.x) + abs(n.y) + abs(n.z);
    float2 p = n.y >= 0.0 ? n.xz : (1.0 - abs(n.zx)) * float2(n.x >= 0.0 ? 1.0 : -1.0, n.z >= 0.0 ? 1.0 : -1.0);
    return (p * 0.5 + 0.5) * (1.0 - 2.0 / _HSCenter.w) + 1.0 / _HSCenter.w;
}

struct Answer { float wave, glow, dent, pure; float3 foreign; float soak; float3 shove; float alien; };

Answer ReadAnswer(float3 n)
{
    Answer a = (Answer)0;
    UNITY_BRANCH if (_HSCenter.w > 0.5)
    {
        float2 uv = OctCoordinate(n);
        float4 m0 = SAMPLE_TEXTURE2D_LOD(_HSMap0, sampler_linear_clamp, uv, 0), m1 = SAMPLE_TEXTURE2D_LOD(_HSMap1, sampler_linear_clamp, uv, 0), m2 = SAMPLE_TEXTURE2D_LOD(_HSMap2, sampler_linear_clamp, uv, 0);
        a.wave = m0.x; a.glow = m0.y; a.dent = m0.z; a.pure = m0.w; a.foreign = m1.rgb / max(m2.w, 1e-3); a.soak = m1.w; a.shove = m2.xyz; a.alien = m2.w;
    }
    a.dent += _HSSurface.y * 0.022 * (Noise(n * 1.55 + float3(0, _HSTime.x * 0.16, 0)) - 0.5) * 2.0 - _HSRings.y * 0.045;
    return a;
}
float ReadDent(float3 n) { return ReadAnswer(n).dent; }

// ---- space -----------------------------------------------------------------------------------------------------------------------------
float3 ObjectToShield(float3 p) { return (p - _HSCenter.xyz) / _HSShape.xyz; }
float3 ShieldToObject(float3 p) { return p * _HSShape.xyz + _HSCenter.xyz; }
float3 WorldToShield(float3 p) { return ObjectToShield(mul(UNITY_MATRIX_I_M, float4(p, 1.0)).xyz); }

// The view ray in shield space. Works for orthographic cameras as well.
void ViewRay(float3 p, out float3 origin, out float3 direction)
{
    if (unity_OrthoParams.w > 0.5)
    {
        direction = normalize(mul((float3x3)UNITY_MATRIX_I_M, -UNITY_MATRIX_V[2].xyz) / _HSShape.xyz); origin = p - direction * 20.0;
    }
    else { origin = WorldToShield(GetCameraPositionWS()); direction = normalize(p - origin); }
}

// How far the opaque scene is along the ray, in shield units.
float SceneDistance(float4 positionCS, float3 origin, float3 direction)
{
    if (_HSCamera.x < 0.5) return 1e6;
    float2 uv = positionCS.xy / _ScaledScreenParams.xy; float raw = SampleSceneDepth(uv);
    #if !UNITY_REVERSED_Z
        raw = lerp(UNITY_NEAR_CLIP_VALUE, 1.0, raw);
    #endif
    float3 world = ComputeWorldSpacePosition(uv, raw, UNITY_MATRIX_I_VP); return dot(WorldToShield(world) - origin, direction);
}

// Building up and dissolving: the shield grows from the ground to the crown behind a ragged bright line.
float Reveal(float3 p, out float line_)
{
    float base = max(_HSShape.w, -1.0), high = (p.y - base) / (1.05 - base) + (Noise(p * 2.2 + float3(0, -_HSTime.y * 0.35, 0)) - 0.5) * 0.7, at = _HSTime.z * 1.75 - 0.30;
    line_ = Gauss(high - at, 0.055) * smoothstep(1.0, 0.85, _HSTime.z) * smoothstep(0.0, 0.06, _HSTime.z); return smoothstep(at + 0.02, at - 0.16, high);
}
#endif
