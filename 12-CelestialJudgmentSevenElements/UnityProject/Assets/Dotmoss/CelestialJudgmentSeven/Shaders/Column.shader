Shader "Dotmoss/Seven/Column" {
SubShader {
    Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent+20" "RenderType"="Transparent"}
    Pass {
        Cull Back ZWrite Off Blend One One
        HLSLPROGRAM
        #pragma target 4.5
        #pragma vertex vert
        #pragma fragment frag
        #include "CJ.hlsl"
        
        float4 frag(V i):SV_Target {
            float t=_Clock.x, age=_Clock.z;
            float2 uv=shaft(i.p);
            float x=uv.x,y=uv.y;
            clip(min(y,1-y)+.006);
            float z=y*_Form.y;
            float power=_Clock.w*step(y,_Form.x+.001);
            float d=abs(x)-(.103+.897*power);
            float3 col=0;
            float width=max(.028,fwidth(x)*.55);
            if(power>0){
                col=float3(5,5.3,5.7)*(1-smoothstep(-.18,.07,d))+.76*bell(d,.19)+float3(.19,.26,.42)*bell(d,.75);
                col+=float3(.14,.18,.26)*bell(x,3.3);
                col+=bell(y-_Form.x,.028)*bell(x,3.6)*1.38;
            }
            int strands=_Grade.x<.5?4:(_Grade.x<1.5?7:14);
            float3 plasma=0;
            [loop] for(int j=0;j<strands;j++){
                float a=j*.8975979+z*.414+t*5.41+.21*sin(z*.34+t*3.7)+(j>=7?.24:0);
                float n=wind(z*1.05+t*11+j*27)-.5;
                float sx=sin(a)*(2.4+.59*sin(z*.34+t*8+j)+n*.31+(j>=7?.32:0));
                float h=x-sx*lerp(.49*_Form.z+.08,power,power);
                float k=bell(h,width+.042)*2.16+bell(h,.28)*.46+bell(h,.69)*.104;
                plasma+=hue(j)*k*(.61+.39*cos(a))*(.88+.62*n);
            }
            if(_Grade.x>.5){
                [unroll]for(int l=0;l<3;l++){
                    float b=z*2.9+t*7+l*43;
                    float arc=(3.24+sin(z*.88+t*9+l)+1.59*(wind(b)-.5)+.62*(wind(b*4)-.5))*(l==1?-1.:1.);
                    float mask=pow(saturate(sin(.53*z+t*9+l*1.77)+.1),4);
                    plasma+=lerp(hue(2+l),1,.4)*mask*bell(x-arc,width+.025)*1.76;
                }
            }
            float connect=_Form.w*(.16+.71*_Form.z);
            float3 flow=plasma*_Grade.z+float3(.95,.92,1)*bell(x,.09+width)*1.62;
            float3 v=power>0 ? (col+plasma*_Grade.z*smoothstep(-.11,.15,d))*power : flow*connect;
            return float4(v*_Grade.y*_Fx.w,0);
        }
        ENDHLSL
    }
}
}
