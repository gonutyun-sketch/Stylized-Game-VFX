// Explosion - runtime controller. Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
// One component drives the whole prefab: modular particle systems (fire, smoke, dust, sparks, fragments,
// heat haze) plus scripted parts that follow the Blender timing exactly (refraction dome, ground ripple,
// glowing ground ring, flash light). Pool-friendly: Play() restarts from a clean state, nothing is
// allocated per frame, and the finish action can disable, destroy or just report back to a pool.
using System;
using UnityEngine;
using UnityEngine.Rendering;

namespace Dotmoss.VFX
{
    [ExecuteAlways]
    [DisallowMultipleComponent]
    public class ExplosionVFX : MonoBehaviour
    {
        public enum Quality { Low, Medium, High }
        public enum FinishAction { None, Disable, Destroy, Callback }
        public enum Kind { Fire, Smoke, Dust, Spark, Fragment, Heat, Other }

        [Serializable]
        public class Module
        {
            public string name;
            public Kind kind;
            public ParticleSystem system;
            [HideInInspector] public short baseBurst;
            [HideInInspector] public float baseEmission = 1f;
            [HideInInspector] public Color baseTint = Color.white;
        }

        // Timing shared with the Blender scene (seconds from the start of the effect).
        public const float Impact = 0.15f;
        public const float Length = 3.0f;

        [Header("Playback")]
        public bool playOnEnable = true;
        [Min(0.05f)] public float speed = 1f;
        public bool loop;
        public int seed = 3;
        public FinishAction finishAction = FinishAction.Disable;

        [Header("Look")]
        [Min(0.01f)] public float scale = 1f;
        [ColorUsage(false, true)] public Color fireTint = Color.white;
        [Tooltip("Tint over the baked smoke copies (the colours are baked into the flipbook; white keeps them)")]
        public Color smokeColor = Color.white;
        [Tooltip("Tint over the baked ground dust")]
        public Color dustColor = Color.white;
        [ColorUsage(false, true)] public Color sparkTint = Color.white;
        [Range(0f, 4f)] public float emission = 1f;
        [Tooltip("Opacity of the fireball/smoke cloud and the ground dust")]
        [Range(0f, 2f)] public float smokeDensity = 1f;
        [Range(0f, 3f)] public float particleDensity = 1f;

        [Header("Refraction")]
        public bool distortion = true;
        [Range(0f, 4f)] public float distortionStrength = 1f;
        [Range(0.2f, 3f)] public float distortionWidth = 1f;
        public bool heatHaze = true;
        [Range(0f, 4f)] public float heatStrength = 1f;

        [Header("Light")]
        public bool dynamicLight = true;
        [Range(0f, 10f)] public float lightIntensity = 1f;
        public Color lightColor = new Color(1f, 0.64f, 0.29f);

        [Header("Performance")]
        public Quality quality = Quality.High;

        [Header("Parts (filled by the builder)")]
        public Module[] modules = Array.Empty<Module>();
        public Renderer shockDome;
        public Renderer groundRipple;
        public Renderer groundRing;
        public Light flashLight;
        public float flashLightPeak = 40f;

        public event Action<ExplosionVFX> Finished;
        public float Time01 => Mathf.Clamp01(_t / Length);
        public float CurrentTime => _t;
        public bool IsPlaying => _playing;

        static readonly int IdTint = Shader.PropertyToID("_Tint");
        static readonly int IdEmission = Shader.PropertyToID("_Emission");
        static readonly int IdDensity = Shader.PropertyToID("_Density");
        static readonly int IdStrength = Shader.PropertyToID("_Strength");
        static readonly int IdWidth = Shader.PropertyToID("_Width");
        static readonly int IdFade = Shader.PropertyToID("_Fade");
        static readonly int IdProgress = Shader.PropertyToID("_Progress");
        static readonly int IdSeed = Shader.PropertyToID("_Seed");

        MaterialPropertyBlock _mpb;
        float _t;
        bool _playing;
        bool _cached;
        float _domeStrength, _rippleStrength, _domeWidth, _ringEmission;

        void OnEnable()
        {
            Cache();
            if (Application.isPlaying && playOnEnable) Play();
            else ApplyLook();
        }

        void OnDisable()
        {
            _playing = false;
            foreach (var m in modules) if (m.system) m.system.Clear(true);
        }

        void Cache()
        {
            if (_cached) return;
            _mpb ??= new MaterialPropertyBlock();
            foreach (var m in modules)
            {
                if (!m.system) continue;
                var em = m.system.emission;
                if (em.burstCount > 0) m.baseBurst = (short)em.GetBurst(0).count.constant;
                var r = m.system.GetComponent<ParticleSystemRenderer>();
                if (r && r.sharedMaterial && r.sharedMaterial.HasProperty(IdEmission)) m.baseEmission = r.sharedMaterial.GetFloat(IdEmission);
                if (r && r.sharedMaterial && r.sharedMaterial.HasProperty(IdTint)) m.baseTint = r.sharedMaterial.GetColor(IdTint);
            }
            if (shockDome) { _domeStrength = shockDome.sharedMaterial.GetFloat(IdStrength); _domeWidth = shockDome.sharedMaterial.GetFloat(IdWidth); }
            if (groundRipple) _rippleStrength = groundRipple.sharedMaterial.GetFloat(IdStrength);
            if (groundRing) _ringEmission = groundRing.sharedMaterial.GetFloat(IdEmission);
            _cached = true;
        }

        float QualityDensity => quality == Quality.High ? 1f : quality == Quality.Medium ? 0.7f : 0.45f;

        /// <summary>Restart the effect from the beginning (safe to call on a pooled instance).</summary>
        public void Play()
        {
            Cache();
            _t = 0f;
            _playing = true;
            ApplyLook();
            foreach (var m in modules)
            {
                var ps = m.system;
                if (!ps) continue;
                ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
                ps.useAutoRandomSeed = false;
                ps.randomSeed = (uint)(seed * 7919 + m.name.GetHashCode());
                var main = ps.main;
                main.simulationSpeed = speed;
                ps.Play(false);
            }
            UpdateScripted(0f);
        }

        /// <summary>Stop emitting; already spawned particles finish naturally.</summary>
        public void Stop()
        {
            _playing = false;
            foreach (var m in modules) if (m.system) m.system.Stop(false, ParticleSystemStopBehavior.StopEmitting);
        }

        /// <summary>Jump to time t (seconds) and pause: used by previews, tests and timeline scrubbing.</summary>
        public void SetTime(float t)
        {
            Cache();
            ApplyLook();
            _t = Mathf.Max(0f, t);
            _playing = false;
            foreach (var m in modules)
            {
                var ps = m.system;
                if (!ps) continue;
                ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
                ps.useAutoRandomSeed = false;
                ps.randomSeed = (uint)(seed * 7919 + m.name.GetHashCode());
                if (_t > 0f) ps.Simulate(_t, false, true, true);
            }
            UpdateScripted(_t);
        }

        /// <summary>Push the Look / Refraction / Light settings to the renderers.</summary>
        public void ApplyLook()
        {
            Cache();
            transform.localScale = Vector3.one * scale;
            float dens = particleDensity * QualityDensity;
            bool heatOn = heatHaze && quality != Quality.Low;
            foreach (var m in modules)
            {
                var ps = m.system;
                if (!ps) continue;
                bool active = m.kind != Kind.Heat || heatOn;
                if (ps.gameObject.activeSelf != active) ps.gameObject.SetActive(active);
                var em = ps.emission;
                if (em.burstCount > 0 && m.baseBurst > 0 && (m.kind == Kind.Spark || m.kind == Kind.Fragment))
                {
                    var b = em.GetBurst(0);
                    b.count = Mathf.Max(1, Mathf.RoundToInt(m.baseBurst * dens));
                    em.SetBurst(0, b);
                }
                var r = ps.GetComponent<ParticleSystemRenderer>();
                if (!r) continue;
                r.GetPropertyBlock(_mpb);
                switch (m.kind)
                {
                    case Kind.Fire: _mpb.SetColor(IdTint, m.baseTint * fireTint); _mpb.SetFloat(IdEmission, m.baseEmission * emission); _mpb.SetFloat(IdDensity, smokeDensity); break;
                    case Kind.Smoke: _mpb.SetColor(IdTint, m.baseTint * fireTint * smokeColor); _mpb.SetFloat(IdEmission, m.baseEmission * emission); _mpb.SetFloat(IdDensity, smokeDensity); break;
                    case Kind.Dust: _mpb.SetColor(IdTint, m.baseTint * dustColor); _mpb.SetFloat(IdDensity, smokeDensity); break;
                    case Kind.Spark:
                    case Kind.Fragment: _mpb.SetColor(IdTint, m.baseTint * sparkTint); _mpb.SetFloat(IdEmission, m.baseEmission * emission); break;
                    case Kind.Heat: _mpb.SetFloat(IdStrength, 0.012f * heatStrength); break;
                }
                r.SetPropertyBlock(_mpb);
            }
            if (flashLight)
            {
                flashLight.color = lightColor;
                flashLight.shadows = quality == Quality.High ? LightShadows.Soft : LightShadows.None;
            }
        }

        void Update()
        {
            if (!_playing) return;
            _t += UnityEngine.Time.deltaTime * speed;
            UpdateScripted(_t);
            if (_t < Length) return;
            if (loop) { Play(); return; }
            _playing = false;
            Finished?.Invoke(this);
            switch (finishAction)
            {
                case FinishAction.Disable: gameObject.SetActive(false); break;
                case FinishAction.Destroy: if (Application.isPlaying) Destroy(gameObject); break;
            }
        }

        static float Smooth(float a, float b, float x) { float u = Mathf.Clamp01((x - a) / (b - a)); return u * u * (3f - 2f * u); }

        /// <summary>Refraction strength of the blast front (same curve as the Blender scene).</summary>
        public static float ShockEnvelope(float t)
        {
            float tr = t - Impact;
            return Smooth(0f, 0.03f, tr) * Mathf.Exp(Mathf.Max(tr, 0f) * -2.4f) * (1f - Smooth(0.42f, 0.72f, tr));
        }

        public static float ShockRadius(float t) => (1f - Mathf.Exp(Mathf.Max(t - Impact, 0f) * -6.5f)) * 6f + 0.15f;
        public static float RingRadius(float t) => (1f - Mathf.Exp(Mathf.Max(t - Impact, 0f) * -4.8f)) * 4.3f + 0.25f;

        /// <summary>Flash light envelope: core flash, fireball and a low bounce (Blender ENV_LIGHT, combined).</summary>
        public static float LightEnvelope(float t)
        {
            float core = 0.25f * Smooth(0.02f, 0.15f, t) * (1f - Smooth(0.15f, 0.17f, t))
                       + Smooth(0.14f, 0.17f, t) * (1f - Smooth(0.17f, 0.75f, t))
                       + 0.35f * Smooth(0.3f, 0.5f, t) * (1f - Smooth(0.5f, 1.5f, t));
            float fire = Smooth(0.17f, 0.32f, t) * (1f - Smooth(0.45f, 1.5f, t));
            return core * 0.6f + fire * 0.4f;
        }

        void UpdateScripted(float t)
        {
            float env = ShockEnvelope(t);
            bool distOn = distortion && quality != Quality.Low;
            if (shockDome)
            {
                bool on = distOn && env > 0.001f;
                shockDome.enabled = on;
                if (on)
                {
                    float R = ShockRadius(t);
                    shockDome.transform.localScale = new Vector3(R, R * 0.82f, R);
                    shockDome.GetPropertyBlock(_mpb);
                    _mpb.SetFloat(IdFade, env);
                    _mpb.SetFloat(IdStrength, _domeStrength * distortionStrength);
                    _mpb.SetFloat(IdWidth, _domeWidth * distortionWidth);
                    _mpb.SetFloat(IdSeed, seed * 1.37f);
                    shockDome.SetPropertyBlock(_mpb);
                }
            }
            if (groundRipple)
            {
                bool on = distOn && env > 0.001f;
                groundRipple.enabled = on;
                if (on)
                {
                    float R = ShockRadius(t) * 0.98f;
                    groundRipple.transform.localScale = new Vector3(R, 1f, R);
                    groundRipple.GetPropertyBlock(_mpb);
                    _mpb.SetFloat(IdFade, env);
                    _mpb.SetFloat(IdStrength, _rippleStrength * distortionStrength);
                    _mpb.SetFloat(IdSeed, seed * 0.71f);
                    groundRipple.SetPropertyBlock(_mpb);
                }
            }
            if (groundRing)
            {
                float p = (t - Impact) / 0.62f;
                bool on = p > 0f && p < 1f;
                groundRing.enabled = on;
                if (on)
                {
                    float R = RingRadius(t);
                    groundRing.transform.localScale = new Vector3(R, 1f, R);
                    groundRing.GetPropertyBlock(_mpb);
                    _mpb.SetFloat(IdProgress, p);
                    _mpb.SetFloat(IdEmission, _ringEmission * emission);
                    _mpb.SetFloat(IdSeed, seed * 0.37f);
                    groundRing.SetPropertyBlock(_mpb);
                }
            }
            if (flashLight)
            {
                float e = dynamicLight ? LightEnvelope(t) : 0f;
                flashLight.enabled = e > 0.002f;
                flashLight.intensity = flashLightPeak * lightIntensity * e;
                flashLight.range = 14f * scale;
            }
        }

#if UNITY_EDITOR
        void OnValidate()
        {
            if (!isActiveAndEnabled) return;
            _cached = false;
            if (!Application.isPlaying) { Cache(); ApplyLook(); }
        }
#endif
    }
}
