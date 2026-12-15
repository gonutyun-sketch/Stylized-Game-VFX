// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
namespace CelestialJudgment.EditorTools
{
    /// <summary>Batch checks: shader messages for every quality keyword, missing references, and stills of chosen frames.</summary>
    public static class CelestialJudgmentChecks
    {
        static string Arg(string n, string d) { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, "-" + n); return i >= 0 && i + 1 < a.Length ? a[i + 1] : d; }
        public static void Package() { AssetDatabase.ExportPackage("Assets/CelestialJudgment", Arg("out", "CelestialJudgment.unitypackage"), ExportPackageOptions.Recurse); Debug.Log("CJ PACKAGE"); }
        /// <summary>-out path\\to.exe</summary>
        public static void Player()
        {
            PlayerSettings.enableFrameTimingStats = true; PlayerSettings.runInBackground = true; PlayerSettings.companyName = "DOTMOSS"; PlayerSettings.productName = "Celestial Judgment"; PlayerSettings.resizableWindow = true;
            var sc = EditorSceneManager.OpenScene(CelestialJudgmentBuilder.ScenePath); new GameObject("Benchmark").AddComponent<CelestialJudgmentBenchmark>(); const string tmp = "Assets/Verification/Benchmark.unity"; EditorSceneManager.SaveScene(sc, tmp, true);
            var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { tmp }, locationPathName = Arg("out", "Build/CJ.exe"), target = BuildTarget.StandaloneWindows64, options = BuildOptions.Development });
            Debug.Log($"CJ PLAYER {r.summary.result} errors {r.summary.totalErrors} warnings {r.summary.totalWarnings} size {r.summary.totalSize / 1e6f:0.0} MB"); AssetDatabase.DeleteAsset(tmp);
        }
        public static void Shaders()
        {
            int errors = 0, warnings = 0, variants = 0; string[][] sets = { new string[0], new[] { "CJ_LOW" }, new[] { "CJ_MEDIUM" }, new[] { "INSTANCING_ON" } };
            foreach (var g in AssetDatabase.FindAssets("t:Shader", new[] { "Assets/CelestialJudgment/Shaders" }))
            {
                var s = AssetDatabase.LoadAssetAtPath<Shader>(AssetDatabase.GUIDToAssetPath(g)); var sub = ShaderUtil.GetShaderData(s).GetSubshader(0);
                for (int p = 0; p < sub.PassCount; p++) foreach (var k in sets) foreach (var st in new[] { UnityEditor.Rendering.ShaderType.Vertex, UnityEditor.Rendering.ShaderType.Fragment })
                {
                    var r = sub.GetPass(p).CompileVariant(st, k, UnityEditor.Rendering.ShaderCompilerPlatform.D3D, BuildTarget.StandaloneWindows64); variants++;
                    foreach (var m in r.Messages) { bool e = m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error; if (e) errors++; else warnings++; Debug.Log($"CJ {(e ? "ERROR" : "WARN")} {s.name} [{string.Join(",", k)}] {st}: {m.message} line {m.line}"); }
                    if (!r.Success) { errors++; Debug.Log($"CJ FAILED {s.name} pass {p} {st}"); }
                }
            }
            int missing = 0; var pf = AssetDatabase.LoadAssetAtPath<GameObject>(CelestialJudgmentBuilder.PrefabPath);
            foreach (var r in pf.GetComponentsInChildren<MeshRenderer>(true)) if (!r.sharedMaterial || !r.sharedMaterial.shader || r.sharedMaterial.shader.name.Contains("Error") || !r.GetComponent<MeshFilter>().sharedMesh) { missing++; Debug.Log("CJ MISSING " + r.name); }
            foreach (var t in pf.GetComponentsInChildren<Transform>(true)) if (GameObjectUtility.GetMonoBehavioursWithMissingScriptCount(t.gameObject) > 0) missing++;
            Debug.Log($"CJ SHADERS variants {variants} errors {errors} warnings {warnings} missing references {missing}");
        }
        /// <summary>-out dir -frames 0,30 -size 1080x960 -view Film|Game|x,y,z,tx,ty,tz -quality High -set recolour=1,size=2</summary>
        public static void Stills()
        {
            ShaderUtil.allowAsyncCompilation = false; EditorSceneManager.OpenScene(CelestialJudgmentBuilder.ScenePath); var demo = UnityEngine.Object.FindAnyObjectByType<CelestialJudgmentDemo>(); var fx = demo.effect; var cam = demo.GetComponent<Camera>(); var dir = Arg("out", "Stills"); Directory.CreateDirectory(dir);
            var wh = Arg("size", "1080x960").Split('x').Select(int.Parse).ToArray(); var view = Arg("view", "Film"); int msaa = 4; fx.quality = Enum.Parse<CelestialJudgmentVFX.Quality>(Arg("quality", "High"));
            foreach (var kv in Arg("set", "").Split(',', StringSplitOptions.RemoveEmptyEntries).Select(x => x.Split('=')))
            {
                float n = float.TryParse(kv[1], out var q) ? q : 0f;
                switch (kv[0]) { case "size": fx.size = n; break; case "brightness": fx.brightness = n; break; case "msaa": msaa = (int)n; cam.allowMSAA = true; break; case "aa": cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>().antialiasing = (UnityEngine.Rendering.Universal.AntialiasingMode)(int)n; break; case "soft": fx.highlightControl = n; break; case "recolour": fx.recolour = n; break; case "warm": ColorUtility.TryParseHtmlString("#" + kv[1], out fx.warmColour); break; case "cool": ColorUtility.TryParseHtmlString("#" + kv[1], out fx.coolColour); break; case "lights": fx.dynamicLights = n > 0; break; case "only": for (int i = 0; i < 12; i++) fx.layers[i] = i == (int)n; break; case "off": fx.layers[(int)n] = false; break; case "aftermath": fx.aftermathDuration = n; break; case "post": cam.GetComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>().renderPostProcessing = n > 0; break; case "turn": fx.transform.rotation = Quaternion.Euler(0, n, 0); break; case "bright": { demo.backdrop = new Color(.02f, .022f, .026f); var sun = new GameObject("Sun").AddComponent<Light>(); sun.type = LightType.Directional; sun.transform.rotation = Quaternion.Euler(50, 30, 0); sun.intensity = 1f; demo.ground.sharedMaterial = new Material(demo.ground.sharedMaterial); demo.ground.sharedMaterial.SetColor("_BaseColor", new Color(n, n, n * .97f)); break; } case "x": fx.transform.position = new Vector3(n, 0, 0); break; }
            }
            if (view.Contains(',')) { var v = view.Split(',').Select(float.Parse).ToArray(); demo.view = CelestialJudgmentDemo.View.Free; cam.transform.position = new Vector3(v[0], v[1], v[2]); cam.transform.LookAt(new Vector3(v[3], v[4], v[5])); cam.fieldOfView = 50; } else demo.view = Enum.Parse<CelestialJudgmentDemo.View>(view);
            var rt = new RenderTexture(wh[0], wh[1], 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); rt.antiAliasing = msaa; var tx = new Texture2D(wh[0], wh[1], TextureFormat.RGB24, false); cam.targetTexture = rt; cam.aspect = wh[0] / (float)wh[1];
            var fr = Arg("frames", "0"); var list = fr.Contains(':') ? Enumerable.Range(0, 100000).Select(i => int.Parse(fr.Split(':')[0]) + i * int.Parse(fr.Split(':')[2])).TakeWhile(i => i < int.Parse(fr.Split(':')[1])).ToArray() : fr.Split(',').Select(int.Parse).ToArray();
            foreach (var f in list)
            {
                float t = f / 60f, h = fx.ImpactTime; fx.Seek(t <= h ? t : h + (t - h) * fx.aftermathDuration); demo.Apply(); for (int i = 0; i < (f == list[0] ? 2 : 1); i++) cam.Render();
                RenderTexture.active = rt; tx.ReadPixels(new Rect(0, 0, wh[0], wh[1]), 0, 0); tx.Apply(); File.WriteAllBytes($"{dir}/{f:000}.png", tx.EncodeToPNG());
            }
            Debug.Log($"CJ STILLS {list.Length} {wh[0]}x{wh[1]} {SystemInfo.graphicsDeviceName} {SystemInfo.graphicsDeviceType}");
        }
    }
}
