using System;
using UnityEngine;
using UnityEngine.Events;

namespace DOTMOSS.VoidCannon
{
    /// <summary>
    /// Charges a black sun and fires a dark beam along the blue arrow (forward) of this object.
    /// The beam stops at a <see cref="VoidShield"/> or at a collider. Everything on screen is computed from a few numbers
    /// per frame, there is no simulation that has to run in the background.
    /// </summary>
    [ExecuteAlways, DisallowMultipleComponent, AddComponentMenu("DOTMOSS/Void Cannon"), DefaultExecutionOrder(50)]
    public sealed class VoidCannon : MonoBehaviour
    {
        [Header("Aim")]
        [Tooltip("The cannon keeps turning towards this object. Leave it empty to fire along the blue arrow.")]
        public Transform target;
        [Min(1f), Tooltip("Longest reach of the beam in metres.")]
        public float range = 40f;
        [Tooltip("Stop the beam at colliders. Void Shields always stop it and need no collider.")]
        public bool hitColliders = true;
        public LayerMask hitLayers = ~0;
        [Tooltip("Sparks stay above this object. Optional.")]
        public Transform ground;

        [Header("Timing")]
        public bool playOnEnable = true;
        [Min(0.05f), Tooltip("Seconds the source needs to charge.")]
        public float chargeTime = 2.65f;
        [Min(0f), Tooltip("Seconds until the beam stops by itself. 0: it fires until Stop() is called.")]
        public float fireTime = 0f;
        [Tooltip("Charge again after the beam has faded. Needs a Fire Time.")]
        public bool loop;
        [Range(0.25f, 1.8f), Tooltip("Thickness and energy of the beam.")]
        public float power = 1f;
        [Range(0.1f, 3f)] public float speed = 1f;

        [Header("Look")]
        public VoidQuality quality = VoidQuality.High;
        public bool particles = true;
        public bool distortion = true;
        public bool lights = true;
        [Range(0f, 4f)] public float lightIntensity = 1f;
        [ColorUsage(false), Tooltip("Light at the end of the beam.")]
        public Color contactColor = new Color(0.906f, 0.527f, 1f);
        [ColorUsage(false), Tooltip("Light at the end of the beam when the shield is overheated.")]
        public Color hotContactColor = new Color(1f, 0.450f, 0.260f);

        [Header("Sound")]
        [Range(0f, 1f)] public float volume = 0.8f;
        public AudioClip chargeSound, fireSound, beamLoop, pulseSound, stopSound;

        [Header("Events")]
        public UnityEvent onFire = new UnityEvent();
        public UnityEvent onContact = new UnityEvent();
        public UnityEvent onStop = new UnityEvent();

        // parts, set up in the prefab
        public Renderer source;
        public Renderer beam, stream, inflow, motes, sparks, shards, beamHaze, sourceHaze;
        public Light sourceLight, contactLight;
        public Light[] beamLights = new Light[0];
        public AudioSource voice, hum;

        /// <summary>
        /// True (default): the effect looks the same with Neutral, ACES or no tone mapping. False: it hands out raw HDR colours,
        /// which are brighter and leave the look to your own grading. Applies to all cannons and shields.
        /// </summary>
        public static bool KeepColors { get => VoidFx.KeepColors; set => VoidFx.KeepColors = value; }

        public enum State { Idle, Charging, Firing, Fading }

        /// <summary>What the cannon is doing right now.</summary>
        public State Phase { get; private set; }
        /// <summary>0..1, how far the source is charged.</summary>
        public float Charge01 { get; private set; }
        /// <summary>Energy of the beam at this moment.</summary>
        public float Energy { get; private set; }
        /// <summary>Energy that reaches the surface at this moment.</summary>
        public float ContactEnergy { get; private set; }
        /// <summary>Where the beam ends.</summary>
        public Vector3 HitPoint { get; private set; }
        public Vector3 HitNormal { get; private set; }
        public VoidShield HitShield { get; private set; }
        public Collider HitCollider { get; private set; }

        const float Never = 1e6f;
        static readonly Vector2[] Attack = { new Vector2(0f, 0f), new Vector2(0.07f, 1.30f), new Vector2(0.55f, 0.92f), new Vector2(3.85f, 1f) };
        static readonly Vector2[] Release = { new Vector2(0f, 1f), new Vector2(0.33f, 0.56f), new Vector2(1.25f, 0f) };

        struct Pulsed { public float time, strength, travel; public bool landed; }

        readonly Pulsed[] pulses = new Pulsed[VoidFx.Hits];
        readonly Vector4[] impacts = new Vector4[VoidFx.Hits];
        int nextPulse, nextImpact;
        float clock, tCharge, tFire, tStop, tHit, tGone, chargeAtStop, powerAtStop, contactBlend, flowPower, surfaceSince, heat;
        int surface;                    // 0 none, 1 wall, 2 shield
        UnityEngine.Object lastSurface;
        bool shown, needDepth, needColor;
        MaterialPropertyBlock block, streamBlock;

        /// <summary>World metres per effect unit.</summary>
        public float Unit => Mathf.Max(Mathf.Abs(transform.lossyScale.x), 1e-4f);

        // ------------------------------------------------------------------------------------------------ control

        /// <summary>Charges and then fires.</summary>
        public void Play() { Begin(true); }

        /// <summary>Charges and waits at full charge until <see cref="Fire"/> is called.</summary>
        public void Charge() { Begin(false); }

        void Begin(bool fireWhenReady)
        {
            ResetClock();
            Phase = State.Charging;
            tCharge = 0f;
            autoFire = fireWhenReady;
            Sound(chargeSound, 1f, chargeSound ? Mathf.Clamp(chargeSound.length / chargeTime, 0.5f, 2f) : 1f);
        }
        bool autoFire;

        /// <summary>Fires at once, whatever the charge is.</summary>
        public void Fire()
        {
            if (Phase == State.Firing) return;
            if (Phase == State.Idle || Phase == State.Fading) { ResetClock(); tCharge = -chargeTime; }
            Phase = State.Firing;
            tFire = clock;
            Sound(fireSound, 1f, 1f);
            if (hum && beamLoop && Application.isPlaying) { hum.clip = beamLoop; hum.loop = true; hum.volume = 0f; hum.Play(); }
            onFire.Invoke();
        }

        /// <summary>Shuts the source down; the tail of the beam still runs to the target.</summary>
        public void Stop()
        {
            if (Phase != State.Charging && Phase != State.Firing) return;
            chargeAtStop = Charge01;
            powerAtStop = Phase == State.Firing ? Energy : 0f;
            if (Phase == State.Charging && voice) voice.Stop();
            Phase = State.Fading;
            tStop = clock;
            Sound(stopSound, powerAtStop > 0f ? 1f : 0.4f, 1f);
            onStop.Invoke();
        }

        /// <summary>Sends a surge of energy down the beam. Strength 0.5 is gentle, 1.3 is brutal.</summary>
        public void Pulse(float strength = 1f)
        {
            if (Phase != State.Firing) return;
            pulses[nextPulse] = new Pulsed { time = clock + 0.08f, strength = strength, travel = Mathf.Clamp(Length / 28f, 0.12f, 0.45f) };
            nextPulse = (nextPulse + 1) % pulses.Length;
            Sound(pulseSound, Mathf.Clamp01(0.35f + strength * 0.5f), 1.08f - 0.1f * strength);
        }

        /// <summary>Removes the effect at once.</summary>
        public void Clear()
        {
            Phase = State.Idle;
            ResetClock();
            if (voice) voice.Stop();
            if (hum) hum.Stop();
            Hide();
        }

        /// <summary>Length of the beam in effect units.</summary>
        public float Length { get; private set; } = 6f;

        void ResetClock()
        {
            clock = 0f;
            tCharge = 0f;
            tFire = tStop = tHit = tGone = Never;
            chargeAtStop = powerAtStop = contactBlend = flowPower = heat = Energy = ContactEnergy = Charge01 = 0f;
            surface = 0; lastSurface = null; surfaceSince = 0f;
            for (int i = 0; i < pulses.Length; i++) { pulses[i] = new Pulsed { time = -Never, landed = true }; impacts[i] = new Vector4(-Never, 0, 0, 0); }
        }

        // ------------------------------------------------------------------------------------------------ life cycle

        void OnEnable()
        {
            VoidFx.Register();
            ResetClock();
            Phase = State.Idle;
            Hide();
            if (Application.isPlaying && playOnEnable) Play();
        }

        void OnDisable()
        {
            VoidFx.Unregister();
            Clear();
        }

        void Update()
        {
            if (Application.isPlaying) Tick(Time.deltaTime);
        }

        /// <summary>Advances the effect. Called every frame in play mode; call it yourself for previews and captures.</summary>
        public void Tick(float deltaTime)
        {
            if (Phase == State.Idle) { if (shown) Hide(); return; }
            float dt = deltaTime * speed;
            clock += dt;
            Aim();

            // ---- source and beam
            float launch = 0f, P, resid = 0f;
            if (Phase == State.Charging)
            {
                Charge01 = Mathf.Pow(Mathf.Clamp01((clock - tCharge) / chargeTime), 1.05f);
                if (autoFire && clock - tCharge >= chargeTime) Fire();
            }
            float a = clock - tFire;
            if (Phase == State.Firing)
            {
                Charge01 = Mathf.MoveTowards(Charge01, 1f, dt * 8f);
                P = VoidFx.Key(a, Attack) * power * (1f + 0.045f * VoidFx.Wobble(clock, 2.7f));
                if (fireTime > 0f && a >= fireTime) { Energy = P; Stop(); }
            }
            else P = 0f;
            float down = clock - tStop;
            if (Phase == State.Fading)
            {
                Charge01 = chargeAtStop * (1f - VoidFx.SS(-0.05f, 0.30f, down));
                P = powerAtStop * VoidFx.Key(down, Release);
                resid = 0.20f * (1f - VoidFx.SS(0.10f, 1.15f, down));
                if (down > 2.2f)
                {
                    bool again = loop && fireTime > 0f && Application.isPlaying;
                    Clear();
                    if (again) Play();
                    return;
                }
            }
            Energy = P;
            if (a > -0.03f && a < 5f) launch = 1.45f * (a < 0.015f ? VoidFx.SS(-0.03f, 0.015f, a) : Mathf.Exp(-(a - 0.015f) / 0.26f));
            float head = a < 0f ? -1.5f : -0.9f + a * 78f, tail = down < 0f ? -9f : -1.8f + down * 36f;

            // ---- pulses
            float pulseAt = -9f, pulseAmp = 0f, impact = 0f;
            for (int i = 0; i < pulses.Length; i++)
            {
                float age = clock - pulses[i].time, x = age / Mathf.Max(pulses[i].travel, 0.01f);
                if (age > -0.10f && age < 3f) launch += pulses[i].strength * (age < 0f ? VoidFx.SS(-0.10f, 0f, age) : Mathf.Exp(-age / 0.22f));
                if (x > -0.4f && x < 1.6f) { pulseAt = x * Length; pulseAmp = pulses[i].strength; }
                if (!pulses[i].landed && x >= 1f) { pulses[i].landed = true; if (contactBlend > 0.3f) Land(pulses[i].strength); }
            }

            // ---- contact
            if (surface != 0 && Phase == State.Firing && tHit > clock && head > Length + 2.2f)
            {
                tHit = clock;
                Land(1.25f * Mathf.Min(power, 1.4f));
                onContact.Invoke();
            }
            if (Phase == State.Fading && tHit < clock && tGone > clock && tail > Length + 2.1f) tGone = clock;
            bool touching = surface != 0 && tHit <= clock && tGone > clock && head > Length;
            contactBlend = Mathf.MoveTowards(contactBlend, touching ? 1f : 0f, dt * (touching ? 18f : 8f));
            ContactEnergy = P * contactBlend;
            for (int i = 0; i < impacts.Length; i++) { float age = clock - impacts[i].x; if (age >= 0f && age < 3f) impact += impacts[i].y * Mathf.Exp(-age / 0.22f); }
            float gone = clock - tGone;
            if (gone < 0f) flowPower = Mathf.Max(ContactEnergy, flowPower - dt * 4f);
            float flow = gone < 0f ? flowPower : flowPower * (1f - 0.55f * VoidFx.SS(0f, 0.35f, gone)) * (1f - VoidFx.SS(0.1f, 1.1f, gone));

            var shield = HitShield;
            if (shield && ContactEnergy > 0.001f) shield.Contact(HitPoint, transform.forward, ContactEnergy, transform.position, Energy);
            heat = shield ? shield.Heat : Mathf.MoveTowards(heat, 0f, dt);

            // ---- hand everything to the shaders
            float unit = Unit;
            if (block == null) { block = new MaterialPropertyBlock(); streamBlock = new MaterialPropertyBlock(); }
            Vector3 n = VoidFx.ToBeam(transform.InverseTransformDirection(HitNormal));
            float step = quality == VoidQuality.High ? 1f : quality == VoidQuality.Medium ? 1.55f : 2.3f;
            var up = VoidFx.ToBeam(transform.InverseTransformDirection(Vector3.up));
            Matrix4x4 toShield = shield ? shield.WorldToUnit * transform.localToWorldMatrix * VoidFx.FromBeam : Matrix4x4.identity;
            var shape = shield ? new Vector4(shield.squareness, shield.MeanHalf / unit, heat, step) : new Vector4(5f, 1f, heat, step);
            state0 = new Vector4(Charge01, P, launch, clock);
            state1 = new Vector4(head, tail, pulseAt, pulseAmp);
            state2 = new Vector4(Length, resid, unit, ContactEnergy);
            state3 = new Vector4(flow, impact, clock - Mathf.Max(tHit, surfaceSince), gone);
            stateHit = new Vector4(n.x, n.y, n.z, surface);
            stateShield = shape;
            stateMatrix = toShield;
            WriteState(block);
            block.SetVector(VoidFx.Times, new Vector4(tFire, tStop, tHit, Mathf.Min(tGone, tStop + 0.3f)));
            block.SetVectorArray(VoidFx.PulseHits, impacts);
            block.SetVector(VoidFx.PulseUp, new Vector4(up.x, up.y, up.z, ground ? (ground.position.y - transform.position.y) / unit : -1e5f));
            block.SetVector(VoidFx.Distortion, new Vector4(a > 0f ? a : 0f, 2.3f, 0, 0));

            bool on = P > 0.001f;
            Draw(source, Charge01 > 0.001f, block, new Bounds(Vector3.zero, Vector3.one * 3.2f));
            Draw(beam, on, block, new Bounds(new Vector3(0, 0, Length * 0.5f), new Vector3(2.8f, 2.8f, Length + 1.4f)));
            var reach = new Bounds(new Vector3(0, 0, Length * 0.5f), new Vector3(3.6f, 3.6f, Length + 4f));
            Draw(inflow, particles && Charge01 > 0.001f, block, new Bounds(Vector3.zero, Vector3.one * 3.6f));
            Draw(motes, particles && on, block, reach);
            Draw(shards, particles && on, block, reach);
            Draw(sparks, particles && tHit < clock && gone < 1.3f, block, new Bounds(new Vector3(0, 0, Length), Vector3.one * 12f));
            bool bend = distortion && quality != VoidQuality.Low;
            Draw(beamHaze, bend && on, block, new Bounds(new Vector3(0, 0, Length * 0.5f), new Vector3(4.8f, 4.8f, Length + 1.4f)));
            if (bend && sourceHaze)
            {
                float ring = a > 0f && a < 0.7f ? Mathf.Clamp(1.5f + a * 8.5f, 2.8f, 6.5f) : 2.8f;
                block.SetVector(VoidFx.Distortion, new Vector4(a > 0f && a < 2f ? a : 0f, ring, 0, 0));
                Draw(sourceHaze, Charge01 > 0.01f || (a > 0f && a < 0.7f), block, new Bounds(Vector3.zero, Vector3.one * ring * 2.1f));
            }
            else VoidFx.Show(sourceHaze, false);
            DrawStream(shield, unit, flow, step);
            shown = true;
            VoidFx.NeedDepth(ref needDepth, true);
            VoidFx.NeedColor(ref needColor, bend);

            Lights(unit, launch, P, pulseAt, pulseAmp, head, tail, impact);
            if (hum && beamLoop && Application.isPlaying)
            {
                hum.volume = volume * Mathf.Clamp01(P * 0.75f);
                hum.pitch = 0.92f + 0.10f * Mathf.Min(P, 1.7f) + 0.10f * heat;
                if (P < 0.01f && hum.isPlaying && Phase == State.Fading) hum.Stop();
            }

            void DrawStream(VoidShield s, float u, float energy, float stepLength)
            {
                bool visible = stream && energy > 0.001f && surface != 0;
                if (!visible) { VoidFx.Show(stream, false); return; }
                var tr = stream.transform;
                Vector3 back = -transform.forward, hit, half = Vector3.one, dir;
                Vector4 hull;
                if (s)
                {
                    tr.SetPositionAndRotation(s.transform.position, s.transform.rotation);
                    half = s.HalfWorld / u;
                    hit = Quaternion.Inverse(tr.rotation) * (HitPoint - tr.position) / u;
                    dir = Quaternion.Inverse(tr.rotation) * back;
                    float around = Mathf.Max(half.x, half.y, half.z) * 1.41f + 0.96f;
                    hull = around < 3.7f ? new Vector4(0, 0, 0, around) : new Vector4(hit.x, hit.y, hit.z, 3.7f);
                }
                else
                {
                    var t = Vector3.Cross(HitNormal, Mathf.Abs(HitNormal.y) < 0.9f ? Vector3.up : Vector3.forward);
                    tr.SetPositionAndRotation(HitPoint, Quaternion.LookRotation(t, HitNormal));
                    hit = Vector3.zero;
                    dir = Vector3.up;
                    hull = new Vector4(0, 0, 0, 2.9f);
                }
                var e = Vector3.Cross(dir, Quaternion.Inverse(tr.rotation) * transform.up);
                if (e.sqrMagnitude < 1e-3f) e = Vector3.Cross(dir, Quaternion.Inverse(tr.rotation) * transform.right);
                WriteState(streamBlock);
                streamBlock.SetVector(VoidFx.StreamHit, hit);
                streamBlock.SetVector(VoidFx.StreamHull, hull);
                streamBlock.SetVector(VoidFx.StreamN, dir);
                streamBlock.SetVector(VoidFx.StreamE, e.normalized);
                streamBlock.SetVector(VoidFx.StreamHalf, half);
                // the centre of the bounds decides the drawing order: shifted to the contact, the stream lies outside of the shield
                Vector3 mid = Vector3.Lerp(hull, hit, 0.35f);
                Draw(stream, true, streamBlock, new Bounds(mid, Vector3.one * (hull.w * 2.1f + 2f * (mid - (Vector3)hull).magnitude)));
            }
        }

        Vector4 state0, state1, state2, state3, stateHit, stateShield;
        Matrix4x4 stateMatrix = Matrix4x4.identity;

        /// <summary>Writes the numbers that drive the shaders into a property block, for floors or props that mirror the effect.</summary>
        public void WriteState(MaterialPropertyBlock b)
        {
            b.SetVector(VoidFx.State0, state0);
            b.SetVector(VoidFx.State1, state1);
            b.SetVector(VoidFx.State2, state2);
            b.SetVector(VoidFx.State3, state3);
            b.SetVector(VoidFx.Hit, stateHit);
            b.SetVector(VoidFx.Shield, stateShield);
            b.SetMatrix(VoidFx.BeamToShield, stateMatrix);
        }

        static void Draw(Renderer r, bool on, MaterialPropertyBlock b, Bounds bounds)
        {
            VoidFx.Show(r, on && r && r.gameObject.activeInHierarchy);
            if (!on || !r) return;
            r.SetPropertyBlock(b);
            r.localBounds = bounds;
        }

        void Land(float strength)
        {
            impacts[nextImpact] = new Vector4(clock, strength, 0, 0);
            nextImpact = (nextImpact + 1) % impacts.Length;
            if (HitShield) HitShield.Hit(HitPoint, strength);
        }

        // ------------------------------------------------------------------------------------------------ aiming

        void Aim()
        {
            if (target)
            {
                var to = target.position - transform.position;
                if (to.sqrMagnitude > 1e-4f) transform.rotation = Quaternion.LookRotation(to, Mathf.Abs(to.normalized.y) < 0.99f ? Vector3.up : Vector3.forward);
            }
            if (Phase == State.Fading && tGone < clock) return;         // keep the last surface while the remains run off
            var ray = new Ray(transform.position, transform.forward);
            float best = range;
            VoidShield shield = null;
            Collider wall = null;
            Vector3 normal = -ray.direction;
            for (int i = 0; i < VoidShield.Active.Count; i++)
                if (VoidShield.Active[i].Raycast(ray, out float d, out Vector3 n) && d < best) { best = d; shield = VoidShield.Active[i]; normal = n; }
            if (hitColliders && Physics.Raycast(ray, out RaycastHit h, best, hitLayers, QueryTriggerInteraction.Ignore))
            {
                best = h.distance; shield = null; wall = h.collider; normal = h.normal;
            }
            HitPoint = ray.GetPoint(best);
            HitNormal = normal;
            Length = Mathf.Max(best / Unit, 0.5f);
            UnityEngine.Object now = shield ? shield : (UnityEngine.Object)wall;
            if (now)
            {
                if (now != lastSurface) { surfaceSince = clock; lastSurface = now; }
                surface = shield ? 2 : 1;
                HitShield = shield; HitCollider = wall;
            }
            else { surface = 0; HitShield = null; HitCollider = null; lastSurface = null; }
        }

        // ------------------------------------------------------------------------------------------------ light and sound

        void Lights(float unit, float launch, float P, float pulseAt, float pulseAmp, float head, float tail, float impact)
        {
            float k = lightIntensity * unit * unit * VoidFx.Watt, t = clock;
            bool on = lights;
            float c = Charge01;
            VoidFx.Set(sourceLight, on, k * ((700f + 1500f * (1f - Mathf.Min(P * 1.5f, 1f))) * c * c * (1f + 0.12f * Mathf.Sin(t * 41f) + 0.10f * Mathf.Sin(t * 67f)) + 3000f * launch));
            int count = beamLights.Length, use = quality == VoidQuality.High ? count : quality == VoidQuality.Medium ? Mathf.Min(count, 2) : Mathf.Min(count, 1);
            for (int i = 0; i < count; i++)
            {
                if (i >= use) { VoidFx.Set(beamLights[i], false, 0f); continue; }
                float x = Length * (i + 0.5f) / use, d = (pulseAt - x) / 0.9f;
                float e = 105f * 5f / use * P * (1f + 1.8f * pulseAmp * Mathf.Exp(-d * d)) * Mathf.Clamp01(head - x) * Mathf.Clamp01(x - tail) * (1f + 0.12f * Mathf.Sin(t * (37f + 7f * i)));
                if (beamLights[i]) beamLights[i].transform.localPosition = new Vector3(0, 0, x);
                VoidFx.Set(beamLights[i], on, k * e);
            }
            if (contactLight)
            {
                contactLight.transform.position = HitPoint - transform.forward * (0.42f * unit);
                float h = Mathf.Min(heat * 1.5f, 1f);
                contactLight.color = Color.Lerp(contactColor.linear, hotContactColor.linear, h).gamma;
                VoidFx.Set(contactLight, on, k * 0.5f * (430f * ContactEnergy + 620f * impact * Mathf.Clamp01(contactBlend * 3f)));
            }
        }

        void Sound(AudioClip clip, float level, float pitch)
        {
            if (!clip || !voice || !Application.isPlaying) return;
            voice.pitch = pitch;
            voice.PlayOneShot(clip, level * volume);
        }

        void Hide()
        {
            shown = false;
            VoidFx.NeedDepth(ref needDepth, false);
            VoidFx.NeedColor(ref needColor, false);
            state0 = state1 = state3 = stateHit = Vector4.zero;
            state2 = new Vector4(Length, 0f, Unit, 0f);
            VoidFx.Show(source, false); VoidFx.Show(beam, false); VoidFx.Show(stream, false); VoidFx.Show(inflow, false); VoidFx.Show(motes, false);
            VoidFx.Show(sparks, false); VoidFx.Show(shards, false); VoidFx.Show(beamHaze, false); VoidFx.Show(sourceHaze, false);
            VoidFx.Set(sourceLight, false, 0f); VoidFx.Set(contactLight, false, 0f);
            foreach (var l in beamLights) VoidFx.Set(l, false, 0f);
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(0.65f, 0.25f, 1f, 0.9f);
            float u = Unit;
            Gizmos.DrawWireSphere(transform.position, 0.36f * u);
            Gizmos.DrawRay(transform.position, transform.forward * Mathf.Min(range, 12f * u));
        }
    }
}
