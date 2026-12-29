Shader "Dotmoss/Seven/Grid" {
SubShader {
    Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Geometry" "RenderType"="Opaque"}
    Pass {
        Cull Off ZWrite On Blend One Zero
        HLSLPROGRAM
        #pragma target 4.5
        #pragma vertex vert
        #pragma fragment frag
        #include "CJ.hlsl"
        #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        float4 frag(V i):SV_Target {
            float t=_Clock.x, age=_Clock.z;
            float2 p=i.p.xz*57;
            float2 f=max(fwidth(p),.0001);
            float2 g=abs(frac(p+.5)-.5);
            float2 k=(1-smoothstep(0.,f+.004,g))*saturate(.009/f+.21)*(1-smoothstep(.13,.86,f));
            float l=max(k.x,k.y);
            float3 ground=float3(.012,.016,.024)+l*float3(.093,.112,.148);
            float3 w=TransformObjectToWorld(i.p);
            uint n=GetAdditionalLightsCount();
            for(uint j=0;j<n;j++){Light lt=GetAdditionalLight(j,w);ground+=lt.color*lt.distanceAttenuation*saturate(lt.direction.y)*(.075+l*.21);}
            return float4(lerp(float3(.003,.005,.011),ground,exp(-dot(p,p)*.0024)),1);
        }
        ENDHLSL
    }
}
}
