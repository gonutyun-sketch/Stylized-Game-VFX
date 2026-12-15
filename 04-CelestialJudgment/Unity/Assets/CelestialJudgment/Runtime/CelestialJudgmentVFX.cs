// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
using System;
using UnityEngine;
using UnityEngine.Events;
namespace CelestialJudgment
{
    /// <summary>Plays the effect. Everything is a function of time: Play, Seek and Reset never leave anything behind.</summary>
    [ExecuteAlways, DisallowMultipleComponent, AddComponentMenu("Celestial Judgment/Celestial Judgment VFX")]
    public sealed class CelestialJudgmentVFX : MonoBehaviour
    {
        public enum Quality { Low, Medium, High }
        [Serializable] public sealed class Part { public Transform node; public Renderer renderer; public Light light; public int track, layer; public Quality minimum; public float reach = 10f; public Color colour = Color.white; }

        [Header("Playback")]
        public bool playOnEnable = true;
        public bool loop = true;
        [Min(0f), Tooltip("1 is the authored speed.")] public float speed = 1f;
        [Min(.1f), Tooltip("Stretches what happens after the impact. The descent keeps its weight.")] public float aftermathDuration = 1f;
        [Header("Look")]
        [Min(.01f)] public float size = 1f;
        [Range(0f, 4f)] public float brightness = 1f;
        [Range(0f, 1f), Tooltip("Keeps detail where many layers of light overlap. 0 is purely additive.")] public float highlightControl = .5f;
        [Range(0f, 1f), Tooltip("0 keeps the authored gold and sky blue.")] public float recolour = 0f;
        public Color warmColour = new Color(.96f, .80f, .41f), coolColour = new Color(.73f, .84f, .96f);
        [Header("Lights")]
        public bool dynamicLights = true;
        [Range(0f, 4f)] public float lightIntensity = 1f;
        [Header("Quality")]
        [Tooltip("The shader level is shared by the whole scene; the last instance that changes it wins.")] public Quality quality = Quality.High;
        [Header("Layers")]
        public bool[] layers = { true, true, true, true, true, true, true, true, true, true, true, true };
        [Header("Events")]
        public UnityEvent onImpact = new UnityEvent();
        public UnityEvent onFinished = new UnityEvent();
        [Header("Set up by the builder")]
        public CelestialJudgmentData data;
        public Transform scaleRoot;
        public Part[] parts;

        static readonly int IdTime = Shader.PropertyToID("_CJTime"), IdLook = Shader.PropertyToID("_CJLook"), IdWarm = Shader.PropertyToID("_CJWarm"), IdCool = Shader.PropertyToID("_CJCool"), IdW2E = Shader.PropertyToID("_CJWorldToEffect"), IdE2W = Shader.PropertyToID("_CJEffectToWorld");
        static int appliedQuality = -1;
        MaterialPropertyBlock block; int[][] ids; float clock; bool playing;

        public float Duration => data ? Span(data.Length) : 0f;
        public float ImpactTime => data ? data.hit / (float)data.rate : 0f;
        /// <summary>Seconds since the start, at speed 1.</summary>
        public float Elapsed => clock;
        public bool IsPlaying => playing;
        /// <summary>0 to 1: how far the surroundings should darken. Optional; the effect never changes the scene itself.</summary>
        public float SuggestedDim { get; private set; }

        float Span(float t) => t <= ImpactTime ? t : ImpactTime + (t - ImpactTime) * aftermathDuration;
        float Source(float t) => t <= ImpactTime ? t : ImpactTime + (t - ImpactTime) / aftermathDuration;

        public void Play() { clock = 0f; playing = true; Evaluate(); }
        public void Pause() => playing = false;
        public void Resume() => playing = true;
        /// <summary>Stops and hides the effect.</summary>
        public void ResetEffect() { clock = 0f; playing = false; Hide(); }
        /// <summary>Shows one moment, in seconds.</summary>
        public void Seek(float seconds) { clock = Mathf.Clamp(seconds, 0f, Duration); Evaluate(); }

        void OnEnable() { ids = null; if (!Application.isPlaying) return; if (playOnEnable) Play(); else ResetEffect(); }
        void OnDisable() => Hide();
        void OnValidate() { speed = Mathf.Max(0f, speed); aftermathDuration = Mathf.Max(.1f, aftermathDuration); size = Mathf.Max(.01f, size); if (layers == null || layers.Length != 12) Array.Resize(ref layers, 12); }

        void LateUpdate()
        {
            if (!Application.isPlaying || !playing || !data) return;
            float before = clock; clock += Time.deltaTime * speed;
            bool impact = before < ImpactTime && clock >= ImpactTime, end = clock >= Duration;
            if (end) { if (loop) clock %= Mathf.Max(Duration, .001f); else { clock = Duration; playing = false; } }
            if (end && !loop) Hide(); else Evaluate();
            if (impact) onImpact.Invoke();
            if (end) onFinished.Invoke();
        }
        void Prepare()
        {
            block ??= new MaterialPropertyBlock(); ids = new int[parts.Length][];
            for (int i = 0; i < parts.Length; i++) { var c = data.tracks[parts[i].track].channels; ids[i] = new int[c.Length]; for (int k = 0; k < c.Length; k++) ids[i][k] = k < 11 ? 0 : Shader.PropertyToID(c[k].name); }
        }
        void Hide() { if (parts == null) return; foreach (var p in parts) { if (p.renderer) p.renderer.enabled = false; if (p.light) p.light.enabled = false; } SuggestedDim = 0f; }
        public void ApplyQuality()
        {
            if (appliedQuality == (int)quality) return; appliedQuality = (int)quality;
            if (quality == Quality.Low) Shader.EnableKeyword("CJ_LOW"); else Shader.DisableKeyword("CJ_LOW");
            if (quality == Quality.Medium) Shader.EnableKeyword("CJ_MEDIUM"); else Shader.DisableKeyword("CJ_MEDIUM");
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() => appliedQuality = -1;

        /// <summary>Writes the pose of the current time. No allocations after the first call.</summary>
        public void Evaluate()
        {
            if (!data || parts == null || !scaleRoot) return;
            if (ids == null || ids.Length != parts.Length) Prepare();
            ApplyQuality();
            float t = Source(clock), f = Mathf.Min(t * data.rate, data.frames - 1);
            scaleRoot.localScale = new Vector3(size, size, size);
            Matrix4x4 e2w = scaleRoot.localToWorldMatrix, w2e = scaleRoot.worldToLocalMatrix; float world = scaleRoot.lossyScale.x;
            var look = new Vector4(brightness, recolour, highlightControl, 0f); Color warm = warmColour.linear, cool = coolColour.linear; warm /= Mathf.Max(warm.maxColorComponent, .01f); cool /= Mathf.Max(cool.maxColorComponent, .01f);
            SuggestedDim = data.floor.Length > 2 ? data.Read(data.floor[2], f) : 0f;
            for (int i = 0; i < parts.Length; i++)
            {
                Part p = parts[i]; var c = data.tracks[p.track].channels;
                bool on = data.Step(c[10], f) > .5f && layers[p.layer] && quality >= p.minimum;
                if (p.light)
                {
                    on &= dynamicLights;
                    if (on) { p.node.localPosition = new Vector3(data.Read(c[0], f), data.Read(c[1], f), data.Read(c[2], f)); float q = data.Read(c[c.Length - 1], f) * p.reach * brightness * lightIntensity * world * world; p.light.intensity = q; bool cold = p.colour.b > p.colour.r; p.light.color = Color.Lerp(p.colour, cold ? coolColour : warmColour, recolour); p.light.range = 22f * world; on = q > .001f; }
                    if (p.light.enabled != on) p.light.enabled = on; continue;
                }
                if (p.renderer) { if (p.renderer.enabled != on) p.renderer.enabled = on; if (!on) continue; }
                p.node.localPosition = new Vector3(data.Read(c[0], f), data.Read(c[1], f), data.Read(c[2], f));
                p.node.localRotation = new Quaternion(data.Read(c[3], f), data.Read(c[4], f), data.Read(c[5], f), data.Read(c[6], f)).normalized;
                p.node.localScale = new Vector3(data.Read(c[7], f), data.Read(c[8], f), data.Read(c[9], f));
                if (!p.renderer) continue;
                block.Clear(); block.SetFloat(IdTime, t); block.SetVector(IdLook, look); block.SetVector(IdWarm, warm); block.SetVector(IdCool, cool); block.SetMatrix(IdW2E, w2e); block.SetMatrix(IdE2W, e2w);
                for (int k = 11; k < c.Length; k++) block.SetFloat(ids[i][k], data.Read(c[k], f));
                p.renderer.SetPropertyBlock(block);
            }
        }
    }
}
