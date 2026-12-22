// VOID CANNON - black splinters torn along by the void: dark silhouettes in front of the glow. Opaque, closed formula of time.
Shader "DOTMOSS/Void Cannon/Shards"
{
    Properties
    {
        [MainColor] _BaseColor ("Colour", Color) = (0.012, 0.009, 0.016, 1)
        [HDR] _RimColor ("Rim Light", Color) = (0.72, 0.112, 1.6, 1)
        _Size ("Size", Range(0.1, 4)) = 1
        _Amount ("Amount", Range(0, 1)) = 1
    }
    SubShader
    {
        PackageRequirements { "com.unity.render-pipelines.universal": "17.0" }
        Tags { "RenderPipeline" = "UniversalPipeline" "RenderType" = "Opaque" "Queue" = "Geometry" "IgnoreProjector" = "True" "DisableBatching" = "True" }
        HLSLINCLUDE
        #pragma target 3.5
        #include "VoidCommon.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _BaseColor, _RimColor;
            float _Size, _Amount;
        CBUFFER_END

        float4 _VPTimes;            // shot, stop, first contact, last contact

        float Hash(float id, float seed)
        {
            uint h = (uint)(int)id * 747796405u + (uint)seed * 2891336453u + 1013904223u;
            h = ((h >> ((h >> 28u) + 4u)) ^ h) * 277803737u;
            h = (h >> 22u) ^ h;
            return (float)(h >> 8u) * (1.0 / 16777216.0);
        }
        float Hash(float id, float seed, float lo, float hi) { return lerp(lo, hi, Hash(id, seed)); }

        struct Attributes
        {
            float4 positionOS : POSITION;
            float3 normalOS : NORMAL;
            float2 id : TEXCOORD0;
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };

        struct Varyings
        {
            float4 positionCS : SV_POSITION;
            float3 normalWS : TEXCOORD0;
            float3 viewWS : TEXCOORD1;
            float fog : TEXCOORD2;
            UNITY_VERTEX_OUTPUT_STEREO
        };

        float3 Turn(float3 v, float3 a)
        {
            float3 s, c;
            sincos(a, s, c);
            v.yz = float2(v.y * c.x - v.z * s.x, v.y * s.x + v.z * c.x);
            v.xz = float2(v.x * c.y + v.z * s.y, v.z * c.y - v.x * s.y);
            v.xy = float2(v.x * c.z - v.y * s.z, v.x * s.z + v.y * c.z);
            return v;
        }

        Varyings Vert(Attributes v)
        {
            UNITY_SETUP_INSTANCE_ID(v);
            Varyings o = (Varyings)0;
            UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
            float id = v.id.x, t = VC_TIME, len = VC_LENGTH + 0.2;
            float per = len / Hash(id, 1, 3.2, 7.5), a = (t + 40.0) / per + Hash(id, 2), c = floor(a), pf = a - c, key = id + c * 997.0;
            float birth = t - pf * per, x = len * pf;
            float rho = Hash(key, 3, 0.52, 1.15) + 0.35 * ss(0.72, 1.0, pf), ang = Hash(key, 4, 0.0, 6.2832) + x * 0.45 - t * 0.8;
            float fade = ss(0.0, 0.18, pf) * ss(1.0, 0.80, pf) * step(_VPTimes.x, birth) * step(birth, _VPTimes.y) * step(Hash(id, 9), _Amount);
            float3 rot = float3(Hash(key, 6, 0.0, 6.28) + t * Hash(key, 7, -5.0, 5.0), Hash(key, 8, 0.0, 6.28) + t * 2.5, Hash(key, 11, 0.0, 6.28) + t * Hash(key, 10, -4.0, 4.0));
            float3 p = float3(x, rho * cos(ang), rho * sin(ang)) + Turn(v.positionOS.xyz, rot) * (Hash(key, 5, 0.016, 0.050) * fade * _Size);
            o.positionCS = float4(0.0, 0.0, -10.0, 1.0);
            if (fade < 0.01) return o;
            float3 w = TransformObjectToWorld(VoidFromBeam(p));
            o.positionCS = TransformWorldToHClip(w);
            o.normalWS = TransformObjectToWorldNormal(VoidFromBeam(Turn(v.normalOS, rot)));
            o.viewWS = GetWorldSpaceViewDir(w);
            o.fog = ComputeFogFactor(o.positionCS.z);
            return o;
        }
        ENDHLSL

        Pass
        {
            Name "VoidShards"
            Tags { "LightMode" = "UniversalForwardOnly" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            half4 Frag(Varyings IN) : SV_Target
            {
                float f = 1.0 - abs(dot(normalize(IN.normalWS), normalize(IN.viewWS)));
                float3 c = VoidTone(_BaseColor.rgb * 0.5 + _RimColor.rgb * (f * f * f * f));
                return half4(MixFog(c, IN.fog), 1.0);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            half4 Frag(Varyings IN) : SV_Target { return IN.positionCS.z; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormalsOnly"
            Tags { "LightMode" = "DepthNormalsOnly" }
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #pragma multi_compile_instancing
            half4 Frag(Varyings IN) : SV_Target { return half4(normalize(IN.normalWS), 0.0); }
            ENDHLSL
        }
    }
}
