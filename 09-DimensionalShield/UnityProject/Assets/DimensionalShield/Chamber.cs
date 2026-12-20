using System.Collections.Generic;
using UnityEngine;

namespace Dotmoss
{
    public sealed class Chamber : MonoBehaviour
    {
        public DimensionalShield shield;
        public Camera eye;
        public Material post;
        public bool replay = true;
        public bool technical;
        [System.NonSerialized] public bool splitFraming;
        public int width=540;
        RenderTexture mirror,hdr,display;
        Camera below;
        readonly List<DimensionalShield.Contact> active=new List<DimensionalShield.Contact>();
        readonly List<Volley.Bolt> incoming=new List<Volley.Bolt>();
        float clock;
        void Start()
        {
            if(!Application.isPlaying)return;
            shield.diagnosticMesh=technical;
            if(technical)shield.Build();
            Begin(width, Mathf.RoundToInt(width*16/9f));
        }
        void LateUpdate()
        {
            if(!Application.isPlaying)return;
            shield.timelineMode=replay;
            if(replay){
                clock=Mathf.Repeat(clock+Time.deltaTime,8);
                RenderFrame(clock*60);
            }else Draw(Time.time*60);
        }
        void OnGUI()
        {
            if(display && Event.current.type==EventType.Repaint)
            {
                float w=Mathf.Min(Screen.width,Screen.height*9/16f);
                GUI.DrawTexture(new Rect((Screen.width-w)/2,0,w,Screen.height),display,ScaleMode.ScaleToFit,false);
            }
        }
        RenderTexture Target(int w,int h,bool floating)
        {
            var rt=new RenderTexture(w,h,24,floating?RenderTextureFormat.ARGBHalf:RenderTextureFormat.ARGB32,RenderTextureReadWrite.Linear);
            rt.filterMode=FilterMode.Bilinear;
            rt.wrapMode=TextureWrapMode.Clamp;
            rt.Create();
            return rt;
        }
        public RenderTexture Display=>display;
        public void Begin(int w,int h)
        {
            shield.timelineMode=replay;
            eye.enabled=false;
            eye.fieldOfView=splitFraming?53:60;
            eye.nearClipPlane=.035f;
            eye.farClipPlane=110;
            eye.aspect=(float)w/h;
            eye.clearFlags=CameraClearFlags.SolidColor;
            eye.backgroundColor=Color.black;
            eye.allowHDR=true;
            eye.allowMSAA=false;
            below=new GameObject("Water reflection").AddComponent<Camera>();
            below.CopyFrom(eye); below.enabled=false;
            int scale=w>=1080?2:1;
            mirror=Target(w*scale/2,h*scale/2,true);
            hdr=Target(w*scale,h*scale,true);
            display=Target(w,h,false);
            below.targetTexture=mirror;
            eye.targetTexture=hdr;
        }
        public void RenderFrame(float frame)
        {
            frame=Mathf.Repeat(frame,480);
            Volley.Sample(shield,frame,active,incoming);
            Draw(frame);
        }
        public void Aim(float frame)
        {
            eye.transform.position=Volley.Eye(frame);
            eye.transform.LookAt(Volley.Look);
        }
        void Draw(float frame)
        {
            Aim(frame);
            Vector3 pos=eye.transform.position;pos.y=-pos.y;
            Vector3 look=Volley.Look;look.y=-look.y;
            below.transform.position=pos;below.transform.LookAt(look);
            float total=0;
            Vector2 first=Vector2.zero;
            foreach(var h in active)
            {
                float age=frame-h.frame;
                float strength=h.power*Mathf.Exp(-age*.117f);
                first+=h.point*strength;total+=strength;
            }
            foreach(var b in incoming)
            {
                float a=frame-b.hit.frame;
                if(a>=0)continue;
                float strength=b.hit.power*Mathf.Exp(a*.54f)*.4f;
                first+=b.hit.point*strength;total+=strength;
            }
            first/=Mathf.Max(total,.001f);
            Shader.SetGlobalFloat("_DSProcess",technical?1:0);
            Shader.SetGlobalFloat("_DSFilm",1);
            Shader.SetGlobalFloat("_DSClock",frame/60);
            Shader.SetGlobalFloat("_DSAssembly",shield.assembly);
            Shader.SetGlobalVector("_DSResponse",new Vector4(first.x,first.y,total,0));
            Shader.SetGlobalFloat("_DSMirror",1);
            Shader.SetGlobalTexture("_DSMosaic",Texture2D.blackTexture);
            if(!technical)below.Render();
            Shader.SetGlobalMatrix("_DSMirrorProj",below.projectionMatrix*below.worldToCameraMatrix);
            Shader.SetGlobalFloat("_DSMirror",0);
            Shader.SetGlobalTexture("_DSMosaic",mirror);
            eye.Render();
            Shader.SetGlobalFloat("_DSFilm",0);
            Shader.SetGlobalFloat("_DSProcess",0);
            var pyramid=new RenderTexture[5];
            RenderTexture previous=hdr;
            for(int i=0;i<5;i++){
                var r=RenderTexture.GetTemporary(hdr.width>>(i+1),hdr.height>>(i+1),0,RenderTextureFormat.ARGBHalf,RenderTextureReadWrite.Linear);
                r.filterMode=FilterMode.Bilinear;
                post.SetFloat("_Start",i==0?1:0);
                Graphics.Blit(previous,r,post,0);
                if(i>0)post.SetTexture("_Glow"+i,r);
                pyramid[i]=r;previous=r;
            }
            if(hdr.width>display.width)
            {
                var resolved=RenderTexture.GetTemporary(display.width,display.height,0,RenderTextureFormat.ARGBHalf,RenderTextureReadWrite.Linear);
                Graphics.Blit(hdr,resolved);
                Graphics.Blit(resolved,display,post,1);
                RenderTexture.ReleaseTemporary(resolved);
            }
            else Graphics.Blit(hdr,display,post,1);
            foreach(var r in pyramid)RenderTexture.ReleaseTemporary(r);
        }
        void OnDestroy()
        {
            if(below){if(Application.isPlaying)Destroy(below.gameObject);else DestroyImmediate(below.gameObject);}
            foreach(var rt in new[]{hdr,mirror,display})if(rt){rt.Release();if(Application.isPlaying)Destroy(rt);else DestroyImmediate(rt);}
        }
    }
}
