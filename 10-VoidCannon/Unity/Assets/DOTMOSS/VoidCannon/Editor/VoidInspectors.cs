using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace DOTMOSS.VoidCannon.EditorTools
{
    /// <summary>Plays cannon and shield in the scene view without play mode and puts every value it touched back afterwards.</summary>
    static class VoidPreview
    {
        static readonly HashSet<VoidCannon> cannons = new HashSet<VoidCannon>();
        static readonly List<(Transform t, Vector3 p, Quaternion r, Vector3 s)> poses = new List<(Transform, Vector3, Quaternion, Vector3)>();
        static readonly List<(Light l, bool on, float intensity, Color color)> lamps = new List<(Light, bool, float, Color)>();
        static double last;

        public static bool Running { get; private set; }

        public static void Begin(VoidCannon c = null)
        {
            if (Application.isPlaying) return;
            if (!Running)
            {
                Running = true;
                last = EditorApplication.timeSinceStartup;
                foreach (var s in VoidShield.Active) { Keep(s.field); Keep(s.glow); }
                EditorApplication.update += Step;
                EditorApplication.playModeStateChanged += OnPlayMode;
                AssemblyReloadEvents.beforeAssemblyReload += End;
                EditorSceneManager.sceneSaving += OnSaving;
            }
            if (!c || !cannons.Add(c)) return;
            Keep(c.sourceLight); Keep(c.contactLight);
            foreach (var l in c.beamLights) Keep(l);
            if (c.stream) Keep(c.stream.transform);
        }

        static void Keep(Transform t) { if (t) poses.Add((t, t.localPosition, t.localRotation, t.localScale)); }
        static void Keep(Light l) { if (l) { lamps.Add((l, l.enabled, l.intensity, l.color)); Keep(l.transform); } }

        static void Step()
        {
            double now = EditorApplication.timeSinceStartup;
            float dt = Mathf.Min((float)(now - last), 0.05f);
            last = now;
            bool busy = false;
            foreach (var c in cannons)
                if (c && c.isActiveAndEnabled) { c.Tick(dt); busy |= c.Phase != VoidCannon.State.Idle; }
            for (int i = 0; i < VoidShield.Active.Count; i++) { VoidShield.Active[i].Tick(dt); busy |= VoidShield.Active[i].Presence > 0f; }
            EditorApplication.QueuePlayerLoopUpdate();
            SceneView.RepaintAll();
            if (!busy) End();
        }

        static void OnPlayMode(PlayModeStateChange change) => End();
        static void OnSaving(UnityEngine.SceneManagement.Scene scene, string path) => End();

        public static void End()
        {
            if (!Running) return;
            Running = false;
            EditorApplication.update -= Step;
            EditorApplication.playModeStateChanged -= OnPlayMode;
            AssemblyReloadEvents.beforeAssemblyReload -= End;
            EditorSceneManager.sceneSaving -= OnSaving;
            foreach (var c in cannons) if (c) c.Clear();
            for (int i = 0; i < VoidShield.Active.Count; i++) { VoidShield.Active[i].Restore(); VoidShield.Active[i].Tick(0f); }
            foreach (var k in poses) if (k.t) { k.t.localPosition = k.p; k.t.localRotation = k.r; k.t.localScale = k.s; }
            foreach (var k in lamps) if (k.l) { k.l.enabled = k.on; k.l.intensity = k.intensity; k.l.color = k.color; }
            cannons.Clear(); poses.Clear(); lamps.Clear();
            SceneView.RepaintAll();
        }
    }

    /// <summary>Common frame of both inspectors: project check, live state, buttons, settings, parts.</summary>
    abstract class VoidInspector : UnityEditor.Editor
    {
        protected abstract string[] Parts { get; }
        protected abstract void Live();
        static bool showParts;
        string[] hidden;

        public override bool RequiresConstantRepaint() => Application.isPlaying || VoidPreview.Running;

        public override void OnInspectorGUI()
        {
            Check();
            EditorGUILayout.Space(2);
            if (EditorUtility.IsPersistent(target)) EditorGUILayout.HelpBox("Drag the prefab into a scene to preview it here.", MessageType.None);
            else Live();
            serializedObject.Update();
            if (hidden == null) { hidden = new string[Parts.Length + 1]; Parts.CopyTo(hidden, 0); hidden[Parts.Length] = "m_Script"; }
            DrawPropertiesExcluding(serializedObject, hidden);
            EditorGUILayout.Space(6);
            showParts = EditorGUILayout.Foldout(showParts, "Parts (set up in the prefab)", true);
            if (showParts)
                using (new EditorGUI.IndentLevelScope())
                    foreach (var p in Parts) EditorGUILayout.PropertyField(serializedObject.FindProperty(p), true);
            serializedObject.ApplyModifiedProperties();
        }

        static void Check()
        {
            var pipeline = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            if (!pipeline) { EditorGUILayout.HelpBox("This effect needs the Universal Render Pipeline, and no URP asset is active (Project Settings > Graphics and Quality).", MessageType.Error); return; }
            var list = pipeline.rendererDataList;
            int index = new SerializedObject(pipeline).FindProperty("m_DefaultRendererIndex")?.intValue ?? 0;
            var data = index < list.Length ? list[index] as UniversalRendererData : null;
            if (!data) { EditorGUILayout.HelpBox("The active renderer is not a Universal Renderer. The 2D Renderer is not supported.", MessageType.Error); return; }
            if (!pipeline.supportsHDR) EditorGUILayout.HelpBox("HDR is off in the active URP asset. The effect works, but bright parts lose colour and Bloom has little to work with.", MessageType.Warning);
            bool perObject = data.renderingMode == RenderingMode.Forward;
            if (pipeline.additionalLightsRenderingMode == LightRenderingMode.Disabled) EditorGUILayout.HelpBox("Additional lights are disabled in the active URP asset. The effect does not light up its surroundings.", MessageType.Info);
            else if (perObject && pipeline.maxAdditionalLightsCount < 6) EditorGUILayout.HelpBox($"Forward rendering with {pipeline.maxAdditionalLightsCount} additional lights per object. Cannon and shield use up to 6 together. Choose Forward+ in the renderer, or raise the limit in the URP asset.", MessageType.Info);
        }

        protected static void Bar(float value, string text)
        {
            EditorGUI.ProgressBar(EditorGUILayout.GetControlRect(false, 18f), value, text);
        }
    }

    [CustomEditor(typeof(VoidCannon)), CanEditMultipleObjects]
    sealed class VoidCannonInspector : VoidInspector
    {
        static readonly string[] parts = { "source", "beam", "stream", "inflow", "motes", "sparks", "shards", "beamHaze", "sourceHaze", "sourceLight", "contactLight", "beamLights", "voice", "hum" };
        protected override string[] Parts => parts;

        protected override void Live()
        {
            var one = (VoidCannon)target;
            bool firing = one.Phase == VoidCannon.State.Firing, charging = one.Phase == VoidCannon.State.Charging;
            Bar(firing ? one.Energy / 1.8f : one.Charge01, firing ? $"Firing, energy {one.Energy:0.00}, contact {one.ContactEnergy:0.00}" : charging ? $"Charging {one.Charge01 * 100f:0} %" : one.Phase.ToString());
            using (new EditorGUILayout.HorizontalScope())
            {
                if (GUILayout.Button(new GUIContent("Charge and fire", "Works without play mode, too. There is no sound then."))) Each(c => c.Play());
                if (GUILayout.Button("Fire")) Each(c => c.Fire());
                using (new EditorGUI.DisabledScope(!firing)) if (GUILayout.Button("Pulse")) Each(c => c.Pulse());
                using (new EditorGUI.DisabledScope(!firing && !charging)) if (GUILayout.Button("Stop")) Each(c => c.Stop());
            }
        }

        void Each(System.Action<VoidCannon> act)
        {
            foreach (var t in targets)
            {
                var c = (VoidCannon)t;
                if (!c.isActiveAndEnabled) continue;
                VoidPreview.Begin(c);
                act(c);
            }
        }
    }

    [CustomEditor(typeof(VoidShield)), CanEditMultipleObjects]
    sealed class VoidShieldInspector : VoidInspector
    {
        static readonly string[] parts = { "field", "front", "back", "sparks", "haze", "glow", "voice", "hum" };
        protected override string[] Parts => parts;

        protected override void Live()
        {
            var one = (VoidShield)target;
            Bar(one.Heat, one.IsBroken ? "Broken" : $"Heat {one.Heat * 100f:0} %");
            using (new EditorGUILayout.HorizontalScope())
            {
                if (GUILayout.Button(new GUIContent("Hit", "Works without play mode, too. There is no sound then."))) Each(s => Hit(s, 0.4f));
                if (GUILayout.Button("Hard hit")) Each(s => Hit(s, 1.2f));
                if (GUILayout.Button("Break")) Each(s => s.Break());
                using (new EditorGUI.DisabledScope(!one.IsBroken)) if (GUILayout.Button("Restore")) Each(s => s.Restore());
            }
            using (new EditorGUI.DisabledScope(!one.transform.parent))
                if (GUILayout.Button(new GUIContent("Fit around the parent object", "Sets position and size so that all renderers of the parent lie inside."))) foreach (var t in targets) Fit((VoidShield)t);
        }

        void Each(System.Action<VoidShield> act)
        {
            foreach (var t in targets)
            {
                var s = (VoidShield)t;
                if (!s.isActiveAndEnabled) continue;
                VoidPreview.Begin();
                act(s);
            }
        }

        // somewhere on the side that faces the scene view
        static void Hit(VoidShield s, float strength)
        {
            var view = SceneView.lastActiveSceneView;
            var towards = view && view.camera ? (view.camera.transform.position - s.transform.position).normalized : Vector3.up;
            s.Hit(s.transform.position + (towards + Random.insideUnitSphere * 0.8f) * 100f, strength);
        }

        static void Fit(VoidShield s)
        {
            if (!s.transform.parent) return;
            var toLocal = s.transform.worldToLocalMatrix;
            var box = new Bounds();
            bool any = false;
            foreach (var r in s.transform.parent.GetComponentsInChildren<Renderer>())
            {
                if (r.GetComponentInParent<VoidShield>() || r.GetComponentInParent<VoidCannon>()) continue;
                var m = toLocal * r.localToWorldMatrix;
                for (int i = 0; i < 8; i++)
                {
                    var p = m.MultiplyPoint3x4(r.localBounds.center + Vector3.Scale(r.localBounds.extents, new Vector3((i & 1) * 2 - 1, (i >> 1 & 1) * 2 - 1, (i >> 2) * 2 - 1)));
                    if (any) box.Encapsulate(p); else { box = new Bounds(p, Vector3.zero); any = true; }
                }
            }
            if (!any) return;
            Undo.RecordObjects(new Object[] { s, s.transform }, "Fit Void Shield");
            s.transform.position = s.transform.TransformPoint(box.center);
            // the corners of the box still lie inside the rounded shape, with some air around them
            float widest = Mathf.Max(box.size.x, box.size.y, box.size.z);
            s.size = Vector3.Max(box.size, Vector3.one * (widest * 0.25f)) * (1.2f * Mathf.Pow(3f, 1f / s.squareness));
            PrefabUtility.RecordPrefabInstancePropertyModifications(s);
            PrefabUtility.RecordPrefabInstancePropertyModifications(s.transform);
        }
    }
}
