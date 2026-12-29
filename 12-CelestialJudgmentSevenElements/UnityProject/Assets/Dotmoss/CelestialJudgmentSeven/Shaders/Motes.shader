Shader "Dotmoss/Seven/Motes" {
SubShader {
    Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent+30" "RenderType"="Transparent"}
    Pass {
        Cull Off ZWrite Off Blend One One
        HLSLPROGRAM
        #pragma target 4.5
        #pragma vertex spark
        #pragma fragment frag
        #include "CJ.hlsl"
        V spark(Input v,uint id:SV_InstanceID){
            V o;
            float t=_Clock.x,age=_Clock.z;
            float a=hash(id+1)*6.28318,k=hash(id+387),j=hash(id+1768),l=hash(id+703);
            float3 p;float m;float r;float3 c=hue(id%7);
            float trail=1.9;
            if(id%4==0 || (age<0 && _Clock.w==0)){
                float u=frac(t*(.42+.46*j)+l);
                a+=u*1.47;
                r=_Form.x*(.76+.93*k)*(1-u*u);
                p=float3(cos(a)*r,_Fx.x+_Form.y*j+(k-.5)*(1-u)*5,sin(a)*r);
                m=_Form.z*4*u*(1-u)*step(.01,_Form.x);
            }else if(id%4==1 || _Form.w==0){
                float u=frac(t*(1.82+1.66*j)+l);
                r=_Fx.y*(1.53+2.32*k);a+=u*1.53;
                p=float3(cos(a)*r,_Fx.x*(1-u),sin(a)*r);
                m=_Clock.w*4*u*(1-u)*step(u,_Clock.y/.15);
                trail=6.2+j*5;
            }else{
                float u=saturate((age-.19*k)/(.65+1.46*l));
                r=_Fx.z*u*(.41+.65*j);
                p=float3(cos(a)*r,.044+u*(1-u)*(id%3==0?23*k*k:2*k),sin(a)*r);
                m=smoothstep(0,.08,u)*(1-smoothstep(.34,1,u))*_Form.w;
                c=lerp(float3(1,.34,.044),1,j*.72);
                trail=2.9;
            }
            float3 w=mul(_Frame,float4(p,1)).xyz;
            float3 view=TransformWorldToView(w);
            float2 local=v.pos.xz;
            float size=length(mul((float3x3)_Frame,float3(1,0,0)))*(.026+.064*pow(k,5));
            view.xy+=local*float2(1,trail)*size;
            o.pos=mul(UNITY_MATRIX_P,float4(view,1));o.p=float3(local,0);o.rgb=c*m*(.56+3.67*j*j);
            return o;
        }
        float4 frag(V i):SV_Target {
            float t=_Clock.x, age=_Clock.z;
            float2 u=i.p.xy;
            return float4(i.rgb*pow(saturate(1-dot(u,u)),2)*_Grade.y*_Fx.w,0);
        }
        ENDHLSL
    }
}
}
