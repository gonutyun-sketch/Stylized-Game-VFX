Shader "Dotmoss/HealingVFX/Aura"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+7" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            Blend One One
            ColorMask RGB
            ZWrite Off
            ZTest LEqual
            Cull Back
            Offset -1, -1
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _BuffColor;
                float4 _Pulse;
                float4 _Vertical;
            CBUFFER_END
            struct Input { float3 p : POSITION; float3 n : NORMAL; };
            struct Pixel { float4 pos : SV_POSITION; float3 world : TEXCOORD0; float3 n : TEXCOORD1; };
            Pixel vert(Input v)
            {
                Pixel o;
                o.n = TransformObjectToWorldNormal(v.n);
                o.world = TransformObjectToWorld(v.p);
                o.pos = TransformWorldToHClip(o.world + o.n*.0009);
                return o;
            }
            half4 frag(Pixel i) : SV_Target
            {
                float3 v = GetWorldSpaceNormalizeViewDir(i.world);
                float rim = pow(1.0-saturate(dot(SafeNormalize(i.n),v)),2.35);
                float h = dot(_Vertical,float4(i.world,1));
                float band = 1.0-smoothstep(0.0,.22,abs(h - (1.65*_Pulse.x-.22)));
                float3 color = _BuffColor.rgb*(.048+.79*rim+.17*band);
                return half4((color + .09*rim*rim)*_Pulse.y,0);
            }
            ENDHLSL
        }
    }
}
