Shader "Dotmoss/Seven/Shock" {
SubShader {
    Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent+5" "RenderType"="Transparent"}
    Pass {
        Cull Off ZWrite Off Blend One One
        HLSLPROGRAM
        #pragma target 4.5
        #pragma vertex vert
        #pragma fragment frag
        #include "CJ.hlsl"
        
        float4 frag(V i):SV_Target {
            float t=_Clock.x, age=_Clock.z;
            float r=length(i.p.xz);
            float a=atan2(i.p.z,i.p.x);
            float b=age*1.74;
            float n=.021*sin(13*a+11*t)+.013*sin(23*a-13*t);
            float w=max(.004,fwidth(r)*.62);
            float3 white=float3(1,.937,.83), gold=float3(1,.42,.071);
            float3 col=white*bell(r-b,w+.003)*4+gold*bell(r-age*.98+n*.55,w+.035)*1.6;
            if(_Grade.x>.5)col+=white*bell(r-age*.66+n,w+.008)*1.36;
            if(_Grade.x>1.5)col+=gold*bell(r-age*.50+n*.8,.062)*(.54+.36*sin(89*r-t*21));
            col*=exp(-age*1.41)*(1-smoothstep(.78,.985,r));
            col+=gold*bell(r,.23)*exp(-age*3)*4+white*bell(r,.126)*2.63*exp(-age*1.5);
            return float4(col*_Grade.y*_Fx.w,0);
        }
        ENDHLSL
    }
}
}
