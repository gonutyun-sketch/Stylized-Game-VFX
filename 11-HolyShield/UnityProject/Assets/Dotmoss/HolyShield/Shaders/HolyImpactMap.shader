// HOLY SHIELD - Dotmoss. Writes the answer of the shield to all living impacts into a small spherical map, once per frame and only while something happens.
// Every other shader just reads this map, so thirty impacts cost nearly the same as one.
Shader "Hidden/Dotmoss/Holy Shield/Impact Map"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        Pass
        {
            ZTest Always ZWrite Off Cull Off Blend Off
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #include "HolyCommon.hlsl"

            #define HS_MAX 32
            float4 _HSHitA[HS_MAX];     // direction from the centre, age in seconds of the effect
            float4 _HSHitB[HS_MAX];     // flight direction, power
            float4 _HSHitC[HS_MAX];     // colour, size
            float4 _HSHitD[HS_MAX];     // x: can be purified 0..1
            float4 _HSHitInfo;          // x: count  y: wave speed  z: wave range  w: recovery speed
            float4 _HSHitInfo2;         // x: deformation strength

            struct Varyings { float4 positionCS : SV_POSITION; float2 uv : TEXCOORD0; };
            struct Targets { float4 a : SV_Target0; float4 b : SV_Target1; float4 c : SV_Target2; };

            Varyings Vert(uint id : SV_VertexID)
            {
                Varyings o; float2 p = float2((id << 1) & 2, id & 2); o.positionCS = float4(p * 2.0 - 1.0, 0.5, 1.0); o.uv = p;
                #if UNITY_UV_STARTS_AT_TOP
                    o.uv.y = 1.0 - o.uv.y;
                #endif
                return o;
            }

            float Limit(float x, float most) { return (1.0 - exp(-x / most)) * most; }      // many blows at once: each still counts, but never without end

            Targets Frag(Varyings i)
            {
                float size = _HSCenter.w; float2 square = ((i.uv * size - 1.0) / (size - 2.0)) * 2.0 - 1.0; float3 n = OctDirection(square); float now = _HSTime.y;
                float4 r0 = Noise4(n * 3.1), r1 = Noise4(n * 3.0 + float3(0, now * 0.07, 0) + 4.0); float rag = (r0.x - 0.5) * 1.15, fine = (Noise(n * 8.0 + float3(0, now * 0.2, 0)) - 0.5);
                float wave = 0, glow = 0, dent = 0, soak = 0, pure = 0, alien = 0; float3 shove = 0, foreign = 0;
                int count = (int)_HSHitInfo.x;
                [loop] for (int k = 0; k < count; k++)
                {
                    float3 d = _HSHitA[k].xyz, way = _HSHitB[k].xyz; float a = _HSHitA[k].w, power = _HSHitB[k].w, size_ = _HSHitC[k].w;
                    float far = acos(clamp(dot(n, d), -1.0, 1.0)); float3 along = n - d * dot(n, d); along /= max(length(along), 1e-3); float s = far / size_, p = power;
                    float lean = dot(along, way - d * dot(way, d)), reach = _HSHitInfo.z, heal = _HSHitInfo.w;
                    // the wave runs along the curve, faster in the direction of the blow
                    float front = (1.0 - exp(-a * 1.05 * _HSHitInfo.y)) * 2.9 * reach * (1.0 + 0.45 * lean), ang = far + rag * 0.46 * min(front, 1.0) + fine * 0.15, wide = 0.050 + a * 0.065, run = ang - front;
                    float w = p * (exp(-max(run, 0.0) / wide) * exp(min(run, 0.0) / (wide * 4.5)) * exp(-a * 1.4) * 1.25 + Gauss(ang - front * 0.60, wide * 1.3) * exp(-a * 2.4) * 0.7) * smoothstep(0.0, 0.05, a) * (0.55 + 1.3 * saturate(rag + 0.5)) * smoothstep(3.0 * reach + 0.2, 1.6 * reach, far);
                    // pressed in, swings back
                    float hot = p * Gauss(ang / size_, 0.10 + power * 0.16) * exp(-a * 3.0), soft = saturate(power);
                    float sink = p * pow(max(power, 1e-3), 0.4) * Gauss((far + rag * 0.12) / size_, 0.22 + power * 0.20) * exp(-a * heal * lerp(5.6, 2.3, soft)) * cos(a * lerp(18.0, 9.0, soft)), recoil = dot(n, d) * p * exp(-a * heal * 5.0) * cos(a * 11.0);
                    // foreign magic spreads over the surface and is taken in
                    float lying = p * smoothstep(front, front * 0.45, ang + fine * 0.6) * exp(-a * 0.55) * smoothstep(3.0, 1.2, far / max(reach, 0.3));
                    soak += p * Gauss(s, 0.42 + a * 0.35) * a * 4.2 * exp(-a * 1.7);
                    // the purification front eats its way outwards through it and leaves gold; without purification it just fades
                    float can = _HSHitD[k].x, b = max(a - 0.32, 0.0), clean = (1.0 - exp(-b)) * 3.1 * (1.0 + 0.30 * lean), edge = far + rag * 0.75 + fine * 0.34 - clean, done = smoothstep(0.10, -0.12, edge) * step(1e-4, b) * can;
                    lying *= (1.0 - done) * lerp(exp(-a * 1.1), 1.0, can);
                    pure += can * p * step(1e-4, b) * (Gauss(edge, 0.085 + b * 0.05) * exp(-b * 0.75) * 1.5 + done * exp(min(edge, 0.0) * 1.7) * exp(-b * 1.2) * 0.75);
                    alien += lying; foreign += _HSHitC[k].rgb * lying;
                    shove += along * (p * smoothstep(0.0, 0.16, far) * exp(-far) * (1.0 - exp(-a * 10.0)) * exp(-a * 1.5));
                    wave += w; glow += hot; dent += (-sink * 0.185 - recoil * 0.030) * _HSHitInfo2.x + w * 0.036 * _HSHitInfo2.x;
                }
                Targets o; float held = Limit(alien, 1.6) / max(alien, 1e-4);
                o.a = float4(Limit(wave, 0.75), Limit(glow, 1.3), clamp(dent, -0.42, 0.20), Limit(pure, 0.55)); o.b = float4(foreign * held, Limit(soak, 0.6)); o.c = float4(shove, alien * held); return o;
            }
            ENDHLSL
        }
    }
}
