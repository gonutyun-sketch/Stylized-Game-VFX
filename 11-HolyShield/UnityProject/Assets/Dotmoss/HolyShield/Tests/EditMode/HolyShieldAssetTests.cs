// HOLY SHIELD - Dotmoss. Checks the files of the package: prefabs complete, shaders without errors, settings repaired, nothing audible inside.
using System.IO;
using System.Linq;
using NUnit.Framework;
using UnityEditor;
using UnityEngine;

namespace Dotmoss.HolyShield.Tests
{
    public sealed class HolyShieldAssetTests
    {
        static readonly string[] Names = { "HolyShield_Default", "HolyShield_Low", "HolyShield_Medium", "HolyShield_High", "HolyShield_Overdrive" };
        static string Root => Path.GetDirectoryName(Path.GetDirectoryName(AssetDatabase.GUIDToAssetPath(AssetDatabase.FindAssets("HolyShield_Default t:Prefab").First()))).Replace('\\', '/');
        static GameObject Prefab(string name) => AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Prefabs/{name}.prefab");

        [Test] public void PrefabIsComplete([ValueSource(nameof(Names))] string name)
        {
            var g = Prefab(name); Assert.IsNotNull(g, name); foreach (var c in g.GetComponentsInChildren<Component>(true)) Assert.IsNotNull(c, "missing script");
            var p = g.GetComponent<HolyShieldController>().parts; foreach (var o in new Object[] { p.body, p.corona, p.orbits, p.particleRoot, p.sparks, p.wisps, p.flash, p.motes, p.light, p.impactMap }) Assert.IsTrue(o, "reference missing in " + name);
            for (int i = 0; i < 3; i++) { Assert.IsTrue(p.bodyMaterials[i]); Assert.IsTrue(p.coronaMaterials[i]); }
            foreach (var r in g.GetComponentsInChildren<Renderer>(true)) { Assert.IsTrue(r.sharedMaterial, r.name); Assert.IsTrue(r.sharedMaterial.shader.isSupported, r.sharedMaterial.shader.name); } foreach (var f in g.GetComponentsInChildren<MeshFilter>(true)) Assert.IsTrue(f.sharedMesh, f.name);
        }

        [Test] public void ShadersHaveNoErrors()
        {
            var all = AssetDatabase.FindAssets("t:Shader", new[] { Root + "/Shaders" }).Select(x => AssetDatabase.LoadAssetAtPath<Shader>(AssetDatabase.GUIDToAssetPath(x))).ToArray(); Assert.GreaterOrEqual(all.Length, 5); foreach (var s in all) Assert.IsFalse(ShaderUtil.ShaderHasError(s), s.name);
        }

        [Test] public void MaterialsHaveNoiseAndQuality()
        {
            foreach (var q in new[] { "Low", "Medium", "High" }) foreach (var part in new[] { "Body", "Corona" }) { var m = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/Materials/HS_{part}_{q}.mat"); Assert.IsTrue(m); Assert.IsTrue(m.IsKeywordEnabled("_HS_QUALITY_" + q.ToUpperInvariant()), m.name); Assert.IsInstanceOf<Texture3D>(m.GetTexture("_HSNoise")); }
        }

        [Test] public void PackageIsSilent()
        {
            var sound = new[] { ".wav", ".mp3", ".ogg", ".aif", ".aiff", ".flac", ".mixer" }; Assert.IsEmpty(Directory.GetFiles(Root, "*.*", SearchOption.AllDirectories).Where(f => sound.Contains(Path.GetExtension(f).ToLowerInvariant())));
            foreach (var n in Names) Assert.IsEmpty(Prefab(n).GetComponentsInChildren<Component>(true).Where(c => c.GetType().Name.StartsWith("Audio")));
        }

        [Test] public void BrokenSettingsAreRepaired()
        {
            var g = Object.Instantiate(Prefab(Names[0])); try
            {
                var s = g.GetComponent<HolyShieldController>(); s.shape.radius = float.NaN; s.shape.domeHeight = -4f; s.colors.emission = float.PositiveInfinity; s.colors.baseColor = new Color(float.NaN, 1, 1); s.impacts.maximum = 5000; s.impacts.waveSpeed = 0f; s.overdrive.duration = -1f; s.Sanitize();
                Assert.AreEqual(3f, s.shape.radius); Assert.Greater(s.shape.domeHeight, 0f); Assert.AreEqual(1f, s.colors.emission); Assert.AreEqual(1f, s.colors.baseColor.r); Assert.AreEqual(HolyShieldController.MaxImpacts, s.impacts.maximum); Assert.Greater(s.impacts.waveSpeed, 0f); Assert.Greater(s.overdrive.duration, 0f);
            }
            finally { Object.DestroyImmediate(g); }
        }

        [Test] public void ShowsInTheSceneViewWithoutPlaying()
        {
            var g = Object.Instantiate(Prefab(Names[0])); try { var s = g.GetComponent<HolyShieldController>(); Assert.AreEqual(1f, s.Presence); Assert.IsTrue(s.parts.body.enabled); Assert.IsTrue(s.parts.body.HasPropertyBlock()); s.DeactivateShield(); Assert.IsFalse(s.parts.body.enabled); } finally { Object.DestroyImmediate(g); }
        }
    }
}
