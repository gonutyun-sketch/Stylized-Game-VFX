using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Dotmoss.HealingVFX
{
    [DisallowMultipleComponent]
    public sealed class HealingVFXPlayer : MonoBehaviour
    {
        [Header("Pack references")]
        [SerializeField] TextAsset motion;
        [SerializeField] Shader glowShader;
        [SerializeField] Shader auraShader;
        [Header("Playback")]
        public bool playOnEnable = true;
        public bool loop;
        public bool unscaledTime;
        [Min(0.05f)] public float duration = 2.666667f;
        [Min(0.01f)] public float characterHeight = 1.838f;
        [Range(0f, 3f)] public float intensity = 1f;
        [Range(0f, 2f)] public float auraStrength = 1f;
        public Color tint = new Color(0.11f,1f,0.645f);
        public bool localLight = true;
        [Tooltip("Empty uses the nearest parent with mesh renderers. Assign explicitly for a complex character.")]
        public Renderer[] targets = new Renderer[0];

        public bool IsPlaying { get; private set; }
        public event Action Finished;
        ClipData clip;
        Mesh geometry;
        Material glow, aura;
        GameObject visual;
        MeshRenderer shell;
        Light spill;
        Vector3[] vertices;
        Color32[] colors;
        Action<int,float,float,float,int,float> writer;
        float time;
        readonly List<Surface> surfaces = new List<Surface>();
        static readonly int Hue = Shader.PropertyToID("_BuffColor");
        static readonly int Pulse = Shader.PropertyToID("_Pulse");
        static readonly int Axis = Shader.PropertyToID("_Vertical");
        class Surface
        {
            public Renderer target;
            public MeshFilter filter;
            public SkinnedMeshRenderer skin;
            public Mesh baked;
        }

        void OnEnable() { if (playOnEnable) Play(); }
        void OnDisable() { Stop(); }

        bool Initialize()
        {
            if (visual != null) return true;
            if (!motion || !glowShader || !auraShader)
            {
                Debug.LogError("Missing HealingVFX clip or shader. Reimport the complete package.", this);
                return false;
            }
            clip = new ClipData(motion.bytes);
            vertices = new Vector3[clip.Count];
            colors = new Color32[clip.Count];
            writer = WriteVertex;
            geometry = new Mesh { name = "HealingVFX motion" };
            geometry.MarkDynamic();
            geometry.vertices = vertices;
            geometry.triangles = clip.Indices;
            geometry.bounds = new Bounds(Vector3.up * 1.15f, new Vector3(3, 3.4f, 3));
            glow = new Material(glowShader);
            aura = new Material(auraShader);
            visual = new GameObject("HealingVFX glow");
            visual.layer = gameObject.layer;
            visual.transform.SetParent(transform, false);
            visual.AddComponent<MeshFilter>().sharedMesh = geometry;
            shell = visual.AddComponent<MeshRenderer>();
            shell.sharedMaterial = glow;
            shell.shadowCastingMode = ShadowCastingMode.Off;
            shell.receiveShadows = false;
            shell.lightProbeUsage = LightProbeUsage.Off;
            var source = new GameObject("Buff light");
            source.transform.SetParent(visual.transform, false);
            spill = source.AddComponent<Light>();
            spill.type = LightType.Point;
            spill.shadows = LightShadows.None;
            spill.enabled = false;
            return true;
        }

        public void Play()
        {
            if (!isActiveAndEnabled || !Initialize()) return;
            if (surfaces.Count == 0) RefreshTargets();
            time = 0f;
            IsPlaying = true;
            visual.SetActive(true);
            shell.enabled = false;
            spill.enabled = false;
        }

        public void Stop()
        {
            IsPlaying = false;
            if (visual) visual.SetActive(false);
        }

        public void RefreshTargets()
        {
            ClearSurfaces();
            if (targets != null && targets.Length != 0) Register(targets);
            else
            {
                for (Transform parent = transform.parent; parent && surfaces.Count == 0; parent = parent.parent)
                {
                    Register(parent.GetComponentsInChildren<Renderer>(true));
                    if (parent.GetComponent<Animator>()) break;
                }
            }
        }
        void Register(Renderer[] renderers)
        {
            foreach (Renderer r in renderers)
            {
                if (!r || r.transform.IsChildOf(transform) || r.GetComponentInParent<HealingVFXPlayer>()) continue;
                if (r.sharedMaterial && r.sharedMaterial.shader && r.sharedMaterial.shader.name.StartsWith("Dotmoss/")) continue;
                var skin = r as SkinnedMeshRenderer;
                var filter = r is MeshRenderer ? r.GetComponent<MeshFilter>() : null;
                if (!skin && !filter) continue;
                var s = new Surface { target = r, skin = skin, filter = filter };
                if (skin)
                {
                    s.baked = new Mesh { name = "Buff skin" };
                    s.baked.MarkDynamic();
                }
                surfaces.Add(s);
            }
        }
        void WriteVertex(int i, float x, float y, float z, int kind, float alpha)
        {
            vertices[i] = new Vector3(x,y,z);
            colors[i] = new Color32((byte)(kind * 25), 0, 0, (byte)(255 * alpha));
        }

        void LateUpdate()
        {
            if (!IsPlaying) return;
            float length = Mathf.Max(.05f, duration);
            float t = Mathf.Clamp01(time / length);
            float gain = Mathf.SmoothStep(0,1,t*5) * Mathf.SmoothStep(0,1,(1-t)*4);
            float size = Mathf.Max(.01f,characterHeight);
            visual.transform.localScale = Vector3.one * (size / 1.838f);
            clip.Sample(t,writer);
            geometry.vertices = vertices;
            geometry.colors32 = colors;
            shell.enabled = gain > 0 && intensity > 0;
            var rgb = QualitySettings.activeColorSpace == ColorSpace.Linear ? tint.linear : tint;
            glow.SetVector(Hue, (Vector4)rgb);
            glow.SetFloat(Pulse, intensity * Mathf.Clamp01(gain * 3));
            spill.enabled = localLight && shell.enabled;
            if (spill.enabled)
            {
                spill.color = tint;
                spill.range = 1.24f * size * Mathf.Abs(transform.lossyScale.y);
                spill.intensity = gain * intensity * 1.45f;
                spill.transform.localPosition = new Vector3(.46f*Mathf.Sin(t*9f), .18f+t*1.25f, -.57f);
            }
            if (auraStrength * intensity * gain > 0f)
            {
                aura.SetVector(Hue, (Vector4)rgb);
                aura.SetVector(Pulse, new Vector4(t, gain * intensity * auraStrength, 0, 0));
                var axis = transform.worldToLocalMatrix.GetRow(1) / size;
                aura.SetVector(Axis, axis);
                foreach (var s in surfaces)
                {
                    if (!s.target || !s.target.enabled || !s.target.gameObject.activeInHierarchy) continue;
                    Mesh mesh = null;
                    if (s.skin && s.skin.sharedMesh)
                    {
                        s.skin.BakeMesh(s.baked);
                        mesh = s.baked;
                    }
                    else if (s.filter) mesh = s.filter.sharedMesh;
                    if (!mesh) continue;
                    for (int sub = 0; sub < mesh.subMeshCount; ++sub)
                        Graphics.DrawMesh(mesh, s.target.localToWorldMatrix, aura, s.target.gameObject.layer,
                            null, sub, null, ShadowCastingMode.Off, false, null, LightProbeUsage.Off, null);
                }
            }
            time += unscaledTime ? Time.unscaledDeltaTime : Time.deltaTime;
            if (time >= length)
            {
                if (loop) time %= length;
                else Stop();
                if (Finished != null) Finished();
            }
        }

        void ClearSurfaces()
        {
            foreach (var s in surfaces) if (s.baked) Destroy(s.baked);
            surfaces.Clear();
        }
        void OnDestroy()
        {
            ClearSurfaces();
            if (geometry) Destroy(geometry);
            if (glow) Destroy(glow);
            if (aura) Destroy(aura);
            if (visual) Destroy(visual);
        }
    }
}
