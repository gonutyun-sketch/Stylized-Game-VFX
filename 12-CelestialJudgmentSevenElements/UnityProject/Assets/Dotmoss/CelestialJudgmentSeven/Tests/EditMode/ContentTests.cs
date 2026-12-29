using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;
using UnityEditor.SceneManagement;
namespace Dotmoss.Seven.Tests {
 public class ContentTests {
    const string Root="Assets/Dotmoss/CelestialJudgmentSeven";
    [TestCase("Full")][TestCase("Beam")][TestCase("Charge")][TestCase("Impact")][TestCase("MagicCircle")]
    public void PrefabComplete(string id){
        var go=AssetDatabase.LoadAssetAtPath<GameObject>(Root+"/Prefabs/CELESTIAL_JUDGMENT_"+id+".prefab");
        Assert.IsTrue(go);
        foreach(var tr in go.GetComponentsInChildren<Transform>(true))
            Assert.Zero(GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(tr.gameObject));
        var fx=go.GetComponent<CelestialJudgment>();
        Assert.AreEqual(id,fx.part.ToString());
        Assert.IsTrue(fx.hull && fx.plane && fx.flash);
        Assert.AreEqual(7,fx.plates.Length);
        foreach(var tex in fx.plates)Assert.IsTrue(tex);
        foreach(var mat in new[]{fx.seal,fx.column,fx.motes,fx.air,fx.shock}){
            Assert.IsTrue(mat && mat.shader && mat.shader.isSupported);
            Assert.IsFalse(ShaderUtil.ShaderHasError(mat.shader));
        }
        Assert.IsFalse(go.GetComponentsInChildren<Component>(true).Any(c=>c.GetType().Name.StartsWith("Audio")));
    }
    [Test] public void DemoValid(){
        var scene=EditorSceneManager.OpenScene(Root+"/Demo/SevenElements.unity");
        var demo=Object.FindAnyObjectByType<SevenDemo>();
        Assert.IsTrue(demo && demo.view && demo.effect);
        foreach(var o in scene.GetRootGameObjects())
          foreach(var tr in o.GetComponentsInChildren<Transform>(true)){
            Assert.Zero(GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(tr.gameObject));
            foreach(var c in tr.GetComponents<Component>()) Assert.IsFalse(c.GetType().Name.StartsWith("Audio"));
          }
        foreach(var m in Object.FindObjectsByType<MeshRenderer>())
            Assert.IsTrue(m.sharedMaterial && !ShaderUtil.ShaderHasError(m.sharedMaterial.shader));
    }
    [Test] public void UpperArray(){
        var obj=new GameObject();
        try{
            var fx=obj.AddComponent<CelestialJudgment>();
            foreach(int n in new[]{1,7,12,24}){
                fx.SetCircleCount(n); Assert.AreEqual(n,fx.Count);
                Assert.LessOrEqual(fx.Span(0),fx.height*.3f);
                if(n>1)Assert.Less(fx.Span(fx.CastTime),fx.Span(0));
            }
        }finally{Object.DestroyImmediate(obj);}
    }
    [Test] public void SanitizesInput(){
        var obj=new GameObject();
        try{
            var fx=obj.AddComponent<CelestialJudgment>();
            fx.height=float.NaN;fx.duration=-1;fx.radius=float.PositiveInfinity;fx.elements=null;
            fx.SetScale(float.NegativeInfinity);fx.SetCircleCount(-2);fx.SetIntensity(999);
            Assert.AreEqual(1,fx.Count);Assert.AreEqual(7,fx.elements.Length);
            Assert.IsTrue(float.IsFinite(fx.height+fx.radius+fx.effectScale));Assert.Greater(fx.duration,0);
            Assert.AreEqual(8,fx.brightness);
        }finally{Object.DestroyImmediate(obj);}
    }
 }
}
