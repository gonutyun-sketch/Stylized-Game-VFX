// HOLY SHIELD - Dotmoss. The three layers of the shield in one draw: outer skins of racing light, a mantle of folded plasma marched as a thin volume, upright veils inside.
// The surface is not a mesh. The view ray is cut with the (pressed in) shell itself, near and far side at once, and with the depth of the scene; what stands inside is seen between the two sides.
// That keeps the overdraw at one layer and also works with the camera inside of the shield.
Shader "Dotmoss/Holy Shield/Body"
{
    Properties
    {
        [NoScaleOffset] _HSNoise ("Noise (3D)", 3D) = "" {}
        [KeywordEnum(Low, Medium, High)] _HS_Quality ("Quality", Float) = 1
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "Holy Shield Body"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off ZTest [_HSZTest] Cull [_HSCull]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_local_fragment _HS_QUALITY_LOW _HS_QUALITY_MEDIUM _HS_QUALITY_HIGH
            #pragma multi_compile_fog
            #include "HolyCommon.hlsl"

            #if defined(_HS_QUALITY_HIGH)
                #define SKINS 3
                #define STEPS 24
                #define HS_LOOP [loop]
            #elif defined(_HS_QUALITY_MEDIUM)
                #define SKINS 2
                #define STEPS 12
                #define HS_LOOP [loop]
            #else
                #define SKINS 1
                #define STEPS 1
                #define HS_LOOP [unroll]
            #endif
            static const float3 POLE = float3(0.361, 0.843, -0.401), DRIFT = float3(0.202, 0.364, -0.909);

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; float3 shield : TEXCOORD0; float fog : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };

            Varyings Vert(Attributes v)
            {
                Varyings o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.shield = v.positionOS.xyz * 1.22; o.positionCS = TransformObjectToHClip(ShieldToObject(o.shield)); o.fog = ComputeFogFactor(TransformObjectToHClip(_HSCenter.xyz).z);
                #if UNITY_REVERSED_Z
                    if (_HSCamera.x > 0.5) o.positionCS.z = max(o.positionCS.z, 1e-6 * o.positionCS.w);     // the back of the hull may lie behind the far plane
                #endif
                return o;
            }

            struct Side { float3 n; float t, radius; Answer a; };

            Side MakeSide(float3 o, float3 d, float b, float h, float3 across, float way)
            {
                Side s; float3 n = h < 1.0 ? o + d * (-b + way * sqrt(max(1.0 - h * h, 0.0))) : across / h; float r = 1.0 + ReadDent(n);
                // once more with the radius found: enough for the soft dents of this shield
                s.n = h < r ? normalize(o + d * (-b + way * sqrt(max(r * r - h * h, 0.0)))) : across / h; s.a = ReadAnswer(s.n); s.radius = 1.0 + s.a.dent;
                s.t = -b + way * sqrt(max(s.radius * s.radius - h * h, 0.0)); return s;
            }

            // before: the noise value of the step in front of this one. The fronts are as soft as the field changes from step to step, so few steps show no slices.
            float Plasma(float3 p, float3 push, float depth, float fill, inout float before, out float glow)
            {
                float t = _HSTime.x; p -= push * 0.34; float k = dot(p, POLE); float3 q = Turn(p, POLE, t * 0.11 * (1.0 + 0.45 * sin(k * 5.0)) + k * 0.9);
                #if defined(_HS_QUALITY_LOW)
                    float3 c = q + POLE * (k * 1.5); float4 m = Noise4(c * 0.92 + float3(0, t * 0.05, 0)); c = c * 0.9 + (m.yzw - 0.5) * 2.6; float big = m.w;
                #else
                    float3 eddy = Warp(q * 1.15 + float3(0, t * 0.04, 0)); float3 c = q + eddy * (1.25 * _HSSurface.y) + POLE * (k * 1.5);
                    #if defined(_HS_QUALITY_HIGH)
                        c += Warp((q + eddy * 0.9) * 2.9) * (0.38 * _HSSurface.y);
                    #endif
                    float4 m = Noise4(c * 0.92 + float3(0, t * 0.04, t * 0.03)); float big = m.w; c += (m.yzw - 0.5) * (1.15 + 0.35 * sin(t * 0.55)) * _HSSurface.y;
                #endif
                float n = Noise(c * 1.55 + float3(7.3, t * 0.11, 0));
                float soft = before < -1.0 ? 0.06 : clamp(abs(n - before) * 2.4, 0.014, 0.20), lost = 1.0 / (1.0 + soft * 3.0); before = n;
                float inside = smoothstep(0.0, 0.25, depth) * smoothstep(1.0, 0.95, depth), mask = smoothstep(0.36, 0.60, big + (inside - 1.0) * 0.45 + (fill - 0.5) * 0.36);
                float front = Crest(n, 0.462 - soft * 0.5, soft + 0.030, 14.0), back = Crest(1.0 - n, 0.552, soft + 0.018, 24.0); glow = front * front * mask * lost; return (front + back * 0.8) * mask * lost;
            }

            // The middle layer: from start to end through the mantle, front to back.
            void Mantle(float3 o, float3 d, float start, float end, Side s, float clear, float detail, inout float3 light, inout float through)
            {
                float amount = _HSLevel.y, shown = saturate(clear * (0.45 + 0.65 * amount)); UNITY_BRANCH if (end - start < 0.004 || shown < 0.012 || amount < 0.01) return;
                const float inner = 0.77; int steps = max((int)round(STEPS * detail), 1);
                #if defined(_HS_QUALITY_LOW)
                    steps = 1;
                #endif
                float step_ = (end - start) / steps, before = -9.0;
                float fill = saturate(lerp(0.30, 0.52, amount) + s.a.soak * 0.10 + s.a.wave * 0.08 + s.a.pure * 0.06) * lerp(0.55, 1.45, _HSSurface.x * 0.5); float3 sum = 0; float left = 1.0;
                HS_LOOP for (int i = 0; i < steps; i++)
                {
                    float3 p = o + d * (start + (i + 0.5) * step_); float glow, depth = (length(p) - s.a.dent - inner) / (0.998 - inner);
                    #if defined(_HS_QUALITY_LOW)
                        depth = 0.6;
                    #endif
                    float density = Plasma(p, s.a.shove, depth, fill, before, glow) * smoothstep(_HSShape.w, _HSShape.w + 0.07, p.y);
                    float heat = saturate(0.02 + amount * 0.06 + density * 0.26 + glow * 0.42 + (s.a.soak * 0.07 + s.a.wave * 0.18 + s.a.glow * 0.30 + s.a.pure * 0.22) * (0.04 + density)), off = exp(-density * step_ * 5.0 * lerp(0.4, 1.6, _HSSurface.x * 0.5));
                    sum += DivineColour(heat * 1.05) * ((pow(heat, 2.5) * 5.4 + 0.012) * (1.0 - off) * left); left *= off;
                }
                float strain = 1.0 - exp(-1.2 * (s.a.soak * 0.10 + s.a.wave * 0.6 + s.a.glow * 0.8)), violet = saturate(s.a.alien * 0.95 - s.a.pure * 0.8);
                sum *= lerp(1.0, s.a.foreign * 1.6 + 0.1, violet * 0.8) * lerp(1.0, PureColour(0.35) * 1.25, saturate(s.a.pure * 0.7));
                light += through * sum * (clear * (0.58 + 0.12 * amount + 0.5 * _HSSurface.w) * (1.0 + 0.75 * strain) * 2.1); through *= lerp(1.0, left, shown);
            }

            // The outer layer: thin skins that race around the shield and scatter what hits them.
            void Skins(float3 o, float3 d, Side s, float h, float window, float far, float shown, inout float3 light, inout float through)
            {
                float t = _HSTime.x, amount = _HSLevel.x; UNITY_BRANCH if (shown < 0.01 || amount < 0.01) return;
                float sum = 0, body0 = 0, arcs0 = 0, thick0 = 1, lean0 = 1, edge = 0; float3 n0 = s.n;
                [unroll] for (int i = 0; i < SKINS; i++)
                {
                    float r = s.radius * (1.0 + 0.031 * i), speed = i == 0 ? 0.34 : i == 1 ? 0.52 : 0.78, tilt = 0.9 + 0.45 * i, amp = 1.0 - 0.25 * i; if (h > r) continue;
                    float root = sqrt(max(r * r - h * h, 0.0)); float3 n = i == 0 ? s.n : normalize(o + d * (-dot(o, d) + (far > 0.5 ? root : -root))); float lean = abs(dot(n, d)), k = dot(n, DRIFT);
                    float3 q = Turn(n - s.a.shove * (0.42 + 0.10 * i), DRIFT, t * speed + k * tilt) * 0.95 + DRIFT * (k * (3.4 + i));
                    #if !defined(_HS_QUALITY_LOW)
                        q += Warp(q * 1.5 + float3(i * 5.0, t * 0.10, 0)) * (0.80 * _HSSurface.y);
                    #endif
                    float f = Noise(q * 1.7 + float3(0, t * 0.07 + i * 9.0, 0)), arcs = smoothstep(0.42, 0.64, Noise4(Turn(n, DRIFT, t * speed * 0.7) * (1.35 + i * 0.3)).y);
                    float body = Crest(f, 0.46, 0.040, 8.0) + Crest(f, 0.585, 0.022, 20.0) * 0.9, thick = min(1.0 / max(lean, 0.16), 6.0);
                    sum += body * (0.10 + arcs) * pow(thick, 0.85) * (amp * 0.20 * window) * (i == 0 ? 1.0 : smoothstep(0.0, 0.34, lean));
                    if (i == 0)
                    {
                        // edge of the defended space, broken by the streams: never a clean ring
                        edge = (pow(smoothstep(0.58, 0.04, lean), 2.6) * 0.55 + pow(smoothstep(0.26, 0.03, lean), 1.4) * 0.42) * smoothstep(0.0, 0.10, lean); edge *= 0.01 + 1.15 * pow(arcs, 1.5) * (0.05 + 1.45 * smoothstep(0.42, 0.68, f));
                        body0 = body; arcs0 = arcs; thick0 = thick; lean0 = lean;
                    }
                }
                sum = (sum + edge * 0.95) * (1.0 + 0.0 * far);
                // where the wall meets the ground
                float foot = (Gauss(s.n.y * s.radius - _HSShape.w, 0.030) + 0.35 * exp(-max(s.n.y * s.radius - _HSShape.w, 0.0) * 14.0)) * step(-0.99, _HSShape.w) * (0.10 + 0.9 * body0) * (0.25 + arcs0); sum += foot * 0.55;
                float fire = 0;
                #if !defined(_HS_QUALITY_LOW)
                    // small discharges: a thin branching line that jumps thirteen times a second
                    float beat = floor(_HSTime.y * 13.0); float4 z = Noise4(n0 * 4.2 + beat * float3(0.37, 0.71, 0.13)); float branch = abs(z.x + (Noise(n0 * 11.0 + beat) - 0.5) * 0.30 - 0.5);
                    fire = smoothstep(0.0085, 0.0, branch) * smoothstep(0.52, 0.64, Noise4(n0 * 2.3 + beat * float3(1.7, 0, 0)).z) * smoothstep(0.0, 0.3, lean0) * _HSRings.z * (0.35 * saturate(amount * 1.6 - 0.7) + s.a.wave * 1.4 + s.a.pure * 0.8 + 0.8 * _HSSurface.w);
                #endif
                Answer a = s.a; float alien = saturate(a.alien) * window; float torn = Crest(Noise(n0 * 3.4 + Warp(n0 * 2.8 + float3(0, _HSTime.y * 0.25, 0)) * 2.2), 0.47, 0.05, 9.0);
                float lit = sum * ((0.20 + 0.46 * amount) * (1.0 + a.wave * 1.2)) + (a.wave * (0.22 + 1.6 * body0) + a.glow * 0.55) * lerp(0.08, 1.0, window); lit = (1.0 - exp(-0.95 * (lit + fire * window))) * 0.98;
                float gold = a.pure * (0.05 + 1.35 * body0 + 0.6 * torn) * lerp(0.45, 1.0, window) + _HSSurface.w * body0 * (0.25 + 1.3 * arcs0) * lerp(0.10, 1.0, window), bad = alien * (torn * 1.5 + 0.10) * min(thick0, 2.4) * smoothstep(0.0, 0.42, lean0) * 0.62;
                float3 c = DivineColour(0.30 + lit * 0.62) * (lit * 1.35) + ForeignColour(a.foreign, 0.34 + bad * 0.55) * (bad * 2.1) + PureColour(0.22 + gold * 0.36) * ((1.0 - exp(-1.1 * gold)) * 1.15);
                light += through * shown * c; through *= 1.0 - shown * saturate(bad * 0.55 + lit * 0.16);
            }

            // The inner layer: upright veils of quiet light, a standing wave.
            float3 Veils(float3 o, float3 d, float scene)
            {
                float amount = _HSLevel.z; float3 sum = 0; const float R = 0.64; float ground = max(_HSShape.w, -0.62), t = _HSTime.x;
                float a = dot(d.xz, d.xz), b = dot(o.xz, d.xz), c = dot(o.xz, o.xz) - R * R, q = b * b - a * c; bool hit = q > 0.0 && a > 1e-5 && amount > 0.01; q = sqrt(max(q, 0.0)); a = max(a, 1e-5);
                UNITY_BRANCH if (hit) for (int i = 0; i < 2; i++)
                {
                    float l = (-b + (i ? q : -q)) / a; float3 p = o + d * l; float up = p.y - ground, high = lerp(0.42, 0.98, saturate(amount)); if (l < 0.0 || up < 0.0 || up > high * 1.3) continue;
                    float2 n = p.xz / R; float lean = abs(dot(n, normalize(d.xz))); float4 m = Noise4(float3(n.x * 11.0, up * 0.35 + t * 0.10, n.y * 11.0)), g = Noise4(float3(n.x * 1.8, t * 0.08, n.y * 1.8));
                    float rays = m.x, top = high * (0.60 + 0.65 * rays), fade = pow(saturate(1.0 - up / top), 1.6) * smoothstep(0.0, 0.05, up), broad = smoothstep(0.34, 0.66, g.y);
                    float v = fade * (0.12 + 1.05 * smoothstep(0.38, 0.66, rays)) * (0.20 + 0.80 * broad) * min(1.0 / max(lean, 0.30), 3.2) * smoothstep(0.0, 0.42, lean) * (0.88 + 0.12 * sin(t * 0.9)) * (i ? 1.0 : 0.30);
                    sum += lerp(DivineColour(0.60 + v * 0.5), float3(0.72, 0.84, 1.0), saturate(0.34 - v * 0.40)) * (v * amount * 0.42 * saturate((scene - l) * 12.0));
                }
                return sum;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float3 o, d; ViewRay(i.shield, o, d); float b = dot(o, d); float3 across = o - d * b; float h = length(across); clip(1.21 - h);
                Side near_ = MakeSide(o, d, b, h, across, -1.0), far_ = MakeSide(o, d, b, h, across, 1.0); float outer = max(near_.radius, far_.radius); clip(outer * (1.0 + 0.031 * (SKINS - 1)) - h);
                float scene = SceneDistance(i.positionCS, o, d), pixels = 1.0 / max(fwidth(h), 1e-5), detail = saturate(0.35 + pixels / 420.0), rim = saturate((outer - h) * min(pixels, 400.0) * 0.6);
                float ground = _HSShape.w, cover = _HSTime.w; float3 light = 0; float through = 1.0;
                // the middle stays clear so that the player sees what is protected
                float strain = saturate(near_.a.wave * 0.5 + near_.a.pure * 0.35 + near_.a.alien * 0.35 + _HSSurface.w * 0.25), windowN = lerp(0.03 + 0.22 * strain, 1.0, smoothstep(0.46, 0.96, h)), clearN = lerp(0.02 + 0.13 * strain, 1.0, smoothstep(0.42, 0.90, h)), clearF = lerp(0.10, 0.80, smoothstep(0.30, 0.86, h));
                const float inner = 0.77; float ri = inner + near_.a.dent, rj = inner + far_.a.dent, rootI = h < ri ? sqrt(ri * ri - h * h) : 0.0, rootJ = h < rj ? sqrt(rj * rj - h * h) : 0.0;
                float lineN, lineF; float3 pn = near_.n * near_.radius, pf = far_.n * far_.radius; float upN = Reveal(pn, lineN), upF = Reveal(pf, lineF);
                float seenN = saturate((scene - near_.t) * 40.0) * step(0.0, near_.t) * smoothstep(ground, ground + 0.012, pn.y) * rim, seenF = saturate((scene - far_.t) * 40.0) * step(0.0, far_.t) * smoothstep(ground, ground + 0.012, pf.y) * rim;

                Skins(o, d, near_, h, windowN, 0.0, seenN * upN, light, through); light += PureColour(0.8) * (lineN * seenN * 1.6);
                Mantle(o, d, max(near_.t, 0.0), min(-b - rootI, scene), near_, clearN * upN * rim, detail, light, through);
                light += through * Veils(o, d, scene) * upF;
                Mantle(o, d, max(-b + rootJ, 0.0), min(far_.t, scene), far_, clearF * upF * rim, detail * 0.75, light, through);
                Skins(o, d, far_, h, 0.40, 1.0, seenF * upF, light, through); light += PureColour(0.8) * (lineF * seenF * through);

                float gather = _HSRings.y; light *= _HSSurface.z * cover * (1.0 + 0.30 * _HSRings.w + 0.6 * _HSSurface.w) * lerp(1.0, 0.45 + 1.1 * smoothstep(0.75, 1.0, h), gather); float alpha = (1.0 - through) * cover;
                light /= 1.0 + max(dot(light, 0.333) - 0.95, 0.0) * 0.40 * (1.0 - 0.85 * saturate(_HSSurface.w));      // many blows at once stay a structure and do not become a white ball
                float fog = saturate(ComputeFogIntensity(i.fog));
                #if defined(FOG_LINEAR) || defined(FOG_EXP) || defined(FOG_EXP2)
                    light *= fog; alpha *= fog;
                #endif
                return half4(max(light, 0.0), alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
