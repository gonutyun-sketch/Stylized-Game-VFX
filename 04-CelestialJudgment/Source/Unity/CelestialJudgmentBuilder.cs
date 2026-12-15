// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
namespace CelestialJudgment.EditorTools
{
    /// <summary>Turns the exported numbers in Source/ into meshes, noise, materials, the prefab and the demo scene.</summary>
    public static class CelestialJudgmentBuilder
    {
        const string Root = "Assets/CelestialJudgment";
        public const string PrefabPath = Root + "/CelestialJudgment.prefab", ScenePath = Root + "/Demo/CelestialJudgment_Demo.unity";
        [Serializable] class JMesh { public string name; public int verts, indices, v, n, a, i, extra, sets; public float[] pad; }
        [Serializable] class JChannel { public string name; public int offset, count; }
        [Serializable] class JObject { public string name, parent, shader; public int layer, mesh; public bool light; public float[] color; public JChannel[] channels; }
        [Serializable] class JEffect { public int frames, rate, hit, fall; public string[] layers; public JMesh[] meshes; public JObject[] objects; public JChannel[] floor, camera; }

        // What each level leaves out. High draws everything.
        static readonly string[] HighOnly = { "Afterimage_3", "Afterimage_4", "Pressure_Shell_Inner", "Pressure_Shell_Echo", "Blast_Wall_Echo", "Wave_Gather_A", "Wave_Residue_B", "Pillar_Halo", "Pillar_Mantle", "Sky_Rim", "Ground_Glow" };
        static readonly string[] MediumUp = { "Afterimage_2", "Pressure_Shell_Gold", "Air_Ring", "Blast_Wall_Second", "Wave_Fast", "Wave_Gather_B", "Veil_Mantle_2", "Veil_Mantle_3", "Wake_Ribbon_2", "Underwing", "Atmosphere", "Pillar_Rise_Sky", "Sword_Light", "Pillar_Light" };

        static T Save<T>(T o, string path) where T : UnityEngine.Object
        {
            var old = AssetDatabase.LoadAssetAtPath<T>(path); if (!old) { AssetDatabase.CreateAsset(o, path); return o; }
            EditorUtility.CopySerialized(o, old); old.name = Path.GetFileNameWithoutExtension(path); EditorUtility.SetDirty(old); return old;
        }
        static T[] Slice<T>(byte[] b, int offset, int count, int size) where T : struct { var r = new T[count]; Buffer.BlockCopy(b, offset, r, 0, count * size); return r; }
        static Vector3[] V3(float[] f) { var r = new Vector3[f.Length / 3]; for (int i = 0; i < r.Length; i++) r[i] = new Vector3(f[i * 3], f[i * 3 + 1], f[i * 3 + 2]); return r; }
        static Vector4[] V4(float[] f) { var r = new Vector4[f.Length / 4]; for (int i = 0; i < r.Length; i++) r[i] = new Vector4(f[i * 4], f[i * 4 + 1], f[i * 4 + 2], f[i * 4 + 3]); return r; }

        [MenuItem("Tools/Celestial Judgment/Rebuild Assets")]
        public static void Build()
        {
            foreach (var d in new[] { "Meshes", "Materials", "Textures", "Data" }) if (!AssetDatabase.IsValidFolder(Root + "/" + d)) AssetDatabase.CreateFolder(Root, d);
            var J = JsonUtility.FromJson<JEffect>(File.ReadAllText(Root + "/Source/effect.json")); var mb = File.ReadAllBytes(Root + "/Source/meshes.bytes"); var tb = File.ReadAllBytes(Root + "/Source/tracks.bytes");
            var values = new List<float>(Slice<float>(tb, 0, tb.Length / 4, 4)); var noise = Noise(); var meshes = J.meshes.Select(m => MakeMesh(m, mb)).ToArray();

            var materials = new Dictionary<string, Material>();
            Material Mat(string shader)
            {
                if (materials.TryGetValue(shader, out var m)) return m; var s = Shader.Find("Celestial Judgment/" + shader); if (!s) throw new Exception("Missing shader " + shader);
                m = new Material(s) { name = "CJ " + shader, enableInstancing = false }; m.SetTexture("_CJNoise", noise); m.renderQueue = -1; return materials[shader] = Save(m, $"{Root}/Materials/CJ {shader}.mat");
            }
            CelestialJudgmentData.Channel C(JChannel c) => new CelestialJudgmentData.Channel { name = c.name, offset = c.offset, count = c.count };
            CelestialJudgmentData.Channel K(string n, float v) { values.Add(v); return new CelestialJudgmentData.Channel { name = n, offset = values.Count - 1, count = 1 }; }
            CelestialJudgmentData.Channel Find(JChannel[] a, string n, string rename) { var c = C(a.First(x => x.name == n)); c.name = rename; return c; }
            var tracks = J.objects.Select(o => new CelestialJudgmentData.Track { name = o.name, channels = o.channels.Select(C).ToArray() }).ToList();
            tracks.Add(new CelestialJudgmentData.Track { name = "Ground_Light", channels = new[] { K("px", 0), K("py", .012f), K("pz", 0), K("qx", 0), K("qy", 0), K("qz", 0), K("qw", 1), K("sx", 1), K("sy", 1), K("sz", 1), K("on", 1), Find(J.floor, "front", "_P_front"), Find(J.floor, "energy", "_P_energy") } });
            var data = ScriptableObject.CreateInstance<CelestialJudgmentData>(); data.frames = J.frames; data.rate = J.rate; data.hit = J.hit; data.fall = J.fall; data.layers = J.layers; data.tracks = tracks.ToArray(); data.floor = J.floor.Select(C).ToArray(); data.camera = J.camera.Select(C).ToArray(); data.values = values.ToArray();
            data = Save(data, Root + "/Data/CelestialJudgment_Tracks.asset");

            var go = new GameObject("CelestialJudgment"); var fx = go.AddComponent<CelestialJudgmentVFX>(); var scale = new GameObject("Scale").transform; scale.SetParent(go.transform, false); fx.data = data; fx.scaleRoot = scale;
            var groups = J.layers.Select(l => { var t = new GameObject(l).transform; t.SetParent(scale, false); return t; }).ToArray(); var nodes = new Dictionary<string, Transform>(); var parts = new List<CelestialJudgmentVFX.Part>();
            CelestialJudgmentVFX.Quality Min(string n) => HighOnly.Any(n.StartsWith) ? CelestialJudgmentVFX.Quality.High : MediumUp.Any(n.StartsWith) ? CelestialJudgmentVFX.Quality.Medium : CelestialJudgmentVFX.Quality.Low;
            Renderer Draw(GameObject g, Mesh mesh, Material mat) { g.AddComponent<MeshFilter>().sharedMesh = mesh; var r = g.AddComponent<MeshRenderer>(); r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; r.enabled = false; return r; }
            for (int i = 0; i < J.objects.Length; i++)
            {
                var o = J.objects[i]; var g = new GameObject(o.name); nodes[o.name] = g.transform; var p = new CelestialJudgmentVFX.Part { node = g.transform, track = i, layer = o.layer, minimum = Min(o.name) };
                if (o.light) { var l = g.AddComponent<Light>(); l.type = LightType.Point; l.color = new Color(o.color[0], o.color[1], o.color[2]).gamma; l.shadows = LightShadows.None; l.enabled = false; l.intensity = 0f; p.light = l; p.colour = l.color; p.reach = (o.name == "Sky_Rim" || o.name == "Pillar_Light" ? 4f : 1f) / (4f * Mathf.PI * Mathf.PI); }
                else if (o.shader == "Core Volume") p.renderer = Draw(g, Box("Core_Volume", new Vector3(3.75f, 16f, 3.75f), new Vector3(0, 16f, 0)), Mat(o.shader));
                else if (o.mesh >= 0) p.renderer = Draw(g, meshes[o.mesh], Mat(o.shader));
                parts.Add(p);
            }
            for (int i = 0; i < J.objects.Length; i++) { var o = J.objects[i]; nodes[o.name].SetParent(!string.IsNullOrEmpty(o.parent) && nodes.TryGetValue(o.parent, out var q) ? q : groups[o.layer], false); }
            { var g = new GameObject("Ground_Light"); g.transform.SetParent(groups[3], false); parts.Add(new CelestialJudgmentVFX.Part { node = g.transform, track = tracks.Count - 1, layer = 3, minimum = CelestialJudgmentVFX.Quality.Low, renderer = Draw(g, Quad(), Mat("Ground Light")) }); }
            fx.parts = parts.ToArray(); var prefab = PrefabUtility.SaveAsPrefabAsset(go, PrefabPath); UnityEngine.Object.DestroyImmediate(go);
            AssetDatabase.SaveAssets(); Debug.Log($"CJ BUILT parts {parts.Count} materials {materials.Count} meshes {meshes.Length} values {values.Count}");
        }
        static Mesh MakeMesh(JMesh m, byte[] b)
        {
            var q = new Mesh { name = m.name, indexFormat = m.verts > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            q.vertices = V3(Slice<float>(b, m.v, m.verts * 3, 4)); q.normals = V3(Slice<float>(b, m.n, m.verts * 3, 4)); q.SetUVs(0, V4(Slice<float>(b, m.a, m.verts * 4, 4)));
            for (int k = 0; k < m.sets; k++) q.SetUVs(1 + k, V4(Slice<float>(b, m.extra + k * m.verts * 16, m.verts * 4, 4)));
            q.SetTriangles(Slice<int>(b, m.i, m.indices, 4), 0); var bo = q.bounds; bo.Expand(new Vector3(m.pad[0], m.pad[1], m.pad[2]) * 2f); q.bounds = bo; q.UploadMeshData(false); return Save(q, $"{Root}/Meshes/{m.name}.asset");
        }
        static Mesh Box(string n, Vector3 h, Vector3 c)
        {
            var q = new Mesh { name = n }; var v = new Vector3[8]; for (int i = 0; i < 8; i++) v[i] = c + Vector3.Scale(h, new Vector3((i & 1) * 2 - 1, (i >> 1 & 1) * 2 - 1, (i >> 2 & 1) * 2 - 1));
            q.vertices = v; q.triangles = new[] { 0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5 }; q.RecalculateBounds(); return Save(q, $"{Root}/Meshes/{n}.asset");
        }
        static Mesh Quad() { var q = new Mesh { name = "Ground_Light" }; q.vertices = new[] { new Vector3(-16, 0, -16), new Vector3(-16, 0, 16), new Vector3(16, 0, 16), new Vector3(16, 0, -16) }; q.triangles = new[] { 0, 1, 2, 0, 2, 3 }; q.RecalculateBounds(); return Save(q, Root + "/Meshes/Ground_Light.asset"); }

        /// <summary>Tiling gradient noise, one octave, 16 cells, 8 samples per cell. Generated from a fixed seed; no external image.</summary>
        static Texture3D Noise()
        {
            const int N = 128, P = 16; var rnd = new System.Random(4); var perm = Enumerable.Range(0, 256).OrderBy(_ => rnd.Next()).ToArray(); int H(int x, int y, int z) => perm[(perm[(perm[x % P] + y % P) & 255] + z % P) & 255];
            float G(int h, float x, float y, float z) { h &= 15; float u = h < 8 ? x : y, v = h < 4 ? y : h == 12 || h == 14 ? x : z; return ((h & 1) == 0 ? u : -u) + ((h & 2) == 0 ? v : -v); }
            float L(float a, float b, float t) => a + (b - a) * t; float F(float t) => t * t * t * (t * (t * 6f - 15f) + 10f); var px = new ushort[N * N * N];
            for (int k = 0; k < N; k++) for (int j = 0; j < N; j++) for (int i = 0; i < N; i++)
            {
                float x = (i + .5f) / N * P, y = (j + .5f) / N * P, z = (k + .5f) / N * P; int X = (int)x, Y = (int)y, Z = (int)z; x -= X; y -= Y; z -= Z; float u = F(x), v = F(y), w = F(z);
                float n = L(L(L(G(H(X, Y, Z), x, y, z), G(H(X + 1, Y, Z), x - 1, y, z), u), L(G(H(X, Y + 1, Z), x, y - 1, z), G(H(X + 1, Y + 1, Z), x - 1, y - 1, z), u), v), L(L(G(H(X, Y, Z + 1), x, y, z - 1), G(H(X + 1, Y, Z + 1), x - 1, y, z - 1), u), L(G(H(X, Y + 1, Z + 1), x, y - 1, z - 1), G(H(X + 1, Y + 1, Z + 1), x - 1, y - 1, z - 1), u), v), w);
                px[i + N * (j + N * k)] = Mathf.FloatToHalf(n * .982f * .5f + .5f);
            }
            var t3 = new Texture3D(N, N, N, TextureFormat.RHalf, true) { name = "CJ_Noise", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear }; t3.SetPixelData(px, 0); t3.Apply(true, false); return Save(t3, Root + "/Textures/CJ_Noise.asset");
        }

        [MenuItem("Tools/Celestial Judgment/Create Demo Scene")]
        public static void Demo()
        {
            var sc = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); var fx = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabPath));
            var gm = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = "Demo Ground" }; gm.SetColor("_BaseColor", new Color(.085f, .087f, .092f).gamma); gm.SetFloat("_Smoothness", .62f); gm.EnableKeyword("_EMISSION"); gm.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive; gm.SetColor("_EmissionColor", new Color(.0141f, .0141f, .0141f)); gm = Save(gm, Root + "/Demo/Demo Ground.mat");
            var g = GameObject.CreatePrimitive(PrimitiveType.Plane); g.name = "Demo Ground"; UnityEngine.Object.DestroyImmediate(g.GetComponent<Collider>()); g.transform.localScale = new Vector3(14, 1, 14); g.GetComponent<Renderer>().sharedMaterial = gm;
            var c = new GameObject("Main Camera") { tag = "MainCamera" }; var cam = c.AddComponent<Camera>(); cam.clearFlags = CameraClearFlags.SolidColor; cam.nearClipPlane = .1f; cam.farClipPlane = 400f; cam.allowHDR = true; cam.allowMSAA = true; var cd = c.AddComponent<UniversalAdditionalCameraData>(); cd.renderPostProcessing = true; cd.antialiasing = AntialiasingMode.SubpixelMorphologicalAntiAliasing; cd.antialiasingQuality = AntialiasingQuality.High;
            var d = c.AddComponent<CelestialJudgmentDemo>(); d.effect = fx.GetComponent<CelestialJudgmentVFX>(); d.ground = g.GetComponent<Renderer>();
            var prof = AssetDatabase.LoadAssetAtPath<VolumeProfile>(Root + "/Demo/Demo Grade.asset"); if (!prof) { prof = ScriptableObject.CreateInstance<VolumeProfile>(); AssetDatabase.CreateAsset(prof, Root + "/Demo/Demo Grade.asset"); var bl = prof.Add<Bloom>(true); bl.threshold.value = 1.3f; bl.intensity.value = .3f; bl.scatter.value = .45f; foreach (var x in prof.components) AssetDatabase.AddObjectToAsset(x, prof); EditorUtility.SetDirty(prof); }
            var v = new GameObject("Demo Grade").AddComponent<Volume>(); v.isGlobal = true; v.sharedProfile = prof; RenderSettings.ambientMode = AmbientMode.Flat; RenderSettings.ambientLight = Color.black; RenderSettings.skybox = null; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
            EditorSceneManager.SaveScene(sc, ScenePath); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(ScenePath, true) }; AssetDatabase.SaveAssets(); Debug.Log("CJ DEMO " + ScenePath);
        }

        /// <summary>Batch entry for this repository's own project: URP settings, assets, demo.</summary>
        public static void SetUpProject()
        {
            PlayerSettings.colorSpace = ColorSpace.Linear; const string dir = "Assets/Settings"; if (!AssetDatabase.IsValidFolder(dir)) AssetDatabase.CreateFolder("Assets", "Settings");
            var rp = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(dir + "/URP.asset");
            if (!rp) { var rd = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(rd, dir + "/URP_Renderer.asset"); rp = UniversalRenderPipelineAsset.Create(rd); AssetDatabase.CreateAsset(rp, dir + "/URP.asset"); }
            var rdata = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(dir + "/URP_Renderer.asset"); rdata.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset"); if (!rdata.postProcessData) throw new Exception("URP post-process data not found"); EditorUtility.SetDirty(rdata);
            rp.supportsCameraDepthTexture = true; rp.supportsHDR = true; rp.msaaSampleCount = 4; rp.maxAdditionalLightsCount = 8; EditorUtility.SetDirty(rp); GraphicsSettings.defaultRenderPipeline = rp; QualitySettings.renderPipeline = rp; AssetDatabase.SaveAssets();
            Build(); Demo();
        }
    }
}
