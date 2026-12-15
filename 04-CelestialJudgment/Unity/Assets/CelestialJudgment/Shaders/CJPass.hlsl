// Celestial Judgment - vertex systems and passes. SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
#ifndef CJ_PASS
#define CJ_PASS
struct CJIn
{
    float3 pos : POSITION; float3 nrm : NORMAL; float4 a : TEXCOORD0;
#ifdef CJ_PARTICLE
    float4 d0 : TEXCOORD1; float4 d1 : TEXCOORD2; float4 d2 : TEXCOORD3; float4 d3 : TEXCOORD4; float4 d4 : TEXCOORD5;   // birth+delay | velocity+drag | lift,life,size,long | axis,turn | spin,swirl,seed,tint
#endif
    UNITY_VERTEX_INPUT_INSTANCE_ID
};
struct CJVar
{
    float4 cs : SV_POSITION; float3 P : TEXCOORD0; float3 W : TEXCOORD1; float3 N : TEXCOORD2; float4 a : TEXCOORD3; float2 ex : TEXCOORD4; float4 inst : TEXCOORD5;
    UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO
};
float4 CJAxis(float3 ax, float an) { float s, c; sincos(an * 0.5, s, c); return float4(normalize(ax + 1e-6) * s, c); }
float4 CJMul(float4 a, float4 b) { return float4(a.w * b.xyz + b.w * a.xyz + cross(a.xyz, b.xyz), a.w * b.w - dot(a.xyz, b.xyz)); }
float3 CJRot(float4 q, float3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }

void CJDeform(CJIn v, inout float3 p, inout float3 n, inout float2 ex, inout float4 inst, inout float3 P)
{
    float u = v.a.x, t = _CJTime;
#if defined(CJ_WAVE)
    float x = p.x, y = p.y, S = _M_Seed;
    float big = CJFbmV(float3(x * 1.5 + S, y * 1.5, t * 0.55), 3, 0.5) - 0.5, mid = CJFbmV(float3(x * 4.2, y * 4.2 + S, t + u * 0.7), 3, 0.55) - 0.5, fine = CJFbmV(float3(x * 9.0, y * 9.0 - S, u * 2.2 - t * 1.7), 3, 0.5) - 0.5;
    float front = _M_Radius * (1.0 + big * _M_Breakup * 3.0 + mid * _M_Breakup * 1.1), prof = CJStep(0.0, 0.13, u) * exp(u * -3.0) * 1.45, shape = 0.70 + big * 1.7 + mid * 0.75;
    float crest = max(_M_Height * prof * shape, 0.0), back = max(front - u * _M_Width * (1.0 + mid * 0.7) + crest * 0.85 * CJStep(0.36, 0.06, u), 0.04);
    p = float3(x * back, y * back, crest + abs(fine) * _M_Height * 0.55 * CJStep(0.05, 0.3, u) * CJStep(1.0, 0.5, u) + 0.015); ex.x = prof * shape; P = p;
#elif defined(CJ_SWELL)
    p += p * (CJFbmV((p + float3(_M_Seed, 0.0, t * -1.3)) * 1.6, 3, 0.55) - 0.5) * _M_Amount * 2.0; P = p;
#elif defined(CJ_VEIL)
    float3 q = p * 0.85 + (t * 0.9 + _M_Seed) * float3(0.61, 0.53, 0.59); float d = v.a.z;
    p += (float3(CJFbmV(q, 2, 0.5), CJFbmV(q + 31.4, 2, 0.5), CJFbmV(q + 67.9, 2, 0.5)) - 0.5) * _M_Ripple * 4.0 * (CJStep(0.0, 0.25, u) * 0.6 + 0.4);
    ex = float2(saturate(CJDiv(d - _M_Tail, _M_Head - _M_Tail)), min(_M_Head - d, d - _M_Tail)); P = p;
#elif defined(CJ_PARTICLE)
    // Closed form: position is a pure function of time, so there is nothing to simulate, seek or reset
    float T = t - v.d0.w, tt = max(T, 0.0), k = v.d1.w, f = (1.0 - exp(-k * tt)) / k, life = tt / v.d2.y;
    float3 c = v.d0.xyz + v.d1.xyz * f; c.z = max(c.z + v.d2.x * tt * tt * 0.5, 0.05); float s, co; sincos(v.d4.y * f, s, co); c.xy = float2(c.x * co - c.y * s, c.x * s + c.y * co);
    float size = v.d2.z * CJStep(0.0, 0.05, T) * CJStep(1.0, 0.72, life) * step(0.0, T) * step(life, 1.0);
    float3 dir = normalize(v.d1.xyz + 1e-6); float4 al = normalize(float4(-dir.y, dir.x, 0.0, 1.0 + dir.z + 1e-5)), r = CJMul(CJAxis(v.d3.xyz, v.d3.w + v.d4.x * f), al);
    P = p; p = c + CJRot(r, p * float3(size, size, size * v.d2.w)); n = CJRot(r, n); inst = float4(life, v.d4.z, v.d4.w, 0.0);
#endif
}
CJVar CJVert(CJIn v)
{
    CJVar o = (CJVar)0; UNITY_SETUP_INSTANCE_ID(v); UNITY_TRANSFER_INSTANCE_ID(v, o); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
    float3 p = v.pos.xzy, n = v.nrm.xzy, P = p; float2 ex = float2(0.0, 1.0); float4 inst = 0;
    CJDeform(v, p, n, ex, inst, P);
    float3 ws = TransformObjectToWorld(p.xzy); o.cs = TransformWorldToHClip(ws); o.P = P; o.W = CJToEffect(ws);
    o.N = normalize(mul((float3x3)_CJWorldToEffect, TransformObjectToWorldNormal(n.xzy)) + 1e-7).xzy; o.a = v.a; o.ex = ex; o.inst = inst; return o;
}
void CJEval(CJVar i, out float3 rgb, out float alpha)
{
    UNITY_SETUP_INSTANCE_ID(i); UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
    // edge and along are clamped: MSAA may extrapolate them past a silhouette
    CJSurf s; s.P = i.P; s.W = i.W; s.N = i.N * rsqrt(max(dot(i.N, i.N), 1e-8)); float3 toCam = CJToEffect(_WorldSpaceCameraPos) - i.W; s.I = toCam * rsqrt(max(dot(toCam, toCam), 1e-8)); s.a = float4(saturate(i.a.xy), i.a.zw); s.ex = i.ex; s.inst = i.inst;
#ifdef CJ_VEIL
    clip(i.ex.y);
#endif
    CJSurface(s, rgb, alpha);
}
float4 CJFrag(CJVar i) : SV_Target { float3 rgb; float alpha; CJEval(i, rgb, alpha);
#ifdef CJ_PARTICLE
    float near = CJStep(1.0, 4.0, length(CJToEffect(_WorldSpaceCameraPos) - i.W)); rgb *= near; alpha *= near;      // a fragment never fills the lens
#endif
    return CJOut(rgb, alpha);
}
// Only the dense part of the sword hides what is behind it
float4 CJBody(CJVar i) : SV_Target { float3 rgb; float alpha; CJEval(i, rgb, alpha); clip(alpha - 0.5); return 0; }
#endif
