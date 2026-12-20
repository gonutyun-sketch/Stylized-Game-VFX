using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using System;
using System.IO;
using System.Linq;
using System.Diagnostics;
using Debug=UnityEngine.Debug;
namespace Dotmoss.Editor
{
    public static partial class Film
    {
        const string Root="Assets/DimensionalShield/";
        const string ScenePath=Root+"Sanctuary.unity";
        static string Folder=>Environment.GetEnvironmentVariable("DS_FOLDER")??"Shots";
        static Material MaterialOf(string name,string shaderName,int queue=-1)
        {
            string path=Root+name+".mat";
            var shader=Shader.Find(shaderName);
            if(!shader)throw new Exception(shaderName);
            var m=AssetDatabase.LoadAssetAtPath<Material>(path);
            if(!m){m=new Material(shader);AssetDatabase.CreateAsset(m,path);}
            m.shader=shader;
            if(queue>0)m.renderQueue=queue;
            EditorUtility.SetDirty(m);
            return m;
        }
        [MenuItem("Dotmoss/Build demonstration scene")]
        public static void Build()
        {
            var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var noise=AssetDatabase.LoadAssetAtPath<Texture2D>(Root+"Field.asset");
            if(!noise){
                noise=new Texture2D(256,256,TextureFormat.RGBA32,true,true);
                var colors=new Color32[256*256];
                var rng=new System.Random(2349);
                for(int i=0;i<colors.Length;i++)colors[i]=new Color32((byte)rng.Next(256),(byte)rng.Next(256),(byte)rng.Next(256),255);
                noise.SetPixels32(colors);noise.Apply();noise.wrapMode=TextureWrapMode.Repeat;
                AssetDatabase.CreateAsset(noise,Root+"Field.asset");
            }
            var obj=new GameObject("Dimensional Shield");
            var effect=obj.AddComponent<DimensionalShield>();
            effect.noise=noise;
            effect.surface=MaterialOf("Well","Dotmoss/Dimensional Shield",3000);
            effect.fragments=MaterialOf("Vanes","Dotmoss/Dimensional Shield",3001);
            effect.ornaments=MaterialOf("Meridians","Dotmoss/Dimensional Shield",3002);
            effect.surface.SetFloat("_Mode",0);
            effect.fragments.SetFloat("_Mode",1);
            effect.ornaments.SetFloat("_Mode",2);
            effect.streaks=MaterialOf("Wake","Dotmoss/Ink in flight",3020);
            PrefabUtility.SaveAsPrefabAssetAndConnect(obj,Root+"DimensionalShield.prefab",InteractionMode.AutomatedAction);
            obj.transform.SetPositionAndRotation(Volley.Center,Volley.Facing);
            effect.quality=DimensionalShield.Detail.Film;
            PrefabUtility.RecordPrefabInstancePropertyModifications(effect);
            var c=new GameObject("Camera").AddComponent<Camera>();c.enabled=false;
            c.fieldOfView=60;
            var stage=GameObject.CreatePrimitive(PrimitiveType.Cube);
            UnityEngine.Object.DestroyImmediate(stage.GetComponent<Collider>());
            stage.name="Sanctuary";stage.transform.localScale=Vector3.one*64;
            var sanctum=MaterialOf("Arcade","Dotmoss/Tidal sanctuary");
            sanctum.SetTexture("_Grain",noise);
            stage.GetComponent<Renderer>().sharedMaterial=sanctum;
            var show=new GameObject("Eight second loop").AddComponent<Chamber>();
            show.shield=effect; show.eye=c;show.Aim(0);
            show.post=MaterialOf("Optics","Hidden/Dotmoss/Optics");
            AssetDatabase.SaveAssets();
            EditorSceneManager.SaveScene(scene,ScenePath);
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(ScenePath,true)};
        }
        static Chamber Open(int w,bool technical=false,bool split=false)
        {
            Directory.CreateDirectory(Folder);
            EditorSceneManager.OpenScene(ScenePath);
            var show=UnityEngine.Object.FindAnyObjectByType<Chamber>();
            show.technical=technical;
            show.shield.diagnosticMesh=technical;
            show.splitFraming=split;
            show.Begin(w,split?w*8/9:w*16/9);
            show.shield.quality=DimensionalShield.Detail.Film;
            show.RenderFrame(0);
            foreach(var name in new[]{"Fold","Sparks","Sanctum","Optics"}){
                var sh=AssetDatabase.LoadAssetAtPath<Shader>(Root+name+".shader");
                foreach(var e in ShaderUtil.GetShaderMessages(sh))Debug.Log(name+" "+e.line+" "+e.message);
                if(ShaderUtil.ShaderHasError(sh))throw new Exception("Shader error "+name);
            }
            return show;
        }
        static Texture2D Buffer(int w)=>new Texture2D(w,w*16/9,TextureFormat.RGB24,false,true);
        static void Read(Chamber c,Texture2D image,float f)
        {
            c.RenderFrame(f);
            RenderTexture.active=c.Display;
            image.ReadPixels(new Rect(0,0,image.width,image.height),0,0,false);
            RenderTexture.active=null;
        }
        public static void Inspect()
        {
            Build();
            var c=Open(540);
            var buf=Buffer(540);
            foreach(int f in new[]{0,23,88,119,124,199,250,380,441}){
                Read(c,buf,f);
                File.WriteAllBytes(Path.Combine(Folder,f+".png"),buf.EncodeToPNG());
            }
            Debug.Log("Inspection finished");
        }
        [MenuItem("Dotmoss/Render 540 preview")]
        public static void Preview()=>Encode(540);
        [MenuItem("Dotmoss/Render 1080 master")]
        public static void Master()=>Encode(1080);
        [MenuItem("Dotmoss/Render wireframe")]
        public static void ProcessPanel()=>Encode(1080,true);
        [MenuItem("Dotmoss/Render split comparison")]
        public static void Split()
        {
            Encode(1080,true,true);
        }
        public static void CompareCheck()
        {
            var c=Open(1080,true,true);
            var buf=new Texture2D(1080,960,TextureFormat.RGB24,false,true);
            foreach(int frame in new[]{0,125,199,380}){
                foreach(bool mode in new[]{true,false}){
                    c.technical=mode; Read(c,buf,frame);
                    File.WriteAllBytes(Path.Combine(Folder,frame+(mode?"_tech.png":"_film.png")),buf.EncodeToPNG());
                }
            }
            Debug.Log("PASS comparison sample");
        }
        static void Encode(int w,bool technical=false,bool split=false)
        {
            var c=Open(w,technical,split);
            var buf=split?new Texture2D(w,w*8/9,TextureFormat.RGB24,false,true):Buffer(w);
            var filename=split?"DIMENSIONAL_SHIELD_Process_Final_1080x1920_60FPS_Silent.mp4":
               technical?"DIMENSIONAL_SHIELD_Process_1080x1920_60FPS_Silent.mp4":w==540?"DimensionalShield_Preview.mp4":"DIMENSIONAL_SHIELD_Final_1080x1920_60FPS_Silent.mp4";
            string filters="vflip,";
            if(split){
                filters+="drawtext=fontfile=/Windows/Fonts/seguisb.ttf:text=P R O C E S S:fontsize=39:fontcolor=white@0.95:shadowcolor=black@0.5:shadowy=2:x=44:y=44,";
                filters+="drawtext=fontfile=/Windows/Fonts/seguisb.ttf:text=F I N A L:fontsize=39:fontcolor=white@0.95:shadowcolor=black@0.5:shadowy=2:x=44:y=1004,";
            }
            filters+="scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p";
            var info=new ProcessStartInfo{
                FileName=Environment.GetEnvironmentVariable("DS_FFMPEG")??"ffmpeg",
                Arguments="-hide_banner -loglevel error -y -f rawvideo -vcodec rawvideo -pix_fmt rgb24 -s "+w+"x"+(w*16/9)+
                " -framerate 60 -i pipe:0 -vf "+filters+" -an -c:v libx264 -crf 14 -threads 4 -preset fast -g 60 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -movflags +faststart \""+Path.Combine(Folder,filename)+"\"",
                UseShellExecute=false,RedirectStandardInput=true,CreateNoWindow=true};
            var timer=Stopwatch.StartNew();
            using(var proc=Process.Start(info)){
                var pipe=proc.StandardInput.BaseStream;
                byte[] raw=new byte[buf.width*buf.height*3];
                for(int f=0;f<480;f++){
                    if(split){
                        c.technical=false;
                        Read(c,buf,f);
                        buf.GetRawTextureData<byte>().CopyTo(raw);
                        pipe.Write(raw,0,raw.Length);
                        Matrix4x4 view=c.eye.worldToCameraMatrix,proj=c.eye.projectionMatrix;
                        c.technical=true;
                        Read(c,buf,f);
                        if(c.eye.worldToCameraMatrix!=view || c.eye.projectionMatrix!=proj || Mathf.Abs(c.shield.TimeFrames-f)>.0001f)
                            throw new Exception("Panel desync at frame "+f);
                    }
                    else Read(c,buf,f);
                    buf.GetRawTextureData<byte>().CopyTo(raw);
                    pipe.Write(raw,0,raw.Length);
                    if(f%60==0)Debug.Log("Frame "+f+" at "+timer.ElapsedMilliseconds);
                    if(f==125||f==380||f==0||f==479)File.WriteAllBytes(Path.Combine(Folder,f+".png"),buf.EncodeToPNG());
                }
                pipe.Close();proc.WaitForExit();
                if(proc.ExitCode!=0)throw new Exception("FFmpeg failed");
            }
            Debug.Log("COMPLETE "+w+" elapsed ms "+timer.ElapsedMilliseconds);
            EditorSceneManager.OpenScene(ScenePath);
        }
    }
}
