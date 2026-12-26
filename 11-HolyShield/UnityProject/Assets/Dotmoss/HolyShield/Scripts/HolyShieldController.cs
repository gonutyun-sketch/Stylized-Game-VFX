// HOLY SHIELD - Dotmoss
using System;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

namespace Dotmoss.HolyShield
{
    /// <summary>
    /// The shield. Drop the prefab into a scene and call <see cref="RegisterImpact(Vector3,Vector3,float)"/> when something hits it.
    /// Purely visual: it knows nothing about health, damage or teams.
    /// </summary>
    [ExecuteAlways, DisallowMultipleComponent, AddComponentMenu("Dotmoss/Holy Shield")]
    public sealed class HolyShieldController : MonoBehaviour
    {
        public const int MaxImpacts = 32;
        const int MapSize = 192;
        const float ShaderLife = 4.2f;                      // an impact is over after this many seconds of the shader's clock
        const float GatherTime = 0.55f, SettleTime = 1.8f;  // before and after the full power

        [Tooltip("Start active when the object is enabled.")] public bool activateOnEnable = true;
        [Tooltip("Play the full activation right after the start.")] public bool overdriveOnEnable;
        [Tooltip("Stored energy at the start."), Range(0f, 1f)] public float startEnergy;
        [SerializeField, Tooltip("Low: for weak hardware. Medium: for most games. High: finest detail.")] ShieldQuality quality = ShieldQuality.High;
        public ShapeSettings shape = new ShapeSettings();
        public ColorSettings colors = new ColorSettings();
        public LayerSettings layers = new LayerSettings();
        public SurfaceSettings surface = new SurfaceSettings();
        public ImpactSettings impacts = new ImpactSettings();
        public CoronaSettings corona = new CoronaSettings();
        public PurificationSettings purification = new PurificationSettings();
        public OverdriveSettings overdrive = new OverdriveSettings();
        public ParticleSettings particles = new ParticleSettings();
        public ShieldEvents events = new ShieldEvents();

        [Serializable]
        public sealed class Parts
        {
            public MeshRenderer body, corona, orbits;
            public Transform particleRoot;
            public ParticleSystem sparks, wisps, flash, motes;
            public Light light;
            [Tooltip("Shared materials for Low, Medium, High. They are swapped, never copied.")] public Material[] bodyMaterials = new Material[3], coronaMaterials = new Material[3];
            public Material impactMap;
        }
        [Tooltip("Connected in the prefabs. There is normally no reason to change this.")] public Parts parts = new Parts();

        // ---- events for code ----------------------------------------------------------------------------------------------------------
        public event Action<HolyShieldController> Activated, Deactivated, OverdriveStarted, OverdriveEnded;
        public event Action<HolyShieldController, ShieldImpact> Impacted;
        /// <summary>Second value: energy gained.</summary>
        public event Action<HolyShieldController, float> Purified;
        public event Action<HolyShieldController, float> EnergyChanged;

        struct Hit { public Vector3 direction, way; public Color color; public float age, rate, power, size, purify; public bool alive, taken; }

        readonly Hit[] hits = new Hit[MaxImpacts];
        readonly Vector4[] hitA = new Vector4[MaxImpacts], hitB = new Vector4[MaxImpacts], hitC = new Vector4[MaxImpacts], hitD = new Vector4[MaxImpacts];
        readonly RenderTargetIdentifier[] targets = new RenderTargetIdentifier[3];
        readonly RenderTexture[] maps = new RenderTexture[3];
        MaterialPropertyBlock block, mapBlock;
        static CommandBuffer commands;

        bool wanted, registered, mapUsed, dirty = true;
        int alive;
        float presence, energy, pending, flow, clock, burst = -1f, power, gather, pulse, outer, middle, inner, crown, mapIdle, reported = -1f, screenSize = 1f, moteDebt;
        int screenFrame = -1;
        uint seed = 1;

        // ---- state --------------------------------------------------------------------------------------------------------------------
        public ShieldState State => !wanted ? (presence > 0f ? ShieldState.Deactivating : ShieldState.Inactive) : burst >= 0f ? ShieldState.Overdrive : presence < 1f ? ShieldState.Activating : ShieldState.Active;
        public bool IsActive => wanted;
        public bool IsOverdrive => burst >= 0f;
        public bool IsPurifying => purification.enabled;
        /// <summary>0 invisible, 1 fully built up.</summary>
        public float Presence => presence;
        public int ActiveImpacts => alive;
        public ShieldQuality Quality { get => quality; set => SetQualityPreset(value); }
        /// <summary>Centre of the shape in world space.</summary>
        public Vector3 Center => transform.TransformPoint(LocalCenter);

        Vector3 LocalScale => new Vector3(shape.radius, shape.radius * shape.domeHeight, shape.radius);
        float GroundCut => shape.form == ShieldForm.Sphere ? -2f : -shape.domeLift;
        Vector3 LocalCenter => shape.form == ShieldForm.Sphere ? Vector3.zero : new Vector3(0f, shape.domeLift * shape.radius * shape.domeHeight, 0f);
        int ImpactLimit => Mathf.Clamp(Mathf.Min(impacts.maximum, quality == ShieldQuality.Low ? 8 : quality == ShieldQuality.Medium ? 16 : MaxImpacts), 1, MaxImpacts);
        float ParticleShare => particles.amount * (quality == ShieldQuality.Low ? 0.35f : quality == ShieldQuality.Medium ? 0.7f : 1f) * Mathf.Clamp01(screenSize * 4f);

        // ---- public API ---------------------------------------------------------------------------------------------------------------
        public void ActivateShield()
        {
            if (wanted) return;
            wanted = true;
            if (!Application.isPlaying) { presence = 1f; Push(); return; }
            if (surface.activationTime <= 0f) { presence = 1f; RaiseActivated(); }
        }

        public void DeactivateShield()
        {
            if (!wanted) return;
            wanted = false;
            EndOverdrive();
            if (!Application.isPlaying) { presence = 0f; Push(); return; }
            if (surface.deactivationTime <= 0f || presence <= 0f) { presence = 0f; RaiseDeactivated(); }
        }

        public void ToggleShield() { if (wanted) DeactivateShield(); else ActivateShield(); }

        /// <summary>Simple form: point and flight direction in world space, strength 1 is a heavy blow.</summary>
        public bool RegisterImpact(Vector3 worldPosition, Vector3 worldDirection, float strength = 1f) => RegisterImpact(ShieldImpact.At(worldPosition, worldDirection, strength));

        /// <summary>Full form. Returns false when the shield is off or the values make no sense.</summary>
        public bool RegisterImpact(in ShieldImpact impact)
        {
            if (!wanted || !isActiveAndEnabled || !Finite(impact.position) || !(impact.strength > 0f)) return false;
            Vector3 d = ToShield(impact.position);
            if (d.sqrMagnitude < 1e-8f) d = Vector3.up;
            d.Normalize();
            float cut = GroundCut;
            if (d.y < cut) { d.y = 0f; d = (d.sqrMagnitude < 1e-8f ? Vector3.forward : d.normalized) * Mathf.Sqrt(Mathf.Max(1f - cut * cut, 0f)); d.y = cut; d.Normalize(); }
            Vector3 way = Finite(impact.direction) && impact.direction.sqrMagnitude > 1e-8f ? transform.InverseTransformDirection(impact.direction).normalized : -d;
            if (Vector3.Dot(way, d) > 0f) way = Vector3.Reflect(way, d);
            float strength = Mathf.Min(impact.strength, 2f), life = impact.duration > 0f ? impact.duration : impacts.duration, unit = Mathf.Max(shape.radius * Scale, 1e-4f);

            int slot = -1, limit = ImpactLimit; float faintest = float.MaxValue;
            for (int i = 0; i < limit; i++)
            {
                if (!hits[i].alive) { slot = i; break; }
                float left = hits[i].power * Mathf.Exp(-hits[i].age * 1.2f); if (left < faintest) { faintest = left; slot = i; }
            }
            if (hits[slot].alive) Take(ref hits[slot]);
            hits[slot] = new Hit
            {
                direction = d, way = way, color = Linear(impact.color.a > 0f ? impact.color : colors.attackColor), power = strength, rate = ShaderLife / Mathf.Clamp(life, 0.2f, 30f),
                size = impact.radius > 0f ? Mathf.Clamp(impact.radius / (unit * (0.16f + 0.20f * strength)), 0.25f, 4f) : 1f, purify = purification.enabled ? 1f : 0f, alive = true
            };
            pulse = Mathf.Min(pulse + strength * 0.5f, 1.2f);
            if (Application.isPlaying) Splash(hits[slot]);
            Impacted?.Invoke(this, impact); events.onImpact.Invoke(impact);
            return true;
        }

        /// <summary>Where a ray meets the shield. For projectiles without colliders, mouse tests and so on.</summary>
        public bool Raycast(Ray ray, out Vector3 point, out Vector3 normal, float maxDistance = Mathf.Infinity)
        {
            point = normal = Vector3.zero; if (!wanted) return false;
            Vector3 o = ToShield(ray.origin), e = ToShield(ray.origin + ray.direction), d = e - o; float a = d.sqrMagnitude, b = Vector3.Dot(o, d), c = o.sqrMagnitude - 1f, q = b * b - a * c; if (q < 0f || a < 1e-12f) return false; q = Mathf.Sqrt(q);
            for (int i = 0; i < 2; i++)
            {
                float t = (-b + (i == 0 ? -q : q)) / a; if (t < 0f) continue;
                Vector3 p = o + d * t; if (p.y < GroundCut) continue;
                point = transform.TransformPoint(Vector3.Scale(p, LocalScale) + LocalCenter); if ((point - ray.origin).magnitude > maxDistance) return false;
                Vector3 s = LocalScale; normal = transform.TransformDirection(new Vector3(p.x / s.x, p.y / s.y, p.z / s.z)).normalized; return true;
            }
            return false;
        }

        /// <summary>World position of the surface in a direction seen from the centre.</summary>
        public Vector3 SurfacePoint(Vector3 worldDirection)
        {
            Vector3 d = transform.InverseTransformDirection(worldDirection); d = d.sqrMagnitude < 1e-8f ? Vector3.up : d.normalized;
            return transform.TransformPoint(Vector3.Scale(d, LocalScale) + LocalCenter);
        }

        public void SetShieldColor(Color baseColor, Color secondaryColor) { colors.baseColor = baseColor; colors.secondaryColor = secondaryColor; dirty = true; }
        public void SetShieldColor(Color baseColor, Color secondaryColor, Color purifiedColor) { SetShieldColor(baseColor, secondaryColor); colors.purifiedColor = purifiedColor; overdrive.color = purifiedColor; }
        /// <summary>One colour for everything; the lighter tone is derived.</summary>
        public void SetShieldColor(Color color) { SetShieldColor(Color.Lerp(color, Color.white, 0.75f), color); colors.purifiedColor = color; overdrive.color = color; }
        /// <summary>Horizontal radius in units of this object.</summary>
        public void SetShieldScale(float radius) { shape.radius = radius; Sanitize(); }
        public void SetEnergy(float value) { energy = float.IsNaN(value) ? 0f : Mathf.Clamp01(value); pending = 0f; ReportEnergy(); }
        public void AddEnergy(float value) { if (!float.IsNaN(value)) { energy = Mathf.Clamp01(energy + value); ReportEnergy(); } }
        public float GetEnergy() => energy;
        public void ActivatePurification() => purification.enabled = true;
        public void DeactivatePurification() => purification.enabled = false;

        /// <summary>Full power: the energy gathers for half a second, breaks out, holds and settles. Returns false if the shield is off or already there.</summary>
        public bool ActivateOverdrive()
        {
            if (!wanted || burst >= 0f) return false;
            burst = 0f; OverdriveStarted?.Invoke(this); events.onOverdriveStarted.Invoke(); return true;
        }

        /// <summary>Back to a fresh shield: no impacts, no energy, no full activation. Keeps it switched on or off.</summary>
        public void ResetShield()
        {
            for (int i = 0; i < hits.Length; i++) hits[i].alive = false;
            alive = 0; pending = 0f; pulse = 0f; gather = 0f; power = 0f; EndOverdrive(); SetEnergy(0f); presence = wanted ? 1f : 0f;
            Clear(parts.sparks); Clear(parts.wisps); Clear(parts.flash); Clear(parts.motes); Levels(100f);
        }

        public void SetQualityPreset(ShieldQuality value)
        {
            quality = (ShieldQuality)Mathf.Clamp((int)value, 0, 2);
            for (int i = ImpactLimit; i < MaxImpacts; i++) hits[i].alive = false;
            ApplyMaterials();
        }

        // ---- life ---------------------------------------------------------------------------------------------------------------------
        void OnEnable()
        {
            block ??= new MaterialPropertyBlock(); mapBlock ??= new MaterialPropertyBlock(); seed = (uint)(GetHashCode() * 2 + 1);
            Sanitize(); ApplyMaterials(); HolyShieldRendering.Register(this); registered = true;
            flow = 11.3f; clock = 3.7f; presence = 0f; burst = -1f; energy = startEnergy; wanted = false; reported = -1f;
            if (!Application.isPlaying) { wanted = activateOnEnable; presence = wanted ? 1f : 0f; Levels(100f); Push(); return; }
            if (activateOnEnable) ActivateShield();
            Levels(100f); if (overdriveOnEnable) ActivateOverdrive(); Push();
        }

        void OnDisable()
        {
            if (registered) HolyShieldRendering.Unregister(this);
            registered = false; ReleaseMaps();
            for (int i = 0; i < hits.Length; i++) hits[i].alive = false;
            alive = 0; Show(false);
        }

        void OnValidate() { Sanitize(); if (isActiveAndEnabled && block != null) { ApplyMaterials(); if (!Application.isPlaying) { wanted = activateOnEnable; presence = wanted ? 1f : 0f; energy = startEnergy; power = overdriveOnEnable ? 1f : 0f; Levels(100f); Push(); } } }

        /// <summary>Repairs values that would break the rendering, for example after they were set from code.</summary>
        public void Sanitize()
        {
            shape.radius = Fix(shape.radius, 0.01f, 10000f, 3f); shape.domeHeight = Fix(shape.domeHeight, 0.1f, 10f, 1f); shape.domeLift = Fix(shape.domeLift, 0f, 0.95f, 0.4f);
            colors.opacity = Fix(colors.opacity, 0f, 1f, 1f); colors.emission = Fix(colors.emission, 0f, 50f, 1f); Fix(ref colors.baseColor); Fix(ref colors.secondaryColor); Fix(ref colors.purifiedColor); Fix(ref colors.attackColor); Fix(ref overdrive.color);
            surface.plasmaDensity = Fix(surface.plasmaDensity, 0f, 4f, 1f); surface.flowSpeed = Fix(surface.flowSpeed, 0f, 20f, 1f); surface.noiseStrength = Fix(surface.noiseStrength, 0f, 4f, 1f); surface.activationTime = Fix(surface.activationTime, 0f, 60f, 1.4f); surface.deactivationTime = Fix(surface.deactivationTime, 0f, 60f, 0.9f);
            impacts.waveSpeed = Fix(impacts.waveSpeed, 0.05f, 20f, 1f); impacts.waveRange = Fix(impacts.waveRange, 0.05f, 2f, 1f); impacts.deformation = Fix(impacts.deformation, 0f, 3f, 1f); impacts.recoverySpeed = Fix(impacts.recoverySpeed, 0.1f, 10f, 1f); impacts.duration = Fix(impacts.duration, 0.2f, 30f, 3f); impacts.maximum = Mathf.Clamp(impacts.maximum, 1, MaxImpacts);
            corona.size = Fix(corona.size, 0f, 5f, 1f); corona.density = Fix(corona.density, 0f, 2.5f, 1f);
            purification.energyPerImpact = Fix(purification.energyPerImpact, 0f, 1f, 0.14f); purification.absorptionSpeed = Fix(purification.absorptionSpeed, 0.05f, 50f, 1f); purification.energyDecay = Fix(purification.energyDecay, 0f, 10f, 0f); purification.reinforcement = Fix(purification.reinforcement, 0f, 1f, 1f);
            overdrive.duration = Fix(overdrive.duration, 0.1f, 3600f, 5f); overdrive.intensity = Fix(overdrive.intensity, 0f, 3f, 1f); overdrive.size = Fix(overdrive.size, 0.1f, 5f, 1f); particles.amount = Fix(particles.amount, 0f, 5f, 1f); startEnergy = Fix(startEnergy, 0f, 1f, 0f);
            quality = (ShieldQuality)Mathf.Clamp((int)quality, 0, 2); dirty = true;
        }

        void Update()
        {
            if (!Application.isPlaying) return;
            float dt = Time.deltaTime; if (dt <= 0f) return;
            clock += dt; flow += dt * surface.flowSpeed * (1f + 0.9f * power + 0.35f * energy); if (clock > 3600f) clock -= 3600f; if (flow > 7200f) flow -= 7200f;

            if (wanted && presence < 1f) { presence = Mathf.Min(presence + dt / Mathf.Max(surface.activationTime, 1e-3f), 1f); if (presence >= 1f) RaiseActivated(); }
            else if (!wanted && presence > 0f) { presence = Mathf.Max(presence - dt / Mathf.Max(surface.deactivationTime, 1e-3f), 0f); if (presence <= 0f) RaiseDeactivated(); }

            alive = 0;
            for (int i = 0; i < MaxImpacts; i++)
            {
                if (!hits[i].alive) continue;
                hits[i].age += dt * hits[i].rate; if (hits[i].age > 0.32f && !hits[i].taken) Take(ref hits[i]);
                if (hits[i].age > ShaderLife) hits[i].alive = false; else alive++;
            }
            if (pending > 0f)
            {
                float gain = Mathf.Min(pending, (0.02f + pending * 1.6f) * purification.absorptionSpeed * dt); pending -= gain; energy = Mathf.Min(energy + gain, 1f);
            }
            if (purification.energyDecay > 0f && burst < 0f) energy = Mathf.Max(energy - purification.energyDecay * dt, 0f);
            if (energy >= 0.9995f && overdrive.automatic && purification.enabled && wanted && presence >= 1f) ActivateOverdrive();
            Overdrive(dt); Levels(dt); ReportEnergy(); Motes(dt);
        }

        void LateUpdate() { if (!Application.isPlaying) { if (transform.hasChanged) { transform.hasChanged = false; Push(); } return; } Push(); }

        void Overdrive(float dt)
        {
            if (burst < 0f) { power = Mathf.MoveTowards(power, 0f, dt / SettleTime); gather = Mathf.MoveTowards(gather, 0f, dt * 6f); return; }
            float before = burst; burst += dt;
            if (burst < GatherTime) { gather = Mathf.SmoothStep(0f, 1f, burst / GatherTime); return; }
            if (before < GatherTime) { gather = 0f; power = 1f; pulse = 1.2f; Outburst(); }
            gather = 0f; float t = burst - GatherTime, left = 1f - (t - overdrive.duration) / SettleTime; power = Mathf.Clamp01(left);
            if (overdrive.consumeEnergy) energy = Mathf.Min(energy, Mathf.Clamp01(1f - t / Mathf.Max(overdrive.duration, 0.1f)));
            if (left <= 0f) EndOverdrive();
        }

        void EndOverdrive() { if (burst < 0f) return; burst = -1f; OverdriveEnded?.Invoke(this); events.onOverdriveEnded.Invoke(); }

        void Take(ref Hit hit)
        {
            hit.taken = true; if (hit.purify < 0.5f) return;
            float gain = hit.power * purification.energyPerImpact; if (burst < 0f || !overdrive.consumeEnergy) pending += gain;
            if (Application.isPlaying) Glide(hit);
            Purified?.Invoke(this, gain); events.onPurified.Invoke(gain);
        }

        void Levels(float dt)
        {
            pulse *= Mathf.Exp(-dt * 2.6f); float e = energy * purification.reinforcement, p = power * Mathf.Clamp(overdrive.intensity, 0f, 1.5f), calm = 1f - gather; 
            outer = Ease(outer, layers.outer ? (0.55f + 0.30f * e + 0.30f * p + 0.25f * pulse) * Mathf.Lerp(0.6f, 1f, calm) : 0f, dt, 9f); middle = Ease(middle, layers.middle ? 0.60f + 0.35f * e + 0.20f * p + 0.15f * pulse + 0.4f * gather : 0f, dt, 7f);
            inner = Ease(inner, layers.inner ? 0.62f + 0.30f * e + 0.45f * p + 0.15f * pulse : 0f, dt, 5f); crown = Ease(crown, layers.corona ? Mathf.Lerp(0.44f + 0.30f * e + 0.12f * pulse, 0.80f + 0.34f * Mathf.Min(overdrive.intensity, 1.5f), power) * Mathf.Lerp(0.08f, 1f, calm) : 0f, dt, power > 0.99f ? 14f : 6f);
        }

        // ---- to the graphics card -----------------------------------------------------------------------------------------------------
        void Push()
        {
            if (block == null || !parts.body) return;
            bool show = presence > 0f && colors.opacity > 0f; Show(show); if (!show) { ReleaseMaps(); return; }
            bool seen = !Application.isPlaying || parts.body.isVisible || (parts.corona && parts.corona.isVisible); if (dirty) { dirty = false; Place(); } if (!seen) return;
            Shine(); DrawMap(); float t = burst - GatherTime, od = power * overdrive.intensity;
            block.SetVector(HolyShieldRendering.Shape, Pack(LocalScale, GroundCut)); block.SetVector(HolyShieldRendering.Center, Pack(LocalCenter, mapUsed ? MapSize : 0f)); block.SetVector(HolyShieldRendering.Clock, new Vector4(flow, clock, presence, colors.opacity));
            block.SetVector(HolyShieldRendering.Level, new Vector4(outer, middle, inner, crown)); block.SetVector(HolyShieldRendering.Surface, new Vector4(surface.plasmaDensity, surface.noiseStrength, colors.emission, od));
            block.SetVector(HolyShieldRendering.Corona, new Vector4(corona.size * Mathf.Lerp(1f, overdrive.size, power), corona.density, 1f + Mathf.Max(t, 0f) * 1.5f * overdrive.size, burst >= GatherTime && layers.corona ? 1.25f * overdrive.intensity * Mathf.Exp(-t * 2.4f) : 0f));
            block.SetVector(HolyShieldRendering.Rings, new Vector4(layers.orbits && screenSize > 0.05f ? presence * (0.85f + 0.4f * od) * (1f - gather) : 0f, gather, layers.discharges ? 1f : 0f, energy * purification.reinforcement));
            block.SetVector(HolyShieldRendering.Base, Linear(colors.baseColor)); block.SetVector(HolyShieldRendering.Secondary, Linear(colors.secondaryColor)); block.SetVector(HolyShieldRendering.Pure, Vector4.Lerp(Linear(colors.purifiedColor), Linear(overdrive.color), power));
            block.SetTexture(HolyShieldRendering.Map0, mapUsed ? maps[0] : Texture2D.blackTexture); block.SetTexture(HolyShieldRendering.Map1, mapUsed ? maps[1] : Texture2D.blackTexture); block.SetTexture(HolyShieldRendering.Map2, mapUsed ? maps[2] : Texture2D.blackTexture);
            parts.body.SetPropertyBlock(block); if (parts.corona) parts.corona.SetPropertyBlock(block); if (parts.orbits) parts.orbits.SetPropertyBlock(block);
        }

        void DrawMap()
        {
            if (alive == 0 || !parts.impactMap) { mapUsed = false; if (maps[0] && (mapIdle += Time.deltaTime) > 10f) ReleaseMaps(); return; }
            mapIdle = 0f; int n = 0;
            for (int i = 0; i < MaxImpacts; i++)
            {
                if (!hits[i].alive) continue; ref Hit h = ref hits[i];
                hitA[n] = Pack(h.direction, h.age); hitB[n] = Pack(h.way, h.power); hitC[n] = new Vector4(h.color.r, h.color.g, h.color.b, h.size); hitD[n] = new Vector4(h.purify, 0f, 0f, 0f); n++;
            }
            if (!maps[0])
                for (int i = 0; i < 3; i++)
                {
                    maps[i] = new RenderTexture(MapSize, MapSize, 0, GraphicsFormat.R16G16B16A16_SFloat) { name = "Holy Shield Impact Map", hideFlags = HideFlags.HideAndDontSave, filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, useMipMap = false };
                    maps[i].Create(); targets[i] = maps[i];
                }
            mapBlock.SetVectorArray(HolyShieldRendering.HitA, hitA); mapBlock.SetVectorArray(HolyShieldRendering.HitB, hitB); mapBlock.SetVectorArray(HolyShieldRendering.HitC, hitC); mapBlock.SetVectorArray(HolyShieldRendering.HitD, hitD);
            mapBlock.SetVector(HolyShieldRendering.HitInfo, new Vector4(n, impacts.waveSpeed, impacts.waveRange, impacts.recoverySpeed)); mapBlock.SetVector(HolyShieldRendering.HitInfo2, new Vector4(impacts.deformation, 0f, 0f, 0f));
            mapBlock.SetVector(HolyShieldRendering.Center, new Vector4(0f, 0f, 0f, MapSize)); mapBlock.SetVector(HolyShieldRendering.Clock, new Vector4(flow, clock, 0f, 0f));
            commands ??= new CommandBuffer { name = "Holy Shield Impact Map" }; commands.Clear(); commands.SetRenderTarget(targets, targets[0]); commands.DrawProcedural(Matrix4x4.identity, parts.impactMap, 0, MeshTopology.Triangles, 3, 1, mapBlock); Graphics.ExecuteCommandBuffer(commands); mapUsed = true;
        }

        void ReleaseMaps()
        {
            mapUsed = false; mapIdle = 0f;
            for (int i = 0; i < 3; i++) if (maps[i]) { maps[i].Release(); if (Application.isPlaying) Destroy(maps[i]); else DestroyImmediate(maps[i]); maps[i] = null; }
        }

        void Show(bool on)
        {
            if (parts.body && parts.body.enabled != on) parts.body.enabled = on; bool halo = on && layers.corona, ring = on && layers.orbits;
            if (parts.corona && parts.corona.enabled != halo) parts.corona.enabled = halo; if (parts.orbits && parts.orbits.enabled != ring) parts.orbits.enabled = ring;
            bool lit = on && layers.light && layers.lightIntensity > 0f; if (parts.light && parts.light.enabled != lit) parts.light.enabled = lit;
        }

        void Shine()
        {
            if (!parts.light || !parts.light.enabled) return; float unit = shape.radius * Scale, strength = (0.45f + 0.5f * energy + 1.6f * power * overdrive.intensity + 1.1f * pulse) * (1f - 0.7f * gather) * presence * colors.opacity * Mathf.Min(colors.emission, 3f);
            parts.light.range = unit * (2.6f + 1.2f * power); parts.light.intensity = strength * layers.lightIntensity * unit * unit * 1.1f; parts.light.color = power > 0.3f ? overdrive.color : colors.secondaryColor;
        }

        void Place()
        {
            Vector3 c = LocalCenter, s = LocalScale; float reach = 2f * (1f + (1.5f + 1.2f * overdrive.size) * Mathf.Max(corona.size, 0.3f));
            parts.body.localBounds = new Bounds(c, s * 2.45f); if (parts.corona) parts.corona.localBounds = new Bounds(c, s * reach); if (parts.orbits) parts.orbits.localBounds = new Bounds(c, s * 3.1f);
            if (parts.particleRoot) { parts.particleRoot.localPosition = c; parts.particleRoot.localScale = Vector3.one * shape.radius; }
            if (parts.light) parts.light.transform.localPosition = c + Vector3.up * (s.y * 0.55f);
        }

        void ApplyMaterials()
        {
            int q = (int)quality; dirty = true; if (parts.body && parts.bodyMaterials.Length > q && parts.bodyMaterials[q]) parts.body.sharedMaterial = parts.bodyMaterials[q];
            if (parts.corona && parts.coronaMaterials.Length > q && parts.coronaMaterials[q]) parts.corona.sharedMaterial = parts.coronaMaterials[q];
        }

        /// <summary>Called for every camera before it draws. Notes how large the shield appears, for the level of detail.</summary>
        internal bool SeenBy(Camera camera)
        {
            if (!(presence > 0f)) return false; if (camera.cameraType != CameraType.Game) return true;
            float size = shape.radius * Scale, height = camera.orthographic ? camera.orthographicSize : Mathf.Tan(camera.fieldOfView * 0.5f * Mathf.Deg2Rad) * Mathf.Max((camera.transform.position - Center).magnitude - size, 0.01f), share = size / Mathf.Max(height, 1e-4f);
            if (screenFrame != Time.frameCount) { screenFrame = Time.frameCount; screenSize = share; } else screenSize = Mathf.Max(screenSize, share);
            return true;
        }

        // ---- particles: four systems with fixed pools, units of the radius ---------------------------------------------------------------
        void Splash(in Hit h)
        {
            float amount = ParticleShare; if (amount <= 0.001f || !parts.body.isVisible) return; Vector3 up = h.direction, at = Stretch(up), side = Vector3.Cross(up, Mathf.Abs(up.y) > 0.9f ? Vector3.right : Vector3.up).normalized, other = Vector3.Cross(up, side), along = Vector3.ProjectOnPlane(h.way, up);
            float p = h.power, root = Mathf.Sqrt(p); Color c = h.color; var e = new ParticleSystem.EmitParams { applyShapeToPosition = false };
            if (parts.flash) { e.position = at * 1.03f; e.velocity = Vector3.zero; e.startColor = Color.Lerp(c, Color.white, 0.35f); e.startLifetime = 0.30f + 0.16f * p; e.startSize = (0.75f + 1.15f * p) * Mathf.Lerp(1f, h.size, 0.4f); e.rotation = Value() * 360f; parts.flash.Emit(e, 1); }
            if (parts.sparks) for (int i = Count(34f * p * amount); i > 0; i--)
            {
                float a = Value() * 6.2832f, far = Mathf.Pow(Value(), 1.6f); Vector3 v = (side * Mathf.Cos(a) + other * Mathf.Sin(a)) * (0.5f + 1.9f * far) + up * (0.15f + 1.5f * Value() * Value()) + along * 0.6f;
                e.position = at * (1.01f + 0.03f * Value()); e.velocity = v * (0.6f + 0.7f * root); e.startColor = Color.Lerp(c, Color.Lerp(Linear(colors.secondaryColor), Color.white, 0.3f), Value() < 0.35f ? 0.9f : 0.1f); e.startLifetime = 0.28f + 0.75f * Value() * root; e.startSize = 0.010f + 0.020f * Value() * Value(); parts.sparks.Emit(e, 1);
            }
            if (parts.wisps) for (int i = Count(13f * p * Mathf.Min(amount, 1.5f)); i > 0; i--)
            {
                float a = Value() * 6.2832f; Vector3 dir = side * Mathf.Cos(a) + other * Mathf.Sin(a), v = dir * (0.35f + 0.9f * Value()) + up * (0.10f + 0.75f * Value()) + along * 0.5f;
                e.position = at * 1.02f + dir * 0.06f; e.velocity = v * (0.55f + 0.65f * root); Color w = c; w.a = 0.55f + 0.45f * Value(); e.startColor = w; e.startLifetime = 0.35f + 0.55f * Value() * root; e.startSize = (0.22f + 0.34f * Value()) * root * Mathf.Lerp(1f, h.size, 0.5f); parts.wisps.Emit(e, 1);
            }
        }

        // purified energy leaves the point of impact and glides around the shield
        void Glide(in Hit h)
        {
            float amount = ParticleShare; if (amount <= 0.001f || !parts.motes || !parts.body.isVisible) return; Color c = Linear(colors.purifiedColor); var e = new ParticleSystem.EmitParams { applyShapeToPosition = false };
            for (int i = Count(16f * h.power * amount); i > 0; i--)
            {
                Vector3 n = (h.direction + new Vector3(Value() - 0.5f, Value() - 0.5f, Value() - 0.5f) * 0.7f).normalized, v = Vector3.ProjectOnPlane(Vector3.up + new Vector3(Value() - 0.5f, 0f, Value() - 0.5f), n); if (n.y < GroundCut) continue;
                e.position = Stretch(n) * (1.02f + 0.08f * Value()); e.velocity = v * (0.10f + 0.25f * Value()); e.startColor = c; e.startLifetime = 1.0f + 1.4f * Value(); e.startSize = 0.022f + 0.030f * Value() * Value(); parts.motes.Emit(e, 1);
            }
        }

        void Motes(float dt)
        {
            if (!parts.motes || !particles.ambient || presence < 0.5f) return; float rate = (7f + 14f * energy + 60f * power) * ParticleShare * presence; moteDebt = Mathf.Min(moteDebt + rate * dt, 8f); if (moteDebt < 1f || !parts.body.isVisible) return;
            Color c = Linear(power > 0.3f ? overdrive.color : colors.secondaryColor); var e = new ParticleSystem.EmitParams { applyShapeToPosition = false };
            for (; moteDebt >= 1f; moteDebt -= 1f)
            {
                Vector3 n = Sphere(); if (n.y < GroundCut + 0.05f) continue; e.position = Stretch(n) * (1.03f + 0.40f * Mathf.Pow(Value(), 2.5f)); e.velocity = Vector3.Cross(Vector3.up, n) * (0.05f + 0.10f * Value()) + n * (0.04f + 0.55f * power * Value()) + Vector3.up * (0.03f + 0.25f * power * Value());
                e.startColor = c; e.startLifetime = 1.6f + 2.4f * Value(); e.startSize = 0.012f + 0.030f * Mathf.Pow(Value(), 6f) + 0.012f * power; parts.motes.Emit(e, 1);
            }
        }

        void Outburst()
        {
            float amount = ParticleShare * Mathf.Max(overdrive.intensity, 0.2f); if (amount <= 0.001f || !parts.body.isVisible) return; Color c = Linear(overdrive.color); var e = new ParticleSystem.EmitParams { applyShapeToPosition = false };
            if (parts.sparks) for (int i = Count(150f * amount); i > 0; i--)
            {
                Vector3 n = Sphere(); if (n.y < GroundCut) continue; e.position = Stretch(n) * 1.02f; e.velocity = (n + Sphere() * 0.25f) * (0.7f + 2.6f * Value() * Value()) * Mathf.Lerp(1f, overdrive.size, 0.5f); e.startColor = Color.Lerp(c, Color.white, 0.3f * Value()); e.startLifetime = 0.6f + 1.1f * Value(); e.startSize = 0.012f + 0.022f * Value() * Value(); parts.sparks.Emit(e, 1);
            }
            if (parts.motes) for (int i = Count(120f * amount); i > 0; i--)
            {
                Vector3 n = Sphere(); if (n.y < GroundCut) continue; e.position = Stretch(n) * 1.03f; e.velocity = n * (0.25f + 0.9f * Value()) + Vector3.up * 0.15f; e.startColor = c; e.startLifetime = 1.6f + 2.6f * Value(); e.startSize = 0.016f + 0.034f * Mathf.Pow(Value(), 3f); parts.motes.Emit(e, 1);
            }
        }

        // ---- helpers ------------------------------------------------------------------------------------------------------------------
        void RaiseActivated() { Activated?.Invoke(this); events.onActivated.Invoke(); }
        void RaiseDeactivated() { for (int i = 0; i < MaxImpacts; i++) hits[i].alive = false; alive = 0; Deactivated?.Invoke(this); events.onDeactivated.Invoke(); }
        void ReportEnergy() { if (Mathf.Abs(energy - reported) < 0.0005f) return; reported = energy; EnergyChanged?.Invoke(this, energy); events.onEnergyChanged.Invoke(energy); }
        float Scale { get { Vector3 s = transform.lossyScale; return Mathf.Max(Mathf.Abs(s.x), Mathf.Abs(s.z)); } }
        Vector3 ToShield(Vector3 world) { Vector3 p = transform.InverseTransformPoint(world) - LocalCenter, s = LocalScale; return new Vector3(p.x / s.x, p.y / s.y, p.z / s.z); }
        Vector3 Stretch(Vector3 n) => new Vector3(n.x, n.y * shape.domeHeight, n.z);
        float Value() { seed ^= seed << 13; seed ^= seed >> 17; seed ^= seed << 5; return (seed & 0xFFFFFF) / 16777216f; }      // own random numbers: the game's are left alone
        int Count(float x) => (int)(x + Value());
        Vector3 Sphere() { float y = Value() * 2f - 1f, a = Value() * 6.2832f, r = Mathf.Sqrt(1f - y * y); return new Vector3(r * Mathf.Cos(a), y, r * Mathf.Sin(a)); }
        static float Ease(float from, float to, float dt, float speed) => Mathf.Lerp(from, to, 1f - Mathf.Exp(-dt * speed));
        static Vector4 Pack(Vector3 v, float w) => new Vector4(v.x, v.y, v.z, w);
        static Color Linear(Color c) => QualitySettings.activeColorSpace == ColorSpace.Linear ? c.linear : c;
        static bool Finite(Vector3 v) => !(float.IsNaN(v.x) || float.IsNaN(v.y) || float.IsNaN(v.z) || float.IsInfinity(v.x) || float.IsInfinity(v.y) || float.IsInfinity(v.z));
        static float Fix(float v, float min, float max, float fallback) => float.IsNaN(v) || float.IsInfinity(v) ? fallback : Mathf.Clamp(v, min, max);
        static void Fix(ref Color c) { c.r = Fix(c.r, 0f, 100f, 1f); c.g = Fix(c.g, 0f, 100f, 1f); c.b = Fix(c.b, 0f, 100f, 1f); c.a = Fix(c.a, 0f, 1f, 1f); }
        static void Clear(ParticleSystem p) { if (p) p.Clear(); }

        #if UNITY_EDITOR
        void OnDrawGizmosSelected() { Gizmos.matrix = transform.localToWorldMatrix * Matrix4x4.TRS(LocalCenter, Quaternion.identity, LocalScale); Gizmos.color = new Color(1f, 0.85f, 0.6f, 0.25f); Gizmos.DrawWireSphere(Vector3.zero, 1f); }
        #endif
    }
}
