// HOLY SHIELD - Dotmoss. All particles: hot fragments, torn plasma, the flash of contact, drifting motes. No textures but the shared noise.
Shader "Dotmoss/Holy Shield/Particle"
{
    Properties
    {
        [NoScaleOffset] _HSNoise ("Noise (3D)", 3D) = "" {}
        [KeywordEnum(Spark, Wisp, Flash, Mote)] _Kind ("Kind", Float) = 0
        _Intensity ("Intensity", Range(0, 12)) = 3
    }
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" "Queue" = "Transparent+3" "RenderType" = "Transparent" "IgnoreProjector" = "True" "PreviewType" = "Plane" }
        Pass
        {
            Name "Holy Shield Particle"
            Tags { "LightMode" = "UniversalForward" }
            Blend One OneMinusSrcAlpha
            ZWrite Off ZTest LEqual Cull Off

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma shader_feature_local_fragment _KIND_SPARK _KIND_WISP _KIND_FLASH _KIND_MOTE
            #pragma multi_compile_instancing
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"

            TEXTURE3D(_HSNoise); SAMPLER(sampler_HSNoise);
            CBUFFER_START(UnityPerMaterial)
                float _Kind, _Intensity;
            CBUFFER_END
            float4 _HSCamera;       // global. x: 1 = a depth texture is there
            float4 Noise4(float3 p) { return (SAMPLE_TEXTURE3D_LOD(_HSNoise, sampler_HSNoise, p * 0.25, 0) - 0.5) * 0.4 + 0.5; }

            struct Attributes { float4 positionOS : POSITION; float4 color : COLOR; float4 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };      // uv.z: age 0..1, uv.w: random number
            struct Varyings { float4 positionCS : SV_POSITION; float4 color : COLOR; float4 uv : TEXCOORD0; float fog : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };
            Varyings Vert(Attributes v)
            {
                Varyings o; UNITY_SETUP_INSTANCE_ID(v); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.positionCS = TransformObjectToHClip(v.positionOS.xyz); o.color = v.color; o.uv = v.uv; o.fog = ComputeFogFactor(o.positionCS.z); return o;
            }
            float3 Hot(float3 c, float heat) { heat = saturate(heat); return lerp(c, lerp(c, 1.0, 0.86), heat * heat); }

            half4 Frag(Varyings i) : SV_Target
            {
                float2 p = i.uv.xy * 2.0 - 1.0; float age = i.uv.z, id = i.uv.w, g = 0, heat = 0, cover = 0;
                #if defined(_KIND_WISP)
                    // torn plasma: a sheet that is eaten up from its edges
                    float4 w = Noise4(float3(p.x * 0.55, p.y * 0.9 - age * 0.8, id * 37.0)); float n = Noise4(float3(p.x * 0.75 + (w.y - 0.5) * 2.0, p.y * 2.3 + (w.z - 0.5) * 2.6 - age, id * 91.0)).x;
                    float body = smoothstep(1.0, 0.25, abs(p.y + (w.w - 0.5) * 1.1)) * smoothstep(-1.0, -0.35, p.x) * smoothstep(1.0, 0.1, p.x), eaten = lerp(0.40, 0.66, age);
                    float front = smoothstep(eaten, eaten + 0.05, n) * exp(-max(n - eaten - 0.05, 0.0) * 9.0); g = body * front * 1.2; heat = g * (1.0 - age * 0.8); cover = saturate(g * 0.35);
                #elif defined(_KIND_FLASH)
                    // the instant of contact: a hard white point and torn rays of very different length
                    float r = length(p); float2 q = p / max(r, 1e-3); float n = Noise4(float3(q * 4.2, id * 37.0 + age * 0.8)).x, far = smoothstep(0.44, 0.64, n), fade = exp(-age * 4.2) * (1.0 - age);
                    g = (exp(-r / (0.030 + 0.24 * far * far)) * (0.15 + 1.6 * far) + exp(-r * r * 150.0) * 5.0 + exp(-r * 13.0) * 1.1) * smoothstep(1.0, 0.55, r) * fade; heat = saturate(g * 0.9);
                #elif defined(_KIND_MOTE)
                    float r = length(p); g = (exp(-r * r * 22.0) * 1.6 + exp(-r * 5.0) * 0.22) * smoothstep(1.0, 0.6, r) * smoothstep(0.0, 0.15, age) * smoothstep(1.0, 0.55, age) * (0.65 + 0.35 * sin(age * (18.0 + 20.0 * id) + id * 40.0)); heat = g * 0.7;
                #else
                    g = exp(-p.y * p.y * 9.0) * smoothstep(-1.0, 0.6, p.x) * smoothstep(1.0, 0.75, p.x) * (1.0 - age) * (1.0 - age); heat = 1.0 - age * 1.6;
                #endif
                #if defined(_KIND_FLASH) || defined(_KIND_WISP)
                    // no hard cut where the plane meets the ground
                    if (_HSCamera.x > 0.5 && unity_OrthoParams.w < 0.5) { float eye = i.positionCS.w, scene = LinearEyeDepth(SampleSceneDepth(i.positionCS.xy / _ScaledScreenParams.xy), _ZBufferParams); float free = saturate((scene - eye) / (eye * 0.05)); g *= free; cover *= free; }
                #endif
                float3 light = Hot(i.color.rgb, heat) * (g * i.color.a * _Intensity); float alpha = cover * i.color.a;
                #if defined(FOG_LINEAR) || defined(FOG_EXP) || defined(FOG_EXP2)
                    float fog = saturate(ComputeFogIntensity(i.fog)); light *= fog; alpha *= fog;
                #endif
                return half4(light, alpha);
            }
            ENDHLSL
        }
    }
    FallBack Off
}
