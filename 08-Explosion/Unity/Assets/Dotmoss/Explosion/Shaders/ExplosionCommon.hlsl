// Explosion - shared helpers. Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
#ifndef DOTMOSS_EXPLOSION_COMMON
#define DOTMOSS_EXPLOSION_COMMON

float ExpHash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }

float ExpNoise(float2 p)
{
    float2 i = floor(p), f = frac(p);
    float2 u = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(ExpHash(i), ExpHash(i + float2(1, 0)), u.x),
                lerp(ExpHash(i + float2(0, 1)), ExpHash(i + float2(1, 1)), u.x), u.y);
}

float ExpFbm(float2 p)
{
    float v = 0.0, a = 0.5;
    [unroll] for (int k = 0; k < 3; k++) { v += a * ExpNoise(p); p = p * 2.03 + 17.1; a *= 0.5; }
    return v / 0.875;
}

// Soft particles: 0 where the particle touches opaque geometry, 1 at `fadeDistance` in front of it.
float ExpSoftFade(float4 screenPos, float fadeDistance)
{
    #if defined(EXPLOSION_SOFT)
        float2 uv = screenPos.xy / screenPos.w;
        float scene = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams);
        float self = screenPos.w;
        return saturate((scene - self) / max(fadeDistance, 1e-3));
    #else
        return 1.0;
    #endif
}
#endif
