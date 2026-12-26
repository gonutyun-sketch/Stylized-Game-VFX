// HOLY SHIELD - Dotmoss. Inspector with categories, checks and test buttons, and the menu entry GameObject > Effects > Dotmoss Holy Shield.
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Dotmoss.HolyShield.EditorTools
{
    [CustomEditor(typeof(HolyShieldController)), CanEditMultipleObjects]
    public sealed class HolyShieldInspector : Editor
    {
        static readonly (string title, string property)[] Groups =
        {
            ("Shape", "shape"), ("Colour and Light", "colors"), ("Layers", "layers"), ("Surface", "surface"), ("Impacts", "impacts"), ("Corona", "corona"), ("Divine Purification", "purification"), ("Full Activation (Overdrive)", "overdrive"), ("Particles", "particles"), ("Events", "events"), ("Parts (connected in the prefab)", "parts")
        };
        static readonly string[] General = { "quality", "activateOnEnable", "overdriveOnEnable", "startEnergy" };
        static float strength = 1f;

        public override void OnInspectorGUI()
        {
            serializedObject.Update(); var shield = (HolyShieldController)target; Problems(shield);
            foreach (var g in General) EditorGUILayout.PropertyField(serializedObject.FindProperty(g)); EditorGUILayout.Space(4);
            foreach (var (title, property) in Groups)
            {
                string key = "Dotmoss.HolyShield." + property; bool open = EditorGUILayout.BeginFoldoutHeaderGroup(SessionState.GetBool(key, property is "shape" or "colors"), title); SessionState.SetBool(key, open); EditorGUILayout.EndFoldoutHeaderGroup(); if (!open) continue;
                using (new EditorGUI.IndentLevelScope()) { var p = serializedObject.FindProperty(property); var end = p.GetEndProperty(); bool enter = true; while (p.NextVisible(enter) && !SerializedProperty.EqualContents(p, end)) { EditorGUILayout.PropertyField(p, true); enter = false; } } EditorGUILayout.Space(2);
            }
            serializedObject.ApplyModifiedProperties(); EditorGUILayout.Space(6); if (!serializedObject.isEditingMultipleObjects) Test(shield);
        }

        static void Problems(HolyShieldController s)
        {
            if (GraphicsSettings.currentRenderPipeline is not UniversalRenderPipelineAsset urp) EditorGUILayout.HelpBox("This effect needs the Universal Render Pipeline. Assign a URP asset under Project Settings > Graphics.", MessageType.Error);
            else if (!urp.supportsHDR) EditorGUILayout.HelpBox("HDR is off in the URP asset. The shield works, but bright parts are cut and bloom has little to do.", MessageType.Info);
            var p = s.parts; if (!p.body || !p.corona || !p.orbits || !p.particleRoot || !p.sparks || !p.wisps || !p.flash || !p.motes || !p.impactMap || System.Array.IndexOf(p.bodyMaterials, null) >= 0 || System.Array.IndexOf(p.coronaMaterials, null) >= 0) EditorGUILayout.HelpBox("Parts are missing. Use one of the prefabs instead of adding this component to an empty object.", MessageType.Warning);
            var l = s.transform.lossyScale; if (Mathf.Min(Mathf.Abs(l.x), Mathf.Min(Mathf.Abs(l.y), Mathf.Abs(l.z))) < 1e-4f) EditorGUILayout.HelpBox("The scale of this object is zero in one direction. Nothing can be drawn.", MessageType.Warning);
        }

        void Test(HolyShieldController s)
        {
            EditorGUILayout.LabelField("Test", EditorStyles.boldLabel); if (!Application.isPlaying) { EditorGUILayout.HelpBox("Press Play to try impacts, purification and full activation from here.", MessageType.None); return; }
            EditorGUILayout.LabelField("State", $"{s.State}, {s.ActiveImpacts} impacts"); float e = EditorGUILayout.Slider("Energy", s.GetEnergy(), 0f, 1f); if (!Mathf.Approximately(e, s.GetEnergy())) s.SetEnergy(e); strength = EditorGUILayout.Slider("Impact strength", strength, 0.1f, 2f);
            using (new EditorGUILayout.HorizontalScope()) { if (GUILayout.Button("Activate")) s.ActivateShield(); if (GUILayout.Button("Deactivate")) s.DeactivateShield(); if (GUILayout.Button("Reset")) s.ResetShield(); }
            using (new EditorGUILayout.HorizontalScope()) { if (GUILayout.Button("Impact")) { var d = Random.onUnitSphere; d.y = Mathf.Abs(d.y); s.RegisterImpact(s.SurfacePoint(d), -d, strength); } if (GUILayout.Button("Overdrive")) s.ActivateOverdrive(); }
        }

        public override bool RequiresConstantRepaint() => Application.isPlaying;

        [MenuItem("GameObject/Effects/Dotmoss Holy Shield", false, 20)]
        static void Create(MenuCommand command)
        {
            foreach (var guid in AssetDatabase.FindAssets("HolyShield_Default t:Prefab"))
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(guid)); if (!prefab || !prefab.TryGetComponent<HolyShieldController>(out _)) continue;
                var g = (GameObject)PrefabUtility.InstantiatePrefab(prefab); g.name = "Holy Shield"; GameObjectUtility.SetParentAndAlign(g, command.context as GameObject); Undo.RegisterCreatedObjectUndo(g, "Create Holy Shield"); Selection.activeObject = g; return;
            }
            Debug.LogWarning("Dotmoss Holy Shield: the prefab HolyShield_Default was not found.");
        }
    }
}
