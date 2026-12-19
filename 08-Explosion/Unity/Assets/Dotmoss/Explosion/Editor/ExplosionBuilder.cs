// Explosion - builds the URP sample from the files in this folder: pipeline settings, materials, meshes,
// the modular prefab, a demo scene and a performance scene. Also verifies (renders test frames and a
// refraction OFF/ON comparison) and exports the package / performance player.
// Menu: Tools > Dotmoss > Explosion > Rebuild Sample
// Batch: -executeMethod Dotmoss.VFX.EditorTools.ExplosionBuilder.Build (then .Verify, .Export, .BuildPerfPlayer)
// Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using PS = UnityEngine.ParticleSystem;

namespace Dotmoss.VFX.EditorTools
{
    public static class ExplosionBuilder
    {
        const string Root = "Assets/Dotmoss/Explosion";
        static Material _flipBody, _flipDust, _streak, _streakSmall, _dot, _flash, _shard, _flake, _heat, _dome, _ripple, _ring;
        static Mesh _domeMesh, _rippleMesh, _ringMesh, _shardMesh, _flakeMesh;

        [MenuItem("Tools/Dotmoss/Explosion/Rebuild Sample")]
        public static void Build()
        {
            EnsurePipeline();
            ConfigureTextures();
            BuildMeshes();
            BuildMaterials();
            var prefab = BuildPrefab();
            BuildDemoScene(prefab);
            BuildPerfScene(prefab);
            AssetDatabase.SaveAssets();
            Debug.Log("EXPLOSION BUILD OK");
        }

        // ------------------------------------------------------------------ pipeline
        static UniversalRenderPipelineAsset EnsurePipeline()
        {
            Directory.CreateDirectory(Root + "/Settings");
            string rdPath = Root + "/Settings/Explosion_Renderer.asset", pPath = Root + "/Settings/Explosion_URP.asset";
            var rd = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(rdPath);
            if (rd == null) { rd = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(rd, rdPath); }
            // soft particles read the depth texture while transparents draw: it must be copied after the
            // opaques (URP 17 defaults to copying it after the transparents, which leaves it empty here)
            rd.copyDepthMode = CopyDepthMode.AfterOpaques;
            EditorUtility.SetDirty(rd);
            var p = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(pPath);
            if (p == null) { p = UniversalRenderPipelineAsset.Create(rd); AssetDatabase.CreateAsset(p, pPath); }
            p.supportsCameraOpaqueTexture = true;   // refraction samples the opaque colour
            p.supportsCameraDepthTexture = true;    // soft particles
            p.supportsHDR = true;
            p.msaaSampleCount = 1;
            p.shadowDistance = 30f;
            EditorUtility.SetDirty(p);
            GraphicsSettings.defaultRenderPipeline = p;
            for (int q = 0; q < QualitySettings.names.Length; q++) { QualitySettings.SetQualityLevel(q, false); QualitySettings.renderPipeline = p; }
            PlayerSettings.enableFrameTimingStats = true;
            AssetDatabase.SaveAssets();
            return p;
        }

        static void ConfigureTextures()
        {
            foreach (var f in Directory.GetFiles(Root + "/Textures", "*.png"))
            {
                var path = f.Replace('\\', '/');
                var ti = (TextureImporter)AssetImporter.GetAtPath(path);
                if (ti == null) continue;
                bool normal = path.Contains("Normal");
                ti.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
                ti.alphaIsTransparency = !normal;
                ti.mipmapEnabled = true;
                ti.wrapMode = normal ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
                ti.sRGBTexture = !normal;
                ti.maxTextureSize = 2048;
                ti.textureCompression = TextureImporterCompression.CompressedHQ;
                ti.SaveAndReimport();
            }
        }

        static Texture2D Tex(string name) => AssetDatabase.LoadAssetAtPath<Texture2D>($"{Root}/Textures/{name}.png");

        // ------------------------------------------------------------------ meshes
        static Mesh SaveMesh(Mesh m, string name)
        {
            string path = $"{Root}/Meshes/{name}.asset";
            var old = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if (old != null) { old.Clear(); EditorUtility.CopySerialized(m, old); return old; }
            AssetDatabase.CreateAsset(m, path);
            return m;
        }

        /// <summary>Flat annulus on XZ, radius 1, u = angle (0..1), v = across (0 inner .. 1 outer).</summary>
        static Mesh Annulus(string name, float halfWidth, int seg)
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            for (int i = 0; i <= seg; i++)
            {
                float a = i / (float)seg * Mathf.PI * 2f, c = Mathf.Cos(a), s = Mathf.Sin(a);
                v.Add(new Vector3(c * (1f - halfWidth), 0.012f, s * (1f - halfWidth))); uv.Add(new Vector2(i / (float)seg, 0f));
                v.Add(new Vector3(c * (1f + halfWidth), 0.012f, s * (1f + halfWidth))); uv.Add(new Vector2(i / (float)seg, 1f));
                if (i < seg) { int k = i * 2; tri.AddRange(new[] { k, k + 1, k + 2, k + 1, k + 3, k + 2 }); }
            }
            var m = new Mesh { name = name }; m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            m.RecalculateNormals(); m.bounds = new Bounds(Vector3.zero, new Vector3(2.4f, 0.2f, 2.4f));
            return m;
        }

        static Mesh Dome(int seg, int rings)
        {
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            for (int r = 0; r <= rings; r++)
            {
                float el = r / (float)rings * Mathf.PI * 0.5f;
                for (int i = 0; i <= seg; i++)
                {
                    float a = i / (float)seg * Mathf.PI * 2f;
                    var p = new Vector3(Mathf.Cos(a) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(a) * Mathf.Cos(el));
                    v.Add(p); n.Add(p); uv.Add(new Vector2(i / (float)seg, r / (float)rings));
                    if (r < rings && i < seg)
                    {
                        int k = r * (seg + 1) + i;
                        tri.AddRange(new[] { k, k + seg + 1, k + 1, k + 1, k + seg + 1, k + seg + 2 });
                    }
                }
            }
            var m = new Mesh { name = "EXP_ShockDome" }; m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            m.RecalculateBounds();
            return m;
        }

        static Mesh Shard()
        {
            // elongated bipyramid with a triangular section
            var v = new List<Vector3> { new Vector3(0, 0, 1.6f), new Vector3(0, 0, -0.6f) };
            for (int i = 0; i < 3; i++) { float a = i * Mathf.PI * 2f / 3f; v.Add(new Vector3(Mathf.Cos(a) * 0.45f, Mathf.Sin(a) * 0.45f, 0f)); }
            var tri = new List<int>();
            for (int i = 0; i < 3; i++) { int a = 2 + i, b = 2 + (i + 1) % 3; tri.AddRange(new[] { 0, a, b, 1, b, a }); }
            return Flat("EXP_Shard", v, tri);
        }

        static Mesh Flake()
        {
            var rnd = new System.Random(7);
            var v = new List<Vector3> { new Vector3(0, 0.08f, 0), new Vector3(0, -0.08f, 0) };
            int k = 7;
            for (int i = 0; i < k; i++) { float a = i * Mathf.PI * 2f / k, r = 0.6f + (float)rnd.NextDouble() * 0.5f; v.Add(new Vector3(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r * 0.7f)); }
            var tri = new List<int>();
            for (int i = 0; i < k; i++) { int a = 2 + i, b = 2 + (i + 1) % k; tri.AddRange(new[] { 0, b, a, 1, a, b }); }
            return Flat("EXP_Flake", v, tri);
        }

        static Mesh Flat(string name, List<Vector3> v, List<int> tri)
        {
            var fv = new List<Vector3>(); var ft = new List<int>();
            for (int i = 0; i < tri.Count; i++) { fv.Add(v[tri[i]]); ft.Add(i); }
            var m = new Mesh { name = name }; m.SetVertices(fv); m.SetTriangles(ft, 0); m.RecalculateNormals(); m.RecalculateBounds();
            return m;
        }

        static void BuildMeshes()
        {
            Directory.CreateDirectory(Root + "/Meshes");
            _domeMesh = SaveMesh(Dome(96, 24), "EXP_ShockDome");
            _rippleMesh = SaveMesh(Annulus("EXP_GroundRipple", 0.12f, 192), "EXP_GroundRipple");
            _ringMesh = SaveMesh(Annulus("EXP_GroundRing", 0.035f, 256), "EXP_GroundRing");
            _shardMesh = SaveMesh(Shard(), "EXP_Shard");
            _flakeMesh = SaveMesh(Flake(), "EXP_Flake");
        }

        // ------------------------------------------------------------------ materials
        static Material Mat(string name, string shader, System.Action<Material> set)
        {
            string path = $"{Root}/Materials/{name}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            var sh = Shader.Find(shader);
            if (sh == null) throw new System.Exception("Shader not found: " + shader);
            if (m == null) { m = new Material(sh); AssetDatabase.CreateAsset(m, path); }
            m.shader = sh;
            set(m);
            EditorUtility.SetDirty(m);
            return m;
        }

        static void BuildMaterials()
        {
            Directory.CreateDirectory(Root + "/Materials");
            // the explosion flipbook holds the fireball turning into smoke, baked with the Blender lighting
            _flipBody = Mat("EXP_Explosion", "Dotmoss/Explosion/Flipbook", m => { m.SetTexture("_MainTex", Tex("EXP_Explosion_8x8")); m.SetFloat("_Emission", 1.25f); m.SetFloat("_SoftFade", 1.6f); m.EnableKeyword("EXPLOSION_SOFT"); });
            _flipDust = Mat("EXP_GroundDust", "Dotmoss/Explosion/Flipbook", m => { m.SetTexture("_MainTex", Tex("EXP_GroundDust_8x8")); m.SetFloat("_Emission", 1.1f); m.SetFloat("_SoftFade", 0.6f); m.EnableKeyword("EXPLOSION_SOFT"); });
            _streak = Mat("EXP_SparkStreak", "Dotmoss/Explosion/Additive", m => { m.SetFloat("_Shape", 0); m.SetFloat("_Emission", 4f); m.SetColor("_Tint", new Color(1f, 0.62f, 0.22f)); });
            _streakSmall = Mat("EXP_Spark", "Dotmoss/Explosion/Additive", m => { m.SetFloat("_Shape", 0); m.SetFloat("_Emission", 3f); m.SetColor("_Tint", new Color(1f, 0.55f, 0.18f)); });
            _dot = Mat("EXP_Glint", "Dotmoss/Explosion/Additive", m => { m.SetFloat("_Shape", 1); m.SetFloat("_Emission", 3f); m.SetColor("_Tint", new Color(1f, 0.7f, 0.3f)); });
            _flash = Mat("EXP_CoreFlash", "Dotmoss/Explosion/Additive", m => { m.SetFloat("_Shape", 2); m.SetFloat("_Emission", 3.5f); m.SetColor("_Tint", new Color(1f, 0.86f, 0.62f)); m.SetFloat("_Soft", 1f); m.SetFloat("_SoftFade", 1.2f); m.EnableKeyword("EXPLOSION_SOFT"); });
            _shard = Mat("EXP_Fragment", "Dotmoss/Explosion/Shard", m => { m.SetFloat("_Emission", 3.5f); m.SetColor("_Tint", new Color(1f, 0.72f, 0.3f)); });
            _flake = Mat("EXP_Flake", "Dotmoss/Explosion/Shard", m => { m.SetFloat("_Emission", 1.2f); m.SetColor("_Tint", new Color(1f, 0.45f, 0.15f)); });
            var nrm = Tex("EXP_Distortion_Normal");
            _heat = Mat("EXP_HeatHaze", "Dotmoss/Explosion/Distortion", m => { m.SetFloat("_Mode", 2); m.SetTexture("_DistortTex", nrm); m.SetFloat("_Strength", 0.012f); m.SetFloat("_NoiseScale", 1.6f); });
            _dome = Mat("EXP_ShockwaveRefraction", "Dotmoss/Explosion/Distortion", m => { m.SetFloat("_Mode", 0); m.SetTexture("_DistortTex", nrm); m.SetFloat("_Strength", 0.03f); m.SetFloat("_Width", 0.2f); m.SetFloat("_NoiseScale", 2f); });
            _ripple = Mat("EXP_GroundRipple", "Dotmoss/Explosion/Distortion", m => { m.SetFloat("_Mode", 1); m.SetTexture("_DistortTex", nrm); m.SetFloat("_Strength", 0.014f); });
            _ring = Mat("EXP_GroundShockwave", "Dotmoss/Explosion/Ground Ring", m => { m.SetFloat("_Emission", 2.2f); m.SetColor("_Tint", new Color(1f, 0.55f, 0.2f)); });
        }

        // ------------------------------------------------------------------ particle helpers
        static PS NewSystem(Transform parent, string name, Vector3 pos)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = pos;
            var ps = go.AddComponent<PS>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main;
            main.playOnAwake = false;
            main.loop = false;
            main.duration = 3f;
            main.scalingMode = ParticleSystemScalingMode.Hierarchy;
            main.simulationSpace = ParticleSystemSimulationSpace.Local;
            main.stopAction = ParticleSystemStopAction.None;
            var em = ps.emission; em.rateOverTime = 0f;
            var sh = ps.shape; sh.enabled = false;
            var r = go.GetComponent<ParticleSystemRenderer>();
            r.maxParticleSize = 4f;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            ps.useAutoRandomSeed = false;
            return ps;
        }

        static void Burst(PS ps, float time, int count)
        {
            var em = ps.emission;
            em.enabled = true;
            em.SetBursts(new[] { new PS.Burst(time, (short)count) });
        }

        static PS.MinMaxCurve R(float a, float b) => new PS.MinMaxCurve(a, b);

        static Gradient Grad(params (float t, Color c, float a)[] keys)
        {
            var g = new Gradient();
            g.SetKeys(keys.Select(k => new GradientColorKey(k.c, k.t)).ToArray(), keys.Select(k => new GradientAlphaKey(k.a, k.t)).ToArray());
            return g;
        }

        static void ColorLife(PS ps, Gradient g) { var c = ps.colorOverLifetime; c.enabled = true; c.color = new PS.MinMaxGradient(g); }
        static void SizeLife(PS ps, AnimationCurve c) { var s = ps.sizeOverLifetime; s.enabled = true; s.size = new PS.MinMaxCurve(1f, c); }
        static void Drag(PS ps, float d) { var l = ps.limitVelocityOverLifetime; l.enabled = true; l.limit = 1000f; l.dampen = 0f; l.drag = d; l.multiplyDragByParticleSize = false; l.multiplyDragByParticleVelocity = false; }

        static void Flipbook(PS ps, Material m, int tiles = 8)
        {
            var t = ps.textureSheetAnimation;
            t.enabled = true; t.numTilesX = tiles; t.numTilesY = tiles;
            t.animation = ParticleSystemAnimationType.WholeSheet;
            t.frameOverTime = new PS.MinMaxCurve(1f, AnimationCurve.Linear(0, 0, 1, 1));
            t.cycleCount = 1;
            var r = ps.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Billboard;
            r.sharedMaterial = m;
            r.SetActiveVertexStreams(new List<ParticleSystemVertexStream> { ParticleSystemVertexStream.Position, ParticleSystemVertexStream.Color, ParticleSystemVertexStream.UV, ParticleSystemVertexStream.UV2, ParticleSystemVertexStream.AnimBlend });
        }

        static void Stretch(PS ps, Material m, float velScale, float lengthScale)
        {
            var r = ps.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Stretch;
            r.velocityScale = velScale; r.lengthScale = lengthScale;
            r.sharedMaterial = m;
        }

        static void Billboard(PS ps, Material m) { var r = ps.GetComponent<ParticleSystemRenderer>(); r.renderMode = ParticleSystemRenderMode.Billboard; r.sharedMaterial = m; }

        static void MeshRender(PS ps, Mesh mesh, Material m)
        {
            var r = ps.GetComponent<ParticleSystemRenderer>();
            r.renderMode = ParticleSystemRenderMode.Mesh; r.mesh = mesh; r.sharedMaterial = m;
            r.alignment = ParticleSystemRenderSpace.Velocity;
        }

        static ExplosionVFX.Module Mod(string n, ExplosionVFX.Kind k, PS ps) => new ExplosionVFX.Module { name = n, kind = k, system = ps };

        // fire colours: hot white-gold -> orange -> deep red, then out
        static readonly Color Gold = new Color(1f, 0.78f, 0.35f), Orange = new Color(1f, 0.45f, 0.12f), Red = new Color(0.75f, 0.14f, 0.05f);

        // ------------------------------------------------------------------ prefab
        static GameObject BuildPrefab()
        {
            LoadFlipbookInfo();
            var root = new GameObject("Explosion");
            var fx = root.AddComponent<ExplosionVFX>();
            var mods = new List<ExplosionVFX.Module>();
            var T = root.transform;
            const float I = ExplosionVFX.Impact;

            // anticipation: thin streaks pulled into the centre
            var an = NewSystem(T, "Anticipation", new Vector3(0, 0.5f, 0));
            { var m = an.main; m.startLifetime = R(0.09f, 0.14f); m.startSpeed = R(-14f, -9f); m.startSize = R(0.03f, 0.05f); m.startColor = Gold; m.maxParticles = 40; }
            { var s = an.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = 1.5f; s.radiusThickness = 0.2f; }
            Burst(an, 0f, 26); Stretch(an, _streakSmall, 0.03f, 1f);
            ColorLife(an, Grad((0, Gold, 0f), (0.3f, Gold, 1f), (1, Color.white, 1f)));
            mods.Add(Mod("Anticipation", ExplosionVFX.Kind.Spark, an));

            var core = NewSystem(T, "Core Flash", new Vector3(0, 0.7f, 0));
            { var m = core.main; m.startDelay = I; m.startLifetime = 0.26f; m.startSpeed = 0f; m.startSize = 3.2f; m.startColor = Color.white; m.maxParticles = 2; }
            Burst(core, 0f, 1); Billboard(core, _flash);
            ColorLife(core, Grad((0, Color.white, 1f), (0.35f, Gold, 0.8f), (1, Orange, 0f)));
            SizeLife(core, new AnimationCurve(new Keyframe(0, 0.35f), new Keyframe(0.25f, 1f), new Keyframe(1, 1.15f)));
            mods.Add(Mod("Core Flash", ExplosionVFX.Kind.Fire, core));

            // explosion body: the baked fireball-to-smoke flipbook, plus two smaller, later copies set off to
            // the sides so the silhouette is never symmetric and the cloud keeps growing after the fire
            var fb = NewSystem(T, "Fireball", new Vector3(0, BodyCentre, 0));
            { var m = fb.main; m.startDelay = BodyFirst; m.startLifetime = BodySeconds; m.startSpeed = 0f; m.startSize = BodySize; m.startColor = Color.white; m.maxParticles = 2; }
            Burst(fb, 0f, 1); Flipbook(fb, _flipBody);
            // the camera-facing quad would cut the cloud flat where it crosses the floor: shift it towards
            // the camera (pivot z, in particle sizes) so the floor meets it lower, where the soft fade hides it
            fb.GetComponent<ParticleSystemRenderer>().pivot = new Vector3(0f, 0f, BodyPivot);
            ColorLife(fb, Grad((0, Color.white, 1f), (0.9f, Color.white, 1f), (1, Color.white, 0f)));
            mods.Add(Mod("Fireball", ExplosionVFX.Kind.Fire, fb));

            var smoke = NewSystem(T, "Smoke", new Vector3(0, BodyCentre - 0.3f, 0));
            { var m = smoke.main; m.startDelay = R(BodyFirst + 0.04f, BodyFirst + 0.12f); m.startLifetime = R(BodySeconds * 0.9f, BodySeconds); m.startSpeed = R(0.5f, 1.1f); m.startSize = R(BodySize * 0.55f, BodySize * 0.7f); m.startRotation = R(-0.35f, 0.35f); m.maxParticles = 4; }
            { var s = smoke.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Circle; s.radius = 1.3f; s.radiusThickness = 0f; s.rotation = new Vector3(90, 0, 0); }
            Burst(smoke, 0f, 2); Flipbook(smoke, _flipBody); Drag(smoke, 1.2f);
            smoke.GetComponent<ParticleSystemRenderer>().pivot = new Vector3(0f, 0f, BodyPivot);
            ColorLife(smoke, Grad((0, Color.white, 0f), (0.1f, Color.white, 0.75f), (0.85f, Color.white, 0.7f), (1, Color.white, 0f)));
            mods.Add(Mod("Smoke", ExplosionVFX.Kind.Smoke, smoke));

            // ground dust: the baked ring, upright so it stays flat-looking from any side
            var dust = NewSystem(T, "Ground Dust", new Vector3(0, DustCentre, 0));
            { var m = dust.main; m.startDelay = DustFirst; m.startLifetime = DustSeconds; m.startSpeed = 0f; m.startSize = DustSize; m.startColor = Color.white; m.maxParticles = 1; }
            Burst(dust, 0f, 1); Flipbook(dust, _flipDust);
            dust.GetComponent<ParticleSystemRenderer>().renderMode = ParticleSystemRenderMode.VerticalBillboard;
            mods.Add(Mod("Ground Dust", ExplosionVFX.Kind.Dust, dust));

            // sparks: few fast long streaks, many slower short ones, glints, tumbling flakes, rising embers
            var st = NewSystem(T, "Sparks Streak", new Vector3(0, 0.8f, 0));
            { var m = st.main; m.startDelay = I; m.startLifetime = R(0.4f, 0.95f); m.startSpeed = R(10f, 18f); m.startSize = R(0.025f, 0.06f); m.gravityModifier = 0.6f; m.maxParticles = 80; m.startColor = new PS.MinMaxGradient(Color.white, new Color(1f, 0.8f, 0.6f)); }
            { var s = st.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Hemisphere; s.radius = 0.5f; s.rotation = new Vector3(-90, 0, 0); }
            Burst(st, 0f, 38); Stretch(st, _streak, 0.035f, 1.2f); Drag(st, 2f);
            ColorLife(st, Grad((0, Color.white, 1f), (0.4f, Gold, 1f), (0.8f, Orange, 0.8f), (1, Red, 0f)));
            mods.Add(Mod("Sparks Streak", ExplosionVFX.Kind.Spark, st));

            var sp = NewSystem(T, "Sparks", new Vector3(0, 0.9f, 0));
            { var m = sp.main; m.startDelay = R(I + 0.02f, I + 0.2f); m.startLifetime = R(0.55f, 1.4f); m.startSpeed = R(4f, 10f); m.startSize = R(0.015f, 0.04f); m.gravityModifier = 0.45f; m.maxParticles = 160; m.startColor = new PS.MinMaxGradient(Color.white, new Color(1f, 0.7f, 0.5f)); }
            { var s = sp.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = 0.7f; }
            Burst(sp, 0f, 80); Stretch(sp, _streakSmall, 0.02f, 1f); Drag(sp, 2.4f);
            ColorLife(sp, Grad((0, Gold, 1f), (0.5f, Orange, 0.9f), (1, Red, 0f)));
            mods.Add(Mod("Sparks", ExplosionVFX.Kind.Spark, sp));

            var gl = NewSystem(T, "Glints", new Vector3(0, 1.0f, 0));
            { var m = gl.main; m.startDelay = R(I, I + 0.35f); m.startLifetime = R(0.18f, 0.5f); m.startSpeed = R(1.5f, 6f); m.startSize = R(0.03f, 0.08f); m.maxParticles = 200; }
            { var s = gl.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = 1.2f; }
            Burst(gl, 0f, 110); Billboard(gl, _dot); Drag(gl, 3f);
            ColorLife(gl, Grad((0, Color.white, 0f), (0.15f, Gold, 1f), (1, Orange, 0f)));
            mods.Add(Mod("Glints", ExplosionVFX.Kind.Spark, gl));

            var fl = NewSystem(T, "Flakes", new Vector3(0, 1.0f, 0));
            { var m = fl.main; m.startDelay = R(I + 0.03f, I + 0.2f); m.startLifetime = R(0.9f, 1.6f); m.startSpeed = R(3f, 7f); m.startSize = R(0.05f, 0.11f); m.startRotation3D = true; m.startRotationX = R(0, 6.28f); m.startRotationY = R(0, 6.28f); m.startRotationZ = R(0, 6.28f); m.gravityModifier = 0.22f; m.maxParticles = 30; }
            { var s = fl.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Hemisphere; s.radius = 0.8f; s.rotation = new Vector3(-90, 0, 0); }
            { var ro = fl.rotationOverLifetime; ro.enabled = true; ro.separateAxes = true; ro.x = R(-9f, 9f); ro.y = R(-9f, 9f); ro.z = R(-9f, 9f); }
            Burst(fl, 0f, 14); MeshRender(fl, _flakeMesh, _flake); Drag(fl, 2.5f);
            { var r = fl.GetComponent<ParticleSystemRenderer>(); r.alignment = ParticleSystemRenderSpace.Local; }
            ColorLife(fl, Grad((0, Gold, 1f), (0.5f, Orange, 1f), (1, new Color(0.25f, 0.06f, 0.03f), 1f)));
            SizeLife(fl, new AnimationCurve(new Keyframe(0, 1), new Keyframe(0.8f, 1), new Keyframe(1, 0)));
            mods.Add(Mod("Flakes", ExplosionVFX.Kind.Fragment, fl));

            var re = NewSystem(T, "Residual Embers", new Vector3(0, 1.4f, 0));
            { var m = re.main; m.startDelay = 0.45f; m.duration = 1.15f; m.startLifetime = R(0.9f, 1.8f); m.startSpeed = R(0.3f, 1.4f); m.startSize = R(0.02f, 0.05f); m.gravityModifier = -0.06f; m.maxParticles = 80; }
            { var em = re.emission; em.enabled = true; em.rateOverTime = 35f; }
            { var s = re.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Sphere; s.radius = 1.6f; }
            { var n = re.noise; n.enabled = true; n.strength = 0.6f; n.frequency = 0.8f; }
            Billboard(re, _dot);
            ColorLife(re, Grad((0, Gold, 0f), (0.2f, Orange, 1f), (1, Red, 0f)));
            mods.Add(Mod("Residual Embers", ExplosionVFX.Kind.Other, re));

            var fr = NewSystem(T, "Energy Fragments", new Vector3(0, 0.6f, 0));
            { var m = fr.main; m.startDelay = I; m.startLifetime = R(0.3f, 0.55f); m.startSpeed = R(10f, 16f); m.startSize = R(0.05f, 0.13f); m.gravityModifier = 0.3f; m.maxParticles = 30; }
            { var s = fr.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Hemisphere; s.radius = 0.3f; s.rotation = new Vector3(-90, 0, 0); }
            Burst(fr, 0f, 18); MeshRender(fr, _shardMesh, _shard); Drag(fr, 4f);
            SizeLife(fr, new AnimationCurve(new Keyframe(0, 1), new Keyframe(0.4f, 1), new Keyframe(1, 0)));
            ColorLife(fr, Grad((0, Color.white, 1f), (0.5f, Gold, 1f), (1, Orange, 1f)));
            mods.Add(Mod("Energy Fragments", ExplosionVFX.Kind.Fragment, fr));

            var heat = NewSystem(T, "Heat Haze", new Vector3(0, 1.6f, 0));
            { var m = heat.main; m.startDelay = R(I + 0.05f, I + 0.3f); m.startLifetime = R(1.4f, 2.0f); m.startSpeed = R(0.2f, 0.6f); m.startSize = R(3.5f, 5f); m.startRotation = R(-0.4f, 0.4f); m.maxParticles = 12; }
            { var s = heat.shape; s.enabled = true; s.shapeType = ParticleSystemShapeType.Hemisphere; s.radius = 1.4f; s.rotation = new Vector3(-90, 0, 0); }
            Burst(heat, 0f, 7); Billboard(heat, _heat);
            ColorLife(heat, Grad((0, Color.white, 0f), (0.2f, Color.white, 1f), (0.7f, Color.white, 0.6f), (1, Color.white, 0f)));
            mods.Add(Mod("Heat Haze", ExplosionVFX.Kind.Heat, heat));

            // scripted parts
            fx.shockDome = MeshPart(T, "Shockwave Refraction", _domeMesh, _dome);
            fx.groundRipple = MeshPart(T, "Ground Ripple Refraction", _rippleMesh, _ripple);
            fx.groundRing = MeshPart(T, "Ground Shockwave", _ringMesh, _ring);
            var lg = new GameObject("Flash Light"); lg.transform.SetParent(T, false); lg.transform.localPosition = new Vector3(0, 1.1f, 0);
            var light = lg.AddComponent<Light>(); light.type = LightType.Point; light.range = 14f; light.intensity = 0f; light.shadows = LightShadows.Soft;
            fx.flashLight = light; fx.flashLightPeak = 40f;
            fx.modules = mods.ToArray();

            Directory.CreateDirectory(Root + "/Prefabs");
            var prefab = PrefabUtility.SaveAsPrefabAsset(root, $"{Root}/Prefabs/Explosion.prefab");
            Object.DestroyImmediate(root);
            return prefab;
        }

        // Flipbook framing, written by the Blender export (Textures/EXP_Flipbooks.json): billboard size and
        // centre height in metres, and the time span the 64 frames cover.
        const float BodyPivot = 0.1f;
        static float BodySize = 7.6f, BodyCentre = 3.0f, BodyFirst = 0.16f, BodySeconds = 2.44f;
        static float DustSize = 8f, DustCentre = 0.9f, DustFirst = 0.17f, DustSeconds = 1.43f;

        static void LoadFlipbookInfo()
        {
            string p = Root + "/Textures/EXP_Flipbooks.json";
            if (!File.Exists(p)) { Debug.LogWarning("EXP_Flipbooks.json not found, using default flipbook framing"); return; }
            string s = File.ReadAllText(p);
            float Get(string name, string key, float def)
            {
                int i = s.IndexOf("\"" + name + "\"", System.StringComparison.Ordinal); if (i < 0) return def;
                int k = s.IndexOf("\"" + key + "\"", i, System.StringComparison.Ordinal); if (k < 0) return def;
                int c = s.IndexOf(':', k) + 1, e = s.IndexOfAny(new[] { ',', '}' }, c);
                return float.Parse(s.Substring(c, e - c).Trim(), System.Globalization.CultureInfo.InvariantCulture);
            }
            BodySize = Get("EXP_Explosion", "size_m", BodySize);
            BodyCentre = Get("EXP_Explosion", "centre_height_m", BodyCentre);
            BodyFirst = Get("EXP_Explosion", "first_s", BodyFirst);
            BodySeconds = Get("EXP_Explosion", "last_s", BodyFirst + BodySeconds) - BodyFirst;
            DustSize = Get("EXP_GroundDust", "size_m", DustSize);
            DustCentre = Get("EXP_GroundDust", "centre_height_m", DustCentre);
            DustFirst = Get("EXP_GroundDust", "first_s", DustFirst);
            DustSeconds = Get("EXP_GroundDust", "last_s", DustFirst + DustSeconds) - DustFirst;
        }

        static Renderer MeshPart(Transform parent, string name, Mesh mesh, Material mat)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false;
            r.enabled = false;
            return r;
        }

        // ------------------------------------------------------------------ scenes
        // Showcase camera converted from the Blender scene (Z-up, right-handed -> Y-up, left-handed).
        static readonly Vector3 CamPos = new Vector3(6.0f, 5.0f, -10.392f);

        static void Studio(out Camera cam)
        {
            RenderSettings.ambientMode = AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.035f, 0.04f, 0.05f);
            RenderSettings.skybox = null;
            var camGo = new GameObject("Camera"); camGo.tag = "MainCamera";
            cam = camGo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.012f, 0.014f, 0.02f);
            cam.fieldOfView = 2f * Mathf.Atan(12f / 31f) * Mathf.Rad2Deg;
            cam.nearClipPlane = 0.1f; cam.farClipPlane = 200f;
            cam.transform.position = CamPos;
            cam.transform.LookAt(new Vector3(0f, 1.55f, 0f));
            cam.allowHDR = true;
            var data = camGo.AddComponent<UniversalAdditionalCameraData>();
            data.renderPostProcessing = true;
            var sun = new GameObject("Key Light").AddComponent<Light>();
            sun.type = LightType.Directional; sun.intensity = 0.35f; sun.color = new Color(0.72f, 0.78f, 0.9f);
            sun.transform.rotation = Quaternion.Euler(52f, -35f, 0f);
            var floorMat = Mat("Showcase_Grid", "Dotmoss/Explosion/Showcase Grid", m => { });
            var floor = GameObject.CreatePrimitive(PrimitiveType.Plane); floor.name = "Floor";
            floor.transform.localScale = new Vector3(6f, 1f, 6f);
            floor.GetComponent<Renderer>().sharedMaterial = floorMat;
            Object.DestroyImmediate(floor.GetComponent<Collider>());
            var vol = new GameObject("Post Processing").AddComponent<Volume>();
            vol.isGlobal = true;
            string vp = $"{Root}/Settings/Explosion_Volume.asset";
            var prof = AssetDatabase.LoadAssetAtPath<VolumeProfile>(vp);
            if (prof == null)
            {
                prof = ScriptableObject.CreateInstance<VolumeProfile>();
                AssetDatabase.CreateAsset(prof, vp);
                var bloom = prof.Add<Bloom>(true); bloom.threshold.Override(1.0f); bloom.intensity.Override(0.55f); bloom.scatter.Override(0.6f);
                var tm = prof.Add<Tonemapping>(true); tm.mode.Override(TonemappingMode.Neutral);
                foreach (var c in prof.components) AssetDatabase.AddObjectToAsset(c, prof);
                AssetDatabase.SaveAssets();
            }
            vol.sharedProfile = prof;
        }

        static void BuildDemoScene(GameObject prefab)
        {
            Directory.CreateDirectory(Root + "/Scenes");
            var sc = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Studio(out _);
            var inst = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
            var fx = inst.GetComponent<ExplosionVFX>(); fx.loop = true; fx.finishAction = ExplosionVFX.FinishAction.None;
            EditorSceneManager.SaveScene(sc, $"{Root}/Scenes/Explosion_Demo.unity");
        }

        static void BuildPerfScene(GameObject prefab)
        {
            var sc = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            Studio(out var cam);
            cam.transform.position = new Vector3(9f, 6.5f, -15f); cam.transform.LookAt(new Vector3(0, 1.4f, 0));
            var poolGo = new GameObject("Explosion Pool");
            var pool = poolGo.AddComponent<ExplosionPool>(); pool.prefab = prefab.GetComponent<ExplosionVFX>(); pool.prewarm = 12;
            var runner = new GameObject("Perf Runner").AddComponent<ExplosionPerfRunner>(); runner.pool = pool;
            EditorSceneManager.SaveScene(sc, $"{Root}/Scenes/Explosion_Performance.unity");
        }

        // ------------------------------------------------------------------ verification
        public static void Verify()
        {
            var report = new List<string>();
            var errors = new List<string>();
            Application.logMessageReceived += (m, s, t) => { if (t == LogType.Error || t == LogType.Exception || t == LogType.Assert) errors.Add(m); };
            var pa = GraphicsSettings.defaultRenderPipeline as UniversalRenderPipelineAsset;
            report.Add($"unity={Application.unityVersion} api={SystemInfo.graphicsDeviceType} gpu={SystemInfo.graphicsDeviceName}");
            report.Add($"pipeline={(pa ? pa.name : "none")} opaqueTexture={(pa && pa.supportsCameraOpaqueTexture)} depthTexture={(pa && pa.supportsCameraDepthTexture)}");
            foreach (var sh in new[] { "Dotmoss/Explosion/Flipbook", "Dotmoss/Explosion/Additive", "Dotmoss/Explosion/Distortion", "Dotmoss/Explosion/Ground Ring", "Dotmoss/Explosion/Shard", "Dotmoss/Explosion/Showcase Grid" })
            {
                var s = Shader.Find(sh);
                var msgs = s ? ShaderUtil.GetShaderMessages(s) : null;
                report.Add($"shader {sh}: found={(s != null)} supported={(s && s.isSupported)} errors={(msgs == null ? -1 : msgs.Count(x => x.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error))}");
            }
            EditorSceneManager.OpenScene($"{Root}/Scenes/Explosion_Demo.unity");
            var cam = Camera.main; var fx = Object.FindAnyObjectByType<ExplosionVFX>();
            int W = 540, H = 960;
            var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32); rt.Create();
            Directory.CreateDirectory("Verify");
            Texture2D Capture(string file)
            {
                var req = new RenderPipeline.StandardRequest { destination = rt };
                if (RenderPipeline.SupportsRenderRequest(cam, req)) RenderPipeline.SubmitRenderRequest(cam, req);
                else { cam.targetTexture = rt; cam.Render(); cam.targetTexture = null; }
                RenderTexture.active = rt; var tex = new Texture2D(W, H, TextureFormat.RGB24, false); tex.ReadPixels(new Rect(0, 0, W, H), 0, 0); tex.Apply(); RenderTexture.active = null;
                if (file != null) File.WriteAllBytes(file, tex.EncodeToPNG());
                return tex;
            }
            float[] times = { 0.08f, 0.2f, 0.3f, 0.45f, 0.7f, 1.0f, 1.5f, 2.2f, 2.8f };
            foreach (var t in times)
            {
                fx.SetTime(t);
                Capture($"Verify/unity_t{t:0.00}.png");
                int alive = fx.modules.Sum(m => m.system && m.system.gameObject.activeSelf ? m.system.particleCount : 0);
                report.Add($"t={t:0.00} particles={alive} dome={(fx.shockDome.enabled ? fx.shockDome.transform.localScale.x.ToString("0.00") : "off")} ring={(fx.groundRing.enabled ? "on" : "off")} light={(fx.flashLight.enabled ? fx.flashLight.intensity : 0f):0.0}");
            }
            // refraction: OFF vs ON at the same time
            foreach (var t in new[] { 0.28f, 0.4f, 0.9f })
            {
                fx.distortion = false; fx.heatHaze = false; fx.SetTime(t); var a = Capture($"Verify/unity_refraction_off_t{t:0.00}.png");
                fx.distortion = true; fx.heatHaze = true; fx.SetTime(t); var b = Capture($"Verify/unity_refraction_on_t{t:0.00}.png");
                var pa_ = a.GetPixels32(); var pb = b.GetPixels32(); int changed = 0;
                for (int i = 0; i < pa_.Length; i++) { int d = Mathf.Max(Mathf.Abs(pa_[i].r - pb[i].r), Mathf.Max(Mathf.Abs(pa_[i].g - pb[i].g), Mathf.Abs(pa_[i].b - pb[i].b))); if (d > 12) changed++; }
                report.Add($"refraction t={t:0.00} changed_pixels={100f * changed / pa_.Length:0.00}%");
            }
            // controller checks
            fx.SetTime(0.6f); int before = fx.modules.First(m => m.name == "Sparks").system.particleCount;
            fx.particleDensity = 0.5f; fx.SetTime(0.6f); int half = fx.modules.First(m => m.name == "Sparks").system.particleCount; fx.particleDensity = 1f;
            report.Add($"particleDensity 1.0 -> sparks={before}, 0.5 -> sparks={half}");
            fx.quality = ExplosionVFX.Quality.Low; fx.SetTime(0.3f);
            report.Add($"quality Low: dome={fx.shockDome.enabled} heat={fx.modules.First(m => m.kind == ExplosionVFX.Kind.Heat).system.gameObject.activeSelf}");
            fx.quality = ExplosionVFX.Quality.High; fx.ApplyLook();
            fx.scale = 2f; fx.ApplyLook(); report.Add($"scale 2 -> localScale={fx.transform.localScale.x:0.00}"); fx.scale = 1f; fx.ApplyLook();
            report.Add("errors=" + errors.Count + (errors.Count > 0 ? " first=" + errors[0] : ""));
            File.WriteAllLines("Verify/unity_report.txt", report);
            Debug.Log("EXPLOSION VERIFY DONE\n" + string.Join("\n", report));
        }

        public static void Export()
        {
            Directory.CreateDirectory("Export");
            AssetDatabase.ExportPackage(Root, "Export/Explosion_URP.unitypackage", ExportPackageOptions.Recurse);
            Debug.Log("EXPLOSION EXPORT OK");
        }

        public static void BuildPerfPlayer()
        {
            PlayerSettings.enableFrameTimingStats = true;
            PlayerSettings.fullScreenMode = FullScreenMode.Windowed;
            PlayerSettings.defaultScreenWidth = 1920; PlayerSettings.defaultScreenHeight = 1080;
            PlayerSettings.resizableWindow = false;
            PlayerSettings.runInBackground = true;
            PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64, new[] { GraphicsDeviceType.Direct3D12 });
            var opt = new BuildPlayerOptions
            {
                scenes = new[] { $"{Root}/Scenes/Explosion_Performance.unity" },
                locationPathName = "PerfBuild/ExplosionPerf.exe",
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None
            };
            var r = BuildPipeline.BuildPlayer(opt);
            Debug.Log("EXPLOSION PERF BUILD " + r.summary.result + " " + r.summary.totalSize);
        }
    }
}
