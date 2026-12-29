Shader "Dotmoss/Seven/Air" {
SubShader {
    Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent-20" "RenderType"="Transparent"}
    Pass {
        Cull Back ZWrite Off Blend SrcAlpha OneMinusSrcAlpha
        HLSLPROGRAM
        #pragma target 4.5
        #pragma vertex vert
        #pragma fragment frag
        #include "CJ.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
        float4 frag(V i):SV_Target {
            float t=_Clock.x, age=_Clock.z;
            float2 uv=GetNormalizedScreenSpaceUV(i.pos);
            float2 d;float a;
            if(_Form.x<0){
                float r=length(i.p.xz);
                a=bell(r-age*.785,.096)*exp(-age*1.3)*(1-smoothstep(.86,1,r));
                d=float2(i.p.x,i.p.z*.53)*sin((r-age*.785)*51)*.072;
            }else{
                float2 s=shaft(i.p);
                float z=s.y*_Form.y;
                a=bell(abs(s.x)-3.45,1.24)*_Clock.w*step(s.y,_Form.x)*step(0,s.y);
                d=float2(sin(z*.71+11*t),cos(z*.81+9*t))*.014;
            }
            clip(a-.006);
            d*=a*_Grade.w;
            float3 c=SampleSceneColor(saturate(uv+d));
            if(_Grade.x>1.5){c.r=SampleSceneColor(saturate(uv+d*1.1)).r;c.b=SampleSceneColor(saturate(uv+d*.9)).b;}
            return float4(c,saturate(a*2*_Grade.w));
        }
        ENDHLSL
    }
}
}
