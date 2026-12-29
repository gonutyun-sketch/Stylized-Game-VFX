using UnityEngine;
using UnityEngine.Events;
using UnityEngine.Rendering;

namespace Dotmoss.Seven
{
    [DisallowMultipleComponent]
    public sealed class CelestialJudgment : MonoBehaviour
    {
        public enum Part { Full, Charge, Beam, Impact, MagicCircle }
        public enum Tier { Low, Medium, High }
        public Part part;
        public Tier quality = Tier.High;
        public bool playOnEnable=true, loop;
        [Header("Upper array")]
        [Range(1,24)] public int circleCount=7;
        public Color[] elements = Palette();
        public float radius=6.42f, spacing=1.11f, height=22.4f, rotationSpeed=1f;
        [Header("Seconds and speed multipliers")]
        public float creationSpeed=1, chargeTime=4.3f, convergenceSpeed=1, duration=2.5f;
        [Header("Energy")]
        public float beamWidth=.60f, brightness=1, plasma=1, waveRadius=16;
        public bool distortion=true;
        [Range(0,2)] public float distortionStrength=1;
        [Range(0,2)] public float particleDensity=1;
        public float lightIntensity=1, effectScale=1;
        [Tooltip("External camera rigs can read ShakeOffset. No camera is acquired or modified.")]
        public bool shake;
        [Range(0,2)] public float shakeStrength=1;
        public UnityEvent onCharge=new UnityEvent(), onCast=new UnityEvent(),
            onPeak=new UnityEvent(), onEnd=new UnityEvent();
        [Header("Shared resources")]
        public Texture2D[] plates;
        public Mesh plane, hull;
        public Material seal, column, shock, air, motes;
        public Light flash;
        public bool Playing { get; private set; }
        public float Elapsed { get; private set; }
        public Vector3 ShakeOffset { get; private set; }
        public float CastTime => part==Part.Beam || part==Part.Impact ? 0 : 2.5f/creationSpeed+chargeTime+.2f;
        public float HitTime => part==Part.Impact ? 0 : CastTime+.15f;
        public float Length => part==Part.Impact ? 2.5f : CastTime+((part==Part.Charge || part==Part.MagicCircle)?0:duration)+2.5f;
        public bool Holding => waiting && Elapsed>=CastTime-.202f;
        bool waiting,cast,hit;
        MaterialPropertyBlock block;
        static readonly float[] radii={1,.921f,.846f,.855f,.757f,.72f,.565f};
        static readonly float[] births={.50f,.95f,1.3333f,1.6667f,1.95f,2.1833f,2.3667f};
        static readonly int Clock=Shader.PropertyToID("_Clock"), Form=Shader.PropertyToID("_Form"),
            Ink=Shader.PropertyToID("_Ink"), Tint=Shader.PropertyToID("_Tint"),
            Fx=Shader.PropertyToID("_Fx"), Spectrum=Shader.PropertyToID("_Spectrum"),
            Grade=Shader.PropertyToID("_Grade"), Matrix=Shader.PropertyToID("_Frame");
        readonly Vector4[] colors=new Vector4[7];
        public static Color[] Palette() => new[]{new Color(1,.06f,.012f),new Color(1,.54f,.055f),new Color(.047f,.25f,1),new Color(.079f,.86f,1),new Color(.01f,.75f,.235f),new Color(.38f,.06f,.98f),new Color(1,.976f,.89f)};
        public static float Valid(float v,float fallback,float min,float max) => float.IsFinite(v)?Mathf.Clamp(v,min,max):fallback;
        public void Validate()
        {
            circleCount=Mathf.Clamp(circleCount,1,24);
            if ((uint)quality>2) quality=Tier.Medium;
            if ((uint)part>4) part=Part.Full;
            height=Valid(height,22.4f,2,100);
            radius=Valid(radius,6.42f,.2f,40);
            spacing=Valid(spacing,1.11f,.01f,10);
            rotationSpeed=Valid(rotationSpeed,1,-5,5);
            creationSpeed=Valid(creationSpeed,1,.25f,5);
            chargeTime=Valid(chargeTime,4.3f,.25f,30);
            convergenceSpeed=Valid(convergenceSpeed,1,.25f,4);
            duration=Valid(duration,2.5f,.25f,60);
            beamWidth=Valid(beamWidth,.6f,.05f,5);
            brightness=Valid(brightness,1,0,8);
            plasma=Valid(plasma,1,0,4);
            waveRadius=Valid(waveRadius,16,.5f,80);
            distortionStrength=Valid(distortionStrength,1,0,2);
            particleDensity=Valid(particleDensity,1,0,2);
            lightIntensity=Valid(lightIntensity,1,0,8);
            shakeStrength=Valid(shakeStrength,1,0,2);
            effectScale=Valid(effectScale,1,.01f,100);
            if(elements==null||elements.Length!=7) {
                var a=Palette();
                if(elements!=null)System.Array.Copy(elements,a,Mathf.Min(7,elements.Length));
                elements=a;
            }
            for(int i=0;i<7;i++) {
                var c=elements[i];
                elements[i]=new Color(Valid(c.r,1,0,1),Valid(c.g,1,0,1),Valid(c.b,1,0,1),1);
            }
        }
        void OnValidate()=>Validate();
        void OnEnable(){ if(playOnEnable) Play(); }
        void OnDisable()=>ResetEffect();
        void StartSequence(bool hold){
            Validate(); ResetEffect(); Playing=true;
            waiting=hold && part==Part.Full;
            if(CastTime>0)onCharge.Invoke();
            else {cast=true;onCast.Invoke();if(part==Part.Impact){hit=true;onPeak.Invoke();}}
        }
        public void Play()=>StartSequence(false);
        public void Charge()=>StartSequence(true);
        public void Cast(){
            if(part!=Part.Full){Play();return;}
            if(!Playing || cast) StartSequence(false);
            waiting=false;Elapsed=CastTime;cast=true;onCast.Invoke();
        }
        public void Stop(){bool send=Playing;ResetEffect();if(send)onEnd.Invoke();}
        public void ResetEffect(){
            Playing=waiting=cast=hit=false;Elapsed=0;ShakeOffset=Vector3.zero;
            if(flash)flash.enabled=false;
        }
        public void SetIntensity(float value){brightness=value;Validate();}
        public void SetScale(float value){effectScale=value;Validate();}
        public void SetCircleCount(int count){circleCount=count;Validate();}
        public void SetElementColor(int slot,Color value){Validate();if((uint)slot<7){elements[slot]=value;Validate();}}
        public void SetQuality(Tier tier){quality=tier;Validate();}
        // Preview and deterministic simulation. Seeking does not emit events.
        public void Seek(float seconds){
            Validate();Elapsed=Valid(seconds,0,0,Length);
            waiting=false; cast=Elapsed>=CastTime;hit=Elapsed>=HitTime;
            Playing=Elapsed<Length;
            if(!Playing)ResetEffect();
        }
        public int Count => part==Part.MagicCircle?1:circleCount;
        public float Span(float at){
            float start=2.5f/creationSpeed;
            float u=Mathf.Clamp01((at-start)/chargeTime);
            float gather=1-Mathf.Pow(1-u,convergenceSpeed);
            float max=Mathf.Min(height*.298f,spacing*(Count-1));
            return max*(1-.266f*Mathf.SmoothStep(0,1,gather));
        }
        public bool paused;
        void LateUpdate(){
            if(!Playing)return;
            Validate();
            if(!paused){
                Elapsed+=Time.deltaTime;
                if(waiting)Elapsed=Mathf.Min(Elapsed,CastTime-.201f);
                if(!cast && Elapsed>=CastTime && part==Part.Full){cast=true;onCast.Invoke();}
                if(!Playing)return;
                if(!hit && Elapsed>=HitTime && (part==Part.Full || part==Part.Beam)){hit=true;onPeak.Invoke();}
                if(!Playing)return;
                if(Elapsed>=Length){Stop();if(loop && isActiveAndEnabled)Play();else return;}
            }
            Draw();
        }
        static float Smooth(float t)=>Mathf.SmoothStep(0,1,Mathf.Clamp01(t));
        void Submit(Material mat,Mesh geometry,Matrix4x4 matrix){
            var p=new RenderParams(mat){matProps=block,layer=gameObject.layer,shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false,lightProbeUsage=LightProbeUsage.Off};
            Graphics.RenderMesh(p,geometry,0,matrix);
        }
        void Draw(){
            if(block==null)block=new MaterialPropertyBlock();
            block.Clear();
            float t=Elapsed,start=2.5f/creationSpeed, fire=t-CastTime,age=t-HitTime;
            bool rings=part==Part.Full||part==Part.MagicCircle||part==Part.Charge;
            bool beam=part==Part.Full||part==Part.Beam;
            bool impact=part==Part.Full||part==Part.Impact;
            float power=beam && fire>=0 ? 1-Smooth((fire-duration)/.86f):0;
            float q=Smooth((t-start)/chargeTime);
            float rest=beam?Smooth((fire+.29f)/.09f)*(1-Smooth(fire/.028f)):0;
            float fade=Length-t;
            float span=Span(t), low=height-span;
            float top=rings?low:height;
            var basis=transform.localToWorldMatrix*Matrix4x4.Scale(Vector3.one*effectScale);
            for(int j=0;j<7;j++)colors[j]=elements[j];
            block.SetVectorArray(Spectrum,colors);
            block.SetVector(Clock,new Vector4(t,fire,impact?age:-10,power));
            block.SetVector(Grade,new Vector4((int)quality,brightness,plasma,distortion?distortionStrength:0));
            block.SetVector(Fx,new Vector4(top,beamWidth,waveRadius,Mathf.Min(1,fade*1.6f)));
            float flashTime=age>=0?Mathf.Exp(-age*5):0;
            if(rings){
                for(int i=0;i<Count;i++){
                    float v=Count==1?0:i/(float)(Count-1);
                    int k=i%7;
                    float birth=(Count==7?births[i]:(Count==1?0:.5f+1.86f*Mathf.Pow(v,.72f)))/creationSpeed;
                    float dt=(t-birth)*creationSpeed;
                    float alpha=Smooth((fade-.65f+v*1.18f-.99f)/.68f);
                    if(dt<0 || alpha<=0)continue;
                    float r=radius*radii[k]*(1-Mathf.Pow(1-Mathf.Clamp01(dt/.315f),3));
                    if(r<.001f)continue;
                    float phase=(Mathf.Min(t,CastTime-.2f)-(CastTime-.2f))*.22f+1.34f*(q*q-1)+1.84f*(Mathf.Pow(q,9)-1)+Mathf.Max(0,fire)*.53f;
                    phase*=rotationSpeed*((i%2==0)?1:-1)*(1+.126f*k);
                    float pulse=Mathf.Pow(Mathf.Max(0,Mathf.Cos(6*t+q*q*9-v*5)),12);
                    float gain=(1-.65f*rest)*(1+.35f*q+.56f*pulse+1.68f*Mathf.Exp(-Mathf.Abs(fire)*17))*alpha;
                    block.SetVector(Form,new Vector4(phase,dt,gain,q));
                    block.SetVector(Tint,elements[k]);block.SetTexture(Ink,plates[k]);
                    Submit(seal,plane,basis*Matrix4x4.TRS(Vector3.up*(height-v*span),Quaternion.identity,new Vector3(r*1.16f,1,r*1.16f)));
                }
            }
            if(beam && power>0 || rings && span>.01f && fade>1){
                float bottom=power>0?top*(1-Mathf.Clamp01(fire/.15f)):top;
                float high=rings?height:top;
                float reach=Mathf.Max(.01f,high-bottom);
                float w=beamWidth*5.5f;
                block.SetVector(Form,new Vector4((top-bottom)/reach,reach/beamWidth,q*(1-rest),rings?Smooth((t-.6f)/2)*Smooth(fade-1):0));
                var shaft=basis*Matrix4x4.TRS(Vector3.up*bottom,Quaternion.identity,new Vector3(w,reach,w));
                if(distortion && distortionStrength>0 && power>0)Submit(air,hull,shaft);
                Submit(column,hull,shaft);
            }
            if(impact && age>=0 && age<2.5f){
                var ground=basis*Matrix4x4.TRS(Vector3.up*.046f,Quaternion.identity,new Vector3(waveRadius,1,waveRadius));
                block.SetVector(Form,new Vector4(-1,0,0,0));
                if(distortion && distortionStrength>0)Submit(air,plane,ground);
                Submit(shock,plane,ground);
            }
            int count=Mathf.RoundToInt(particleDensity*(quality==Tier.Low?480:quality==Tier.Medium?1152:2304));
            if(count>0){
                block.SetMatrix(Matrix,basis);
                block.SetVector(Form,new Vector4(rings?radius:0,span,rings?Smooth(t/.6f):0,impact?1:0));
                var rp=new RenderParams(motes){matProps=block,layer=gameObject.layer,shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false,
                   worldBounds=new Bounds(transform.position,Vector3.one*(height+radius*2+waveRadius*2)*effectScale*transform.lossyScale.magnitude*2)};
                Graphics.RenderMeshPrimitives(rp,plane,0,count);
            }
            float kick=(beam && fire>=0?Mathf.Exp(-fire*12)*.42f:0)+(impact?flashTime:0);
            ShakeOffset=shake?new Vector3(Mathf.Sin(t*81),Mathf.Cos(t*63),Mathf.Sin(t*43))*(kick*.16f+q*.003f*(1-rest))*shakeStrength*Smooth(fade):Vector3.zero;
            if(flash){
                float amount=(power*.64f+(impact?flashTime*3.1f:0)+(rings?.19f*q:0))*lightIntensity*Smooth(fade);
                flash.enabled=amount>.002f && quality!=Tier.Low;
                flash.intensity=amount*(quality==Tier.High?36:18);
                flash.transform.localPosition=Vector3.up*(impact && age>=0?1.45f:top)*effectScale;
                flash.range=effectScale*(quality==Tier.High?12:8);
            }
        }
    }
}
