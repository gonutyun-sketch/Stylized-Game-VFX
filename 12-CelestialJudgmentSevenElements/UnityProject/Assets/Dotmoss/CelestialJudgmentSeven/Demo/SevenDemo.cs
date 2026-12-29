using System.Collections;
using System.IO;
using UnityEngine;
using UnityEngine.Profiling;
namespace Dotmoss.Seven
{
    [DefaultExecutionOrder(1200)]
    public class SevenDemo : MonoBehaviour
    {
        public CelestialJudgment effect;
        public Transform demoRig;
        public Camera view;
        Vector3 anchor; bool capture, tint, hide;
        int count=7;
        void Start(){
            anchor=demoRig.position;
            effect.loop=true; effect.shake=true;
            if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-cjMeasure")>=0)
                StartCoroutine(Measure());
        }
        RenderTexture target;
        void LateUpdate(){
            if(capture && target) view.Render();
            if(!capture) demoRig.position=anchor+effect.ShakeOffset;
        }
        void OnGUI(){
            if(capture)return;
            float k=Mathf.Clamp(Screen.height/900f,.6f,2);
            GUI.matrix=Matrix4x4.Scale(new Vector3(k,k,1));
            if(hide){if(GUI.Button(new Rect(14,14,90,30),"Controls"))hide=false;return;}
            GUILayout.BeginArea(new Rect(18,22,256,542),GUI.skin.box);
            GUILayout.Label("<b>DOTMOSS    /    12</b>");
            GUILayout.Label("<size=19><b>CELESTIAL JUDGMENT</b></size>");
            GUILayout.Label("SEVEN ELEMENTS     /     URP  1.0");
            GUILayout.Space(12);
            GUILayout.BeginHorizontal();
            if(GUILayout.Button("Play")){effect.paused=false;effect.Play();}
            if(GUILayout.Button("Charge"))effect.Charge();
            if(GUILayout.Button("Cast"))effect.Cast();
            GUILayout.EndHorizontal();
            if(GUILayout.Button("Reset"))effect.ResetEffect();
            effect.loop=GUILayout.Toggle(effect.loop," Repeat");
            effect.distortion=GUILayout.Toggle(effect.distortion," Refraction  /  Opaque Texture");
            effect.shake=GUILayout.Toggle(effect.shake," Demo camera shake");
            GUILayout.Space(12);
            GUILayout.Label("Aerial seals    "+count);
            count=Mathf.RoundToInt(GUILayout.HorizontalSlider(count,1,24));
            if(count!=effect.circleCount)effect.SetCircleCount(count);
            if(GUILayout.Button(tint?"Restore elements":"Cycle palette")){
                tint=!tint;var c=CelestialJudgment.Palette();
                for(int j=0;j<7;j++)effect.SetElementColor(j,c[(j+(tint?3:0))%7]);
            }
            GUILayout.Space(12);
            effect.SetQuality((CelestialJudgment.Tier)GUILayout.Toolbar((int)effect.quality,new[]{"Low","Medium","High"}));
            GUILayout.Label("Time   "+effect.Elapsed.ToString("0.00")+" s");
            if(GUILayout.Button("Hide panel"))hide=true;
            GUILayout.EndArea();
        }
        // The benchmark is opt-in and writes only to a local subfolder by the player.
        IEnumerator Measure(){
            capture=true;
            target=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32);
            target.Create();
            view.enabled=false;
            view.targetTexture=target;
            effect.paused=true;effect.loop=false;
            QualitySettings.vSyncCount=0; Application.targetFrameRate=-1;
            string dir=Path.Combine(Application.dataPath,"..","CJ_Measure");
            Directory.CreateDirectory(dir);
            string log=Path.Combine(dir,"performance.csv");
            File.WriteAllText(log,SystemInfo.graphicsDeviceName+","+target.width+","+target.height+","+SystemInfo.graphicsDeviceType+"\nmode,frames,seconds,fps,managed,nativeAllocated,distinctSteps\n");
            var end=new WaitForEndOfFrame();
            for(int j=0;j<7;j++){
                effect.Seek(new float[]{6.56f,7.47f,7.96f,7.96f,8.5f,1.91f,10.27f}[j]);
                effect.distortion=j!=3;
                if(j==4){demoRig.position=new Vector3(19,25,-27);demoRig.LookAt(new Vector3(0,12,0));}
                if(j==5){demoRig.position=anchor;demoRig.LookAt(new Vector3(0,11.72f,0));}
                for(int n=0;n<6;n++)yield return null;
                yield return end;
                var shot=new Texture2D(target.width,target.height,TextureFormat.RGB24,false);
                var prev=RenderTexture.active;
                RenderTexture.active=target;
                shot.ReadPixels(new Rect(0,0,target.width,target.height),0,0);
                shot.Apply(); RenderTexture.active=prev;
                File.WriteAllBytes(Path.Combine(dir,"View"+j+".png"),shot.EncodeToPNG());Destroy(shot);
            }
            effect.distortion=true;
            for(int m=-1;m<3;m++){
                effect.SetQuality((CelestialJudgment.Tier)Mathf.Max(m,0));
                if(m<0)effect.Stop();else effect.Seek(7.55f);
                for(int n=0;n<65;n++)yield return null;
                var probe=new Texture2D(1,1080,TextureFormat.RGBA32,false);
                int changed=0;
                uint last=0;
                var timer=System.Diagnostics.Stopwatch.StartNew();
                int frames=0;
                do {
                    if(m>=0)effect.Seek(7.23f+1.94f*((frames%180)/180f));
                    frames++;yield return null;
                    yield return end;
                    var prior=RenderTexture.active;
                    RenderTexture.active=target;
                    probe.ReadPixels(new Rect(982,0,1,1080),0,0,false);
                    RenderTexture.active=prior;
                    uint hash=13;
                    var pixels=probe.GetRawTextureData<uint>();
                    for(int j=0;j<pixels.Length;j++)hash=unchecked(hash*31+pixels[j]);
                    if(hash!=last)changed++;
                    last=hash;
                }while(frames<360);
                yield return end;
                var fence=UnityEngine.Rendering.AsyncGPUReadback.Request(target,0,0,1,0,1,0,1);
                fence.WaitForCompletion();
                double dt=timer.Elapsed.TotalSeconds;
                Destroy(probe);
                File.AppendAllText(log, System.FormattableString.Invariant($"{m},{frames},{dt:0.000},{frames/dt:0.00},{System.GC.GetTotalMemory(false)},{Profiler.GetTotalAllocatedMemoryLong()},{changed}\n"));
            }
            File.WriteAllText(Path.Combine(dir,"complete.txt"),"done");
            view.targetTexture=null;target.Release();Destroy(target);Application.Quit();
        }
    }
}
