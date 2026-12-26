// HOLY SHIELD - Dotmoss. Two thin orbits around the shield, open arcs with a running bright head. They swing when a blow passes.
Shader "Dotmoss/Holy Shield/Orbit"
{
    Properties { [NoScaleOffset] _HSNoise ("Noise (3D)", 3D) = "" {} }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+2" "RenderType" = "Transparent" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        Pass
        {
            Name "Holy Shield Orbit"
            Tags { "LightMode" = "UniversalForward" }
            Blend One One
            ZWrite Off ZTest LEqual Cull Off

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog
            #include "HolyCommon.hlsl"

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };      // x: angle  y: across 0..1  z: which orbit
            struct Varyings { float4 positionCS : SV_POSITION; float3 data : TEXCOORD0; float3 shield : TEXCOORD1; float3 normal : TEXCOORD2; float fog : TEXCOORD3; UNITY_VERTEX_OUTPUT_STEREO };

            Varyings Vert(Attributes v)
            {
                Varyings o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); float k = v.positionOS.z, t = _HSTime.x; o.data = v.positionOS.xyz;
                float3 axis = normalize(k < 0.5 ? float3(0.34, 0.87, -0.36) : float3(-0.46, 0.84, -0.30)); axis = normalize(axis + float3(sin(t * (0.22 + 0.09 * k)), 0, cos(t * (0.18 + 0.07 * k))) * (0.10 + 0.05 * k));
                float3 x = normalize(cross(float3(0, 0, 1), axis)), z = cross(axis, x); float s, c; sincos(v.positionOS.x, s, c); float3 n = x * c + z * s;
                float r = lerp(k < 0.5 ? 1.12 : 1.26, k < 0.5 ? 1.24 : 1.37, v.positionOS.y) * (1.0 + 0.12 * _HSSurface.w - 0.05 * _HSRings.y) * (1.0 + ReadAnswer(n).wave * 0.035); o.shield = n * r; o.normal = axis;
                o.positionCS = _HSRings.x < 0.005 ? float4(2, 2, 2, 1) : TransformObjectToHClip(ShieldToObject(o.shield)); o.fog = ComputeFogFactor(o.positionCS.z); return o;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(i);
                float k = i.data.z, a = i.data.y, ph = i.data.x, t = _HSTime.x, way = k < 0.5 ? 0.16 : -0.25, sd = 0.13 + k * 0.37; float2 c1, c2; sincos(ph + t * way, c1.y, c1.x); sincos(ph + t * way * 2.2, c2.y, c2.x);
                float4 m = Noise4(float3(c1 * 1.6, t * 0.25 + sd * 9.0)); float x = a - 0.5 + (m.x - 0.5) * 0.24, arc = smoothstep(0.40, 0.66, Noise4(float3(c2 * 1.5, sd * 5.0 + t * 0.10)).y), split = m.y * 0.30;
                float body = Gauss(x, 0.050) * 0.62 + exp(-abs(x) * 11.0) * 0.22, twin = Gauss(x - split, 0.040) * 0.42 + Gauss(x + split * 0.8, 0.034) * 0.30, run = frac((ph + t * way * 3.2) * (2.0 / HS_TAU) + sd), comet = pow(way > 0 ? 1.0 - run : run, 9.0);
                float3 o, d; ViewRay(i.shield, o, d); float b = dot(o, d); float3 across = o - d * b; float h = length(across), behind = step(h, 1.0) * step(-b, dot(i.shield - o, d)), thick = pow(min(1.0 / max(abs(dot(i.normal, d)), 0.16), 4.0), 0.7);
                float dim = lerp(smoothstep(0.52, 1.02, h), 0.22, behind) * smoothstep(_HSShape.w, _HSShape.w + 0.05, i.shield.y), order = 0.05 + 0.40 * k;
                float g = (body * (0.02 + 1.2 * arc * arc + 2.4 * comet) + twin * (0.10 + 0.9 * arc)) * smoothstep(0.0, 0.10, a) * smoothstep(1.0, 0.90, a) * thick * dim * smoothstep(order - 0.1, order + 0.4, _HSRings.x) * _HSRings.x;
                float3 light = DivineColour(0.52 + g * 0.35) * (g * 0.95 * _HSSurface.z * _HSTime.w);
                #if defined(FOG_LINEAR) || defined(FOG_EXP) || defined(FOG_EXP2)
                    light *= saturate(ComputeFogIntensity(i.fog));
                #endif
                return half4(light, 0);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
