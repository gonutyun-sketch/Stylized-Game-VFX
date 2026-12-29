Shader "Dotmoss/Seven/Seal" {
SubShader {
    Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" "RenderType"="Transparent"}
    Pass {
        Cull Off ZWrite Off Blend One OneMinusSrcAlpha
        HLSLPROGRAM
        #pragma target 4.5
        #pragma vertex vert
        #pragma fragment frag
        #include "CJ.hlsl"
        
        float4 frag(V i):SV_Target {
            float t=_Clock.x, age=_Clock.z;
            float2 p=i.p.xz*1.16;
            float r=length(p); float dt=_Form.y;
            float a=_Form.x*(r<.715?-1.63:1);
            float2 u=spin(p,-a);
            float phi=atan2(u.y,u.x)/6.283185+.5;
            float run=bell(frac(3*phi-t*.68+.5)-.5,.09);
            float reveal=smoothstep(0,.11,dt*2.54-(r<.715?.56*r+.43*frac(phi*3):.71*phi));
            float w=clamp(fwidth(r),.002,.04);
            float2 tex=spin(p*(1+.009*_Grade.w*_Form.w*sin(t*12+35*r)*bell(r-.94,.16)),-a)/2.048+.5;
            float ink=SAMPLE_TEXTURE2D_GRAD(_Ink,sampler_Ink,tex,ddx(p)/2.048,ddy(p)/2.048).r*step(r,1.012);
            float3 c=_Tint.rgb;
            float g=_Form.z*_Grade.y;
            float pin=bell(r-.852,w+.018)*bell(frac(phi*12+.5)-.5,.039);
            float glow=bell(r-.975,.021+w)*.22+bell(r-.97,.076)*.086;
            float3 lum=(c+.14*ink*ink)*(ink*(1.48+.81*run)+glow)+pin*(c+.38)*2.9;
            lum+=c*bell(r-.962,.004+w*.32)*(.46+run)+c*bell(r-1-dt*.35,.012)*1.85;
            lum+=c*bell(r-frac(1.1-t*.85),.023)*_Form.w*.125;
            lum+=c*bell(r,.11)*2.68;
            float cover=saturate(g*.83)*smoothstep(.0,.15,dt)*(1-smoothstep(.88,1.,r));
            return float4(lum*g*reveal,cover*.83);
        }
        ENDHLSL
    }
}
}
