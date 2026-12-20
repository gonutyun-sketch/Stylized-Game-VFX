using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using System;
using System.IO;
using System.Collections.Generic;
using System.Diagnostics;
using Debug=UnityEngine.Debug;
namespace Dotmoss.Editor
{
    public static partial class Film
    {
        const string GamePath=Root+"Arena.unity";
        [MenuItem("Dotmoss/Build game example")]
        public static void Arena()
        {
            var s=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            var prefab=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"DimensionalShield.prefab");
            var obj=(GameObject)PrefabUtility.InstantiatePrefab(prefab);
            obj.transform.SetPositionAndRotation(Volley.Center,Volley.Facing);
            PrefabUtility.RecordPrefabInstancePropertyModifications(obj.transform);
            var demo=new GameObject("Click a point on the shield").AddComponent<ArenaExample>();
            demo.shield=obj.GetComponent<DimensionalShield>();
            var cam=new GameObject("Game camera").AddComponent<Camera>();
            cam.fieldOfView=60;
            cam.clearFlags=CameraClearFlags.SolidColor;
            cam.backgroundColor=new Color(.045f,.056f,.106f);
            cam.transform.position=Volley.Eye(0);cam.transform.LookAt(Volley.Look);demo.view=cam;
            var stone=MaterialOf("Plinth","Unlit/Color");
            stone.color=new Color(.12f,.146f,.211f);
            for(int j=-6;j<=6;j++){
                var block=GameObject.CreatePrimitive(PrimitiveType.Cube);
                block.transform.position=new Vector3(j*.74f,0,1.62f);
                block.transform.localScale=new Vector3(.19f,3f+Mathf.Abs(j)*1.15f,.55f);
                block.name="Depth reference";block.GetComponent<Renderer>().sharedMaterial=stone;
            }
            EditorSceneManager.SaveScene(s,GamePath);
            EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(ScenePath,true),new EditorBuildSettingsScene(GamePath,true)};
            AssetDatabase.SaveAssets();
        }
        [Serializable]
        class Sample
        {
            public string quality;
            public int triangles,vertices,count;
            public float mean,p50,p95;
        }
        static Sample Test(ArenaExample game,DimensionalShield.Detail quality)
        {
            var fx=game.shield;fx.quality=quality;
            var camera=game.view;
            var target=RenderTexture.GetTemporary(540,960,24,RenderTextureFormat.ARGB32);
            camera.targetTexture=target;
            var sample=new Sample{quality=quality.ToString(),count=120};
            var probe=new Texture2D(1,1,TextureFormat.RGB24,false);
            var times=new List<float>();
            var live=new List<DimensionalShield.Contact>();
            var timer=new Stopwatch();
            for(int f=-20;f<sample.count;f++){
                fx.phase=(f+20)/60f;
                live.Clear();
                for(int i=0;i<4;i++){
                    float a=i*2.4f;
                    live.Add(new DimensionalShield.Contact(.55f*new Vector2(Mathf.Cos(a),Mathf.Sin(a)),.93f,fx.TimeFrames-(f+20+i*9)%38,240+i));
                }
                timer.Restart();
                fx.Apply(live,null);
                camera.Render();
                RenderTexture.active=target;
                probe.ReadPixels(new Rect(270,480,1,1),0,0,false);
                RenderTexture.active=null;
                timer.Stop();
                if(f==0){
                    foreach(var child in fx.GetComponentsInChildren<MeshFilter>()){
                        sample.triangles+=child.sharedMesh.triangles.Length/3;
                        sample.vertices+=child.sharedMesh.vertexCount;
                    }
                }
                if(f>=0){
                    times.Add((float)timer.Elapsed.TotalMilliseconds);
                    sample.mean+=times[f]/sample.count;
                }
            }
            times.Sort();
            sample.p50=times[59];sample.p95=times[113];
            camera.targetTexture=null;RenderTexture.ReleaseTemporary(target);
            UnityEngine.Object.Destroy(probe);
            return sample;
        }
        static int step;
        static double deadline;
        static float startTime;
        public static void Smoke()
        {
            Directory.CreateDirectory(Folder);
            EditorSceneManager.OpenScene(GamePath);
            startWhenReady=EditorApplication.timeSinceStartup+3;
            EditorApplication.update+=StartGameCheck;
        }
        static double startWhenReady;
        static void StartGameCheck()
        {
            if(EditorApplication.timeSinceStartup<startWhenReady || EditorApplication.isCompiling || EditorApplication.isUpdating)return;
            EditorApplication.update-=StartGameCheck;
            SessionState.SetBool("Dotmoss.Smoke",true);
            EditorApplication.EnterPlaymode();
        }
        [InitializeOnLoadMethod]
        static void ContinueSmoke()
        {
            if(!SessionState.GetBool("Dotmoss.Smoke",false))return;
            EditorApplication.update-=Poll;
            EditorApplication.update+=Poll;
            deadline=EditorApplication.timeSinceStartup+65;
        }
        static void Assert(bool ok,string message){if(!ok)throw new Exception(message);}
        static void Poll()
        {
            try {
                Assert(EditorApplication.timeSinceStartup<deadline,"Play Mode timeout");
                if(!EditorApplication.isPlaying||Time.frameCount<4)return;
                var game=UnityEngine.Object.FindAnyObjectByType<ArenaExample>();
                if(game==null)return;
                var fx=game.shield;
                if(step==0){
                    game.automaticVolley=false;
                    if(fx.assembly<.999f)return;
                    fx.radius=1.2f;fx.refraction=.75f;fx.particleDensity=.72f;fx.glow=.88f;
                    Assert(game.Cast(new Ray(game.view.transform.position,fx.transform.position-game.view.transform.position),1.2f),"center ray");
                    fx.StrikeLocal(new Vector2(.44f,-.15f),.62f);
                    fx.Strike(fx.WorldPoint(new Vector2(-.3f,.5f)),.94f);
                    Assert(fx.ActiveContacts>=3,"stacked");
                    startTime=Time.time;step=1;
                }
                else if(step==1&&Time.time-startTime>1.12f){
                    Assert(fx.ActiveContacts==0,"recovery");
                    game.Toggle();step=2;
                }
                else if(step==2&&fx.assembly==0){
                    Assert(!fx.transform.GetChild(0).gameObject.activeSelf,"hide");
                    game.Toggle();step=3;
                }
                else if(step==3&&fx.assembly==1){
                    Assert(fx.transform.GetChild(0).gameObject.activeSelf,"show");
                    fx.radius=fx.refraction=fx.glow=fx.particleDensity=1;
                    var rows=new List<string>();
                    foreach(DimensionalShield.Detail q in Enum.GetValues(typeof(DimensionalShield.Detail)))
                        rows.Add(JsonUtility.ToJson(Test(game,q)));
                    File.WriteAllText(Path.Combine(Folder,"timings.json"),"["+string.Join(",",rows)+"]");
                    Debug.Log("PASS Play Mode: ray, stack, heal, remove, reform and three quality levels");
                    SessionState.EraseBool("Dotmoss.Smoke");
                    EditorApplication.update-=Poll;
                    EditorApplication.Exit(0);
                }
            } catch(Exception e){
                Debug.LogException(e);SessionState.EraseBool("Dotmoss.Smoke");EditorApplication.Exit(2);
            }
        }
    }
}
