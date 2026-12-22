// VOID CANNON - hexagonal shield. Every cell carries its own centre and random numbers, so cells switch on, flicker,
// loosen and fail one by one. Invisible at rest, visible where and while something hits it.
Shader "DOTMOSS/Void Cannon/Shield"
{
    Properties
    {
        [NoScaleOffset] _VCNoise ("Noise (3D)", 3D) = "gray" {}
        [NoScaleOffset] _VCCracks ("Cracks (Cube)", Cube) = "white" {}
        [Header(Heat Colours)]
        [HDR] _Heat0 ("Calm", Color) = (0.15, 0.30, 1.0, 1)
        [HDR] _Heat1 ("Loaded", Color) = (0.33, 0.10, 1.0, 1)
        [HDR] _Heat2 ("Warm", Color) = (0.80, 0.02, 0.26, 1)
        [HDR] _Heat3 ("Hot", Color) = (0.90, 0.010, 0.012, 1)
        [HDR] _Heat4 ("Overheated", Color) = (1.0, 0.150, 0.010, 1)
        [HDR] _Heat5 ("Limit", Color) = (1.0, 0.78, 0.42, 1)
        [HDR] _Mirror ("Beam Reflection", Color) = (0.55, 0.16, 1.0, 1)
        [Header(Look)]
        _Gain ("Brightness", Range(0, 4)) = 1
        _Line ("Line Strength", Range(0, 3)) = 1
        _Body ("Glass Body", Range(0, 2)) = 1
        _Cracks ("Cracks", Range(0, 2)) = 1
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Transparent" "Queue" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "VoidShield"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            ZTest LEqual
            Cull [_Cull]
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "VoidCommon.hlsl"
            #include "VoidShieldState.hlsl"

            TEXTURECUBE(_VCCracks);
            SAMPLER(sampler_VCCracks);

            CBUFFER_START(UnityPerMaterial)
                half4 _Heat0, _Heat1, _Heat2, _Heat3, _Heat4, _Heat5, _Mirror;
                float _Gain, _Line, _Body, _Cracks, _Cull;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;       // direction of the vertex
                float4 cell : TEXCOORD0;            // direction of the cell centre, w: 0 at the border, 1 in the centre
                float2 rnd : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float4 p : TEXCOORD0;               // effect units, w: border to centre
                float4 n : TEXCOORD1;               // cell normal, w: distance of the cell to the contact
                float4 a : TEXCOORD2;               // random r, q, presence, flash
                float4 b : TEXCOORD3;               // flicker, cell wave, fog, unused
                float3 view : TEXCOORD4;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings Vert(Attributes v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                Varyings o = (Varyings)0;
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float r = v.rnd.x, q = v.rnd.y, t = VS_TIME, crit = VS_CRIT;
                float3 p = ShieldWrap(v.positionOS.xyz), c = ShieldWrap(v.cell.xyz), n = ShieldNormal(c);
                float cs = length(c - _VSContact.xyz);
                // every hit lifts a ring of cells that runs away from the point of impact
                float lift = 0.0, wave = 0.0;
                for (int i = 0; i < VS_HITS; i++)
                {
                    float age = _VSHits[i].w, front = age * VS_WAVE;
                    float x = length(p - _VSHits[i].xyz) - front;
                    lift += (bell(x + 0.10, 0.20) - bell(x + 0.42, 0.22) * 0.6) * _VSHitPower[i] * exp(age * -2.4);
                    wave += bell(length(c - _VSHits[i].xyz) - front, 0.20) * _VSHitPower[i] * exp(age * -1.35);
                }
                // critical phase: weak cells tremble, loosen and shrink
                float weak = ss(1.02 - 0.42 * crit, 1.10 - 0.30 * crit, q) * ss(3.6, 0.4, cs);
                float4 nz = VoidNoise(c * 0.9 + float3(0.0, floor(t * 11.0) * 2.37, 0.0), 0.0);
                float shake = VoidNoise(c * 1.7 + float3(t * 5.0, 0.0, t * 3.1), 0.0).r * 0.33;
                float size = 1.0 - weak * 0.42 - crit * 0.015;
                float3 rel = (p - c) * size, move = n * (lift * 0.120 + shake * crit * 0.07 + weak * 0.10);
                // break: the cells come off and tumble outwards
                float br = max(VS_BREAK - r * 0.22, 0.0);
                if (VS_BREAK > 0.0)
                {
                    float3 ax = normalize(float3(r - 0.5, q - 0.5, frac(r * 7.3 + q) - 0.5) + 1e-3);
                    float sa, ca;
                    sincos(br * (3.0 + 7.0 * q), sa, ca);
                    rel = (rel * ca + cross(ax, rel) * sa + ax * dot(ax, rel) * (1.0 - ca)) * saturate(1.15 - br * 1.15);
                    move += n * (br * (0.6 + 2.2 * q)) - _VSUp.xyz * (br * br * (0.8 + 0.8 * r));
                }
                p = c + rel + move;
                o.positionCS = TransformObjectToHClip(p);
                o.p = float4(p, v.cell.w);
                o.n = float4(n, cs);
                // presence: cells switch on behind the wave that unfolds the shield and switch off one by one at the end
                float lead = VS_REVEAL - length(c - _VSOrigin.xyz) - (r - 0.5) * 0.45;
                float on = ss(0.0, 0.22, lead) * ss(r * 0.72, r * 0.72 + 0.28, VS_PRESENCE) * saturate(1.1 - br * 1.1);
                float flash = bell(lead - 0.12, 0.17) * ss(5.0, 1.0, VS_REVEAL) * 1.4 * step(0.01, VS_PRESENCE);
                // flicker: calm at first, irregular drop-outs near the limit
                float f1 = sin(t * (17.0 + 29.0 * r) + r * 40.0) * sin(t * (7.0 + 11.0 * q) + q * 60.0);
                float flick = 1.0 - crit * ss(0.10, 0.75, f1) * 0.85;
                flick *= 1.0 - ss(0.14, 0.28, nz.r) * crit * 0.80;
                flick *= 1.0 - weak * (0.45 + 0.45 * sin(t * 43.0 + r * 30.0));
                o.a = float4(r, q, on, flash);
                o.b = float4(flick, wave, ComputeFogFactor(o.positionCS.z), 0.0);
                float3 eye = unity_OrthoParams.w > 0.5 ? p + TransformWorldToObjectDir(GetViewForwardDir() * -1.0, true) * 100.0 : TransformWorldToObject(_WorldSpaceCameraPos);
                o.view = eye - p;
                return o;
            }

            float3 HeatColor(float h)
            {
                float3 c = lerp(_Heat0.rgb, _Heat1.rgb, saturate(h / 0.13));
                c = lerp(c, _Heat2.rgb, saturate((h - 0.13) / 0.13));
                c = lerp(c, _Heat3.rgb, saturate((h - 0.26) / 0.12));
                c = lerp(c, _Heat4.rgb, sq(saturate((h - 0.38) / 0.34)));
                return lerp(c, _Heat5.rgb, pow(saturate((h - 0.72) / 0.28), 1.5));
            }

            half4 Frag(Varyings IN) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(IN);
                float on = IN.a.z;
                clip(on - 0.002);
                float3 p = IN.p.xyz, N = normalize(IN.n.xyz), V = normalize(IN.view);
                float e = IN.p.w, r = IN.a.x, q = IN.a.y, flash = IN.a.w, flick = IN.b.x, cell = IN.b.y, cs = IN.n.w;
                float t = VS_TIME, heat = VS_HEAT, crit = VS_CRIT, cont = VS_ENERGY;
                float s = length(p - _VSContact.xyz);
                // heat map: spreads from the contact with an irregular border
                float lod = log2(max(length(IN.view) * _VCCamera.z * 18.4, 1e-4));
                float4 nz = VoidNoise(p * 1.15 + float3(0.0, t * 0.22, 0.0), lod);
                float warp = nz.b * 0.255, cn = nz.r * 0.333;
                float hm = ss(-0.35, 1.7, VS_FRONT - cs + warp * 1.5 + (r - 0.5) * 0.45);
                float H = saturate(hm * (0.27 + 0.27 * heat) + exp(s * s * -0.60) * heat * 0.54 + hm * (q - 0.5) * 0.24 + hm * warp * 0.40);
                // waves
                float rip = 0.0;
                for (int i = 0; i < VS_HITS; i++)
                {
                    float age = _VSHits[i].w;
                    float x = length(p - _VSHits[i].xyz) - age * VS_WAVE;
                    rip += (bell(x, 0.15) + (x < 0.0 ? exp(x * 3.4) * 0.26 : 0.0)) * _VSHitPower[i] * exp(age * -1.35);
                }
                float train = 0.5 + 0.5 * sin(s * 8.5 - t * 25.0 + warp * 5.0);
                train = train * train * train * train * train * exp(s * -1.05) * cont;
                float near = exp(s * s * -1.1) * cont;
                // hexagon drawing; lines thinner than a pixel fade instead of breaking up
                float fw = fwidth(e) * 1.2, lw = max(0.08, fw);
                float lines = saturate((0.075 - e) / lw + 0.5) * min(0.115 / fw, 1.0) * _Line;
                float soft = exp(e * -6.5);
                float facing = abs(dot(N, V));
                float rim = sq(1.0 - facing);
                // mirror streak of the beam on every panel
                float glint = 0.0;
                if (_VSBeamDir.w > 0.001)
                {
                    float3 R = reflect(-V, N), A = _VSBeamDir.xyz, cr = cross(R, A);
                    float dist = abs(dot(_VSBeamPos.xyz - p, cr)) / max(length(cr), 1e-3);
                    glint = exp(dist * dist * -5.0) * _VSBeamDir.w * ss(0.0, 0.3, -dot(R, A));
                }
                float3 col = HeatColor(H);
                float eLine = lines * (0.62 + 1.1 * rim + 5.6 * rip + 1.7 * train + 1.2 * near + 1.5 * H * H + flash * 4.0);
                float eSoft = soft * (0.12 + 0.30 * rim + 2.6 * rip + 1.6 * cell + 0.55 * train + 0.45 * near + 0.60 * H + flash * 1.2);
                float q3 = q * q * q;
                float eFill = 0.010 + 0.09 * rim + 0.55 * cell + 0.05 * near + H * H * 0.26 + q3 * q3 * 0.14 * (1.0 + H * 2.2);
                float3 em = col * ((eLine + eSoft + eFill) * flick)
                          + float3(1.0, 0.93, 1.0) * (lines * (rip * 2.0 + flash * 1.6 + near * 0.35 * (1.0 - H * 0.8)))
                          + _Mirror.rgb * (glint * (0.35 + 0.5 * lines) * (1.0 - H * 0.7));
                // cracks: branching fractures that grow out of the contact
                if (heat > 0.02)
                {
                    float3 k = SAMPLE_TEXTURECUBE(_VCCracks, sampler_VCCracks, p / _VSHalf.xyz).rgb;
                    float cv = k.r * 0.16, cf = k.g * 0.16;
                    float grow = hm * 0.30 * heat + crit * 0.36 + exp(s * -0.75) * heat * 0.42;
                    float cm = ss(0.62, 0.86, grow + cn * 1.05), cm2 = ss(0.84, 1.06, grow - cn * 0.95);
                    float px = length(IN.view) * _VCCamera.z;
                    float w1 = max(0.0095 + 0.0045 * crit, px * 0.8), w2 = max(0.013, px * 0.8);
                    float crack = ss(w1, w1 * 0.2, cv) * cm + ss(w2, w2 * 0.23, cf) * cm2 * 0.55;
                    float crackG = exp(cv * -24.0) * cm + exp(cf * -17.0) * cm2 * 0.45;
                    float puls = (0.72 + 0.28 * sin(t * 31.0 - s * 6.0)) * _Cracks;
                    em += lerp(_Heat4.rgb, _Heat5.rgb, 0.85) * (crack * (5.5 + 4.0 * crit) * puls) + _Heat4.rgb * float3(1.0, 0.7, 1.4) * (crackG * (1.0 + 0.9 * crit) * puls);
                }
                // an overheated shield glows as a whole
                em += float3(1.0, 0.17, 0.13) * (hm * heat * heat * (0.10 + 0.16 * crit) * flick);
                em *= on * _Gain;
                float body = on * (0.05 + 0.20 * rim + 0.10 * lines + 0.16 * hm * heat) * _Body;
                return VoidOutput(em, 1.0 - saturate(body), IN.b.z);
            }
            ENDHLSL
        }
    }
}
