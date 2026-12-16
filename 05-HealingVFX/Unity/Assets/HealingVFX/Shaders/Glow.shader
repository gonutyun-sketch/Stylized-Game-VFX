Shader "Dotmoss/HealingVFX/Glow"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent+12" }
        Pass
        {
            Tags { "LightMode"="SRPDefaultUnlit" }
            Blend One One
            ColorMask RGB
            ZWrite Off
            ZTest LEqual
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _BuffColor;
                float _Pulse;
            CBUFFER_END
            struct Input { float3 p : POSITION; float4 color : COLOR; };
            struct Pixel { float4 pos : SV_POSITION; float3 world : TEXCOORD0; float2 kindAlpha : TEXCOORD1; };
            Pixel vert(Input v)
            {
                Pixel o;
                o.world = TransformObjectToWorld(v.p);
                o.pos = TransformWorldToHClip(o.world);
                o.kindAlpha = v.color.ra;
                return o;
            }
            half4 frag(Pixel i) : SV_Target
            {
                float id = round(i.kindAlpha.x * 10.2);
                float3 n = SafeNormalize(cross(ddx(i.world),ddy(i.world)));
                float3 v = GetWorldSpaceNormalizeViewDir(i.world);
                float edge = pow(1.0 - saturate(abs(dot(n,v))),2.0);
                float shine = pow(saturate(abs(dot(n,SafeNormalize(v + float3(.32,.78,-.2))))),22);
                float filament = step(4.5,id) * (1.0-step(7.5,id));
                float core = 1.0 - step(.5,abs(id - 3));
                float film = 1.0 - step(.5,abs(id - 4));
                float3 col = _BuffColor.rgb * (.33 + edge*.6 + core*.38 + filament*.73);
                col += float3(1,.94,.73) * (.023 + .09 * shine + filament*.21 + core*.19);
                col *= (1.0-.47*film)*lerp(1.0,.42,step(7.5,id));
                return half4(col * i.kindAlpha.y * _Pulse, 0);
            }
            ENDHLSL
        }
    }
}
