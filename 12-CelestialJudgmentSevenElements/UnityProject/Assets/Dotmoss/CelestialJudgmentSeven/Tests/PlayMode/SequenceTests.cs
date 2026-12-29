#if UNITY_EDITOR
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using System.Collections;
using UnityEditor;
namespace Dotmoss.Seven.Tests {
 public class SequenceTests {
    CelestialJudgment Spawn(string mode){
        var go=AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Dotmoss/CelestialJudgmentSeven/Prefabs/CELESTIAL_JUDGMENT_"+mode+".prefab");
        return Object.Instantiate(go).GetComponent<CelestialJudgment>();
    }
    [UnityTest] public IEnumerator AllParts(){
        foreach(string id in new[]{"Full","Charge","MagicCircle","Beam","Impact"}){
            var fx=Spawn(id); yield return null;
            Assert.IsTrue(fx.Playing);
            fx.Seek(fx.CastTime+.25f);yield return null;
            fx.Stop();Assert.IsFalse(fx.flash.enabled);Object.Destroy(fx.gameObject);
        }
        yield return null;
    }
    [UnityTest] public IEnumerator Callbacks(){
        var fx=Spawn("Full");string order="";
        fx.onCharge.AddListener(()=>order+="Q");fx.onCast.AddListener(()=>order+="F");
        fx.onPeak.AddListener(()=>order+="P");fx.onEnd.AddListener(()=>order+="E");
        fx.Charge();fx.Cast();yield return new WaitForSeconds(.22f);fx.Stop();fx.Stop();
        Assert.AreEqual("QFPE",order);Object.Destroy(fx.gameObject);
    }
    [UnityTest] public IEnumerator SeekAndToggles(){
        var fx=Spawn("Full");fx.SetCircleCount(12);fx.SetElementColor(2,Color.red);
        Assert.AreEqual(Color.red,fx.elements[2]);Assert.AreEqual(12,fx.Count);
        fx.SetScale(.7f);fx.SetIntensity(1.3f);fx.distortion=false;fx.shake=true;
        fx.paused=true;fx.Seek(fx.HitTime+.02f);yield return null;
        Assert.Greater(fx.ShakeOffset.magnitude,.01f);
        fx.distortion=true;fx.shake=false;yield return null; Assert.AreEqual(Vector3.zero,fx.ShakeOffset);
        foreach(var tier in new[]{CelestialJudgment.Tier.Low,CelestialJudgment.Tier.Medium,CelestialJudgment.Tier.High}){
          fx.SetQuality(tier);yield return null;Assert.AreEqual(tier!=CelestialJudgment.Tier.Low,fx.flash.enabled);
        }
        fx.ResetEffect();Assert.IsFalse(fx.Playing);Object.Destroy(fx.gameObject);
    }
    [UnityTest] public IEnumerator ConcurrentReuse(){
        var a=Spawn("Full");var b=Spawn("Full");var c=Spawn("Impact");
        b.SetCircleCount(24);c.SetQuality(CelestialJudgment.Tier.Low);
        yield return null;
        int n=Resources.FindObjectsOfTypeAll<Mesh>().Length;
        int k=Resources.FindObjectsOfTypeAll<Material>().Length;
        int children=a.transform.childCount;
        for(int j=0;j<64;j++){
            a.Play();a.Seek(7.36f);b.Seek(4.1f);c.Play();yield return null;
            a.Stop();b.Stop();c.Stop();
        }
        Assert.AreEqual(children,a.transform.childCount);
        Assert.LessOrEqual(Resources.FindObjectsOfTypeAll<Mesh>().Length,n);
        Assert.LessOrEqual(Resources.FindObjectsOfTypeAll<Material>().Length,k);
        foreach(var o in new[]{a,b,c})Object.Destroy(o.gameObject);
        yield return null;Assert.IsTrue(!a&&!b&&!c);
    }
    [UnityTest] public IEnumerator HoldAndRelease(){
        var fx=Spawn("Full");fx.creationSpeed=5;fx.chargeTime=.25f;fx.duration=.25f;
        fx.Charge();yield return new WaitForSeconds(1.1f);Assert.IsTrue(fx.Holding);
        fx.Cast(); yield return new WaitForSeconds(2.87f);Assert.IsFalse(fx.Playing);
        Object.Destroy(fx.gameObject);
    }
 }
}
#endif
