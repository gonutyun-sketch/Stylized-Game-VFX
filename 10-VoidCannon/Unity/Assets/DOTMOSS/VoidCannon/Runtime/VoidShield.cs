using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

namespace DOTMOSS.VoidCannon
{
    /// <summary>
    /// A hexagonal shield that is invisible until something hits it. Put it around an object, set the size, and call
    /// <see cref="Hit"/> from your own weapons. A <see cref="VoidCannon"/> finds it without any setup.
    /// </summary>
    [ExecuteAlways, DisallowMultipleComponent, AddComponentMenu("DOTMOSS/Void Shield"), DefaultExecutionOrder(100)]
    public sealed class VoidShield : MonoBehaviour
    {
        /// <summary>All shields that can be hit right now.</summary>
        public static IReadOnlyList<VoidShield> Active => active;
        static readonly List<VoidShield> active = new List<VoidShield>();

        [Header("Shape")]
        [Tooltip("Full size in metres, before the scale of this object.")]
        public Vector3 size = Vector3.one * 2.54f;
        [Range(2f, 10f), Tooltip("2 is a ball or egg, 5 a box with soft edges, 10 nearly a box.")]
        public float squareness = 5f;

        [Header("Behaviour")]
        [Min(0.1f), Tooltip("Seconds of full beam power until the shield reaches its limit.")]
        public float capacity = 11.8f;
        [Min(0.05f), Tooltip("Seconds the shield needs to cool down completely.")]
        public float coolingTime = 1.25f;
        [Min(0f), Tooltip("Seconds the shield stays visible after the last hit.")]
        public float holdTime = 0.08f;
        [Min(0.05f), Tooltip("Seconds it takes to disappear.")]
        public float fadeTime = 1.2f;
        [Range(0f, 1f), Tooltip("0: invisible at rest. Above 0: always faintly visible.")]
        public float restVisibility = 0f;
        [Tooltip("The cells come off when the limit is reached. The shield stops blocking until it is restored.")]
        public bool breakAtLimit;
        [Min(0f), Tooltip("Seconds until a broken shield works again. 0: only Restore() brings it back.")]
        public float restoreAfter = 4f;
        [Range(0.1f, 3f)] public float speed = 1f;

        [Header("Look")]
        public bool embers = true;
        public bool distortion = true;
        public bool lights = true;
        [Range(0f, 4f)] public float lightIntensity = 1f;
        [ColorUsage(false)] public Color calmLight = new Color(0.507f, 0.619f, 1f);
        [ColorUsage(false)] public Color hotLight = new Color(1f, 0.431f, 0.248f);

        [Header("Sound")]
        [Range(0f, 1f)] public float volume = 0.8f;
        public AudioClip activateSound, hitSound, overheatLoop, coolSound, breakSound;

        [Header("Events")]
        public UnityEvent onActivate = new UnityEvent();
        public UnityEvent onHit = new UnityEvent();
        public UnityEvent onLimit = new UnityEvent();
        public UnityEvent onBreak = new UnityEvent();

        // parts, set up in the prefab
        public Transform field;
        public Renderer front, back, sparks, haze;
        public Light glow;
        public AudioSource voice, hum;

        /// <summary>0 calm ... 1 at the limit. Can be set.</summary>
        public float Heat { get => heat; set { heat = Mathf.Clamp01(value); stress = Mathf.Lerp(Start, 1f, heat); } }
        /// <summary>0 invisible ... 1 fully there.</summary>
        public float Presence { get; private set; }
        public bool IsBroken { get; private set; }

        const float Start = 0.14f;      // energy the shield takes before it starts to warm up

        readonly Vector4[] hits = new Vector4[VoidFx.Hits];
        Vector4 hitPower;
        int nextHit;
        float clock, stress, heat, heatRate, energy, energyShown, reveal, lastContact = -1e3f, breakTime, beamPower, energySum;
        Vector3 contact, contactSum, origin, beamPos, beamDir = Vector3.forward;
        bool awake, atLimit, cooling, shown, needDepth, needColor;
        MaterialPropertyBlock block;

        /// <summary>Half size in world metres along the axes of this object.</summary>
        public Vector3 HalfWorld
        {
            get
            {
                var s = transform.lossyScale;
                return new Vector3(Mathf.Max(Mathf.Abs(size.x * s.x), 0.01f), Mathf.Max(Mathf.Abs(size.y * s.y), 0.01f), Mathf.Max(Mathf.Abs(size.z * s.z), 0.01f)) * 0.5f;
            }
        }
        public float MeanHalf { get { var h = HalfWorld; return (h.x + h.y + h.z) / 3f; } }
        /// <summary>World space to a space in which the half size of the shield is 1.</summary>
        public Matrix4x4 WorldToUnit => Matrix4x4.TRS(transform.position, transform.rotation, HalfWorld).inverse;
        float Unit => MeanHalf / 1.27f;

        // ------------------------------------------------------------------------------------------------ control

        /// <summary>A single hit, for example from a bullet. 0.3 is a light shot, 1 a heavy blow.</summary>
        public void Hit(Vector3 worldPoint, float strength = 1f)
        {
            if (IsBroken) return;
            var p = ToField(Snap(worldPoint));
            Wake(p);
            hits[nextHit] = new Vector4(p.x, p.y, p.z, 0f);
            hitPower[nextHit] = strength;
            nextHit = (nextHit + 1) % hits.Length;
            if (energyShown < 0.05f) contact = p;
            stress = Mathf.Min(stress + strength * 0.12f / capacity, 1f);
            lastContact = clock;
            Sound(hitSound, Mathf.Clamp01(0.25f + 0.6f * strength), 1.06f - 0.16f * heat);
            onHit.Invoke();
        }

        /// <summary>Continuous contact with a beam; call it every frame while it lasts.</summary>
        public void Contact(Vector3 worldPoint, Vector3 direction, float power, Vector3 beamOrigin, float mirror)
        {
            if (IsBroken) return;
            var p = ToField(worldPoint);
            Wake(p);
            energySum += power;
            contactSum += p * power;
            beamPos = ToField(beamOrigin);
            beamDir = (Quaternion.Inverse(transform.rotation) * direction).normalized;
            beamPower = mirror;
        }

        /// <summary>Lets the cells come off. The shield no longer stops anything.</summary>
        public void Break()
        {
            if (IsBroken) return;
            if (!awake) Wake(origin);
            reveal = 99f; Presence = 1f;
            IsBroken = true;
            breakTime = 0f;
            Sound(breakSound ? breakSound : coolSound, 1f, 1f);
            onBreak.Invoke();
        }

        /// <summary>Brings a broken shield back, invisible and cold.</summary>
        public void Restore()
        {
            IsBroken = false; breakTime = 0f; awake = atLimit = cooling = false;
            stress = heat = Presence = reveal = 0f;
            for (int i = 0; i < hits.Length; i++) hits[i] = new Vector4(0, 0, 0, 99f);
            hitPower = Vector4.zero;
        }

        /// <summary>Distance along a ray to the surface of the shield.</summary>
        public bool Raycast(Ray ray, out float distance, out Vector3 normal)
        {
            distance = 0f; normal = Vector3.up;
            if (IsBroken || !isActiveAndEnabled) return false;
            var half = HalfWorld;
            var inv = Quaternion.Inverse(transform.rotation);
            Vector3 o = inv * (ray.origin - transform.position), d = inv * ray.direction;
            o = new Vector3(o.x / half.x, o.y / half.y, o.z / half.z);
            d = new Vector3(d.x / half.x, d.y / half.y, d.z / half.z);
            if (Norm(o) < 1f) return false;                         // from inside everything may leave
            float dd = d.sqrMagnitude, b = -Vector3.Dot(o, d) / dd, r2 = (o + d * b).sqrMagnitude;
            if (r2 > 3f || b < 0f) return false;
            // the norm is convex along the ray: find its lowest point, then the first crossing before it
            float lo = Mathf.Max(b - Mathf.Sqrt(3f / dd), 0f), hi = b + Mathf.Sqrt(3f / dd);
            for (int i = 0; i < 40; i++) { float m1 = lo + (hi - lo) / 3f, m2 = hi - (hi - lo) / 3f; if (Norm(o + d * m1) < Norm(o + d * m2)) hi = m2; else lo = m1; }
            float inside = (lo + hi) * 0.5f;
            if (Norm(o + d * inside) > 1f) return false;
            float outside = Mathf.Max(b - Mathf.Sqrt(3f / dd), 0f);
            for (int i = 0; i < 26; i++) { float m = (outside + inside) * 0.5f; if (Norm(o + d * m) > 1f) outside = m; else inside = m; }
            distance = (outside + inside) * 0.5f;
            var p = o + d * distance;
            normal = transform.rotation * new Vector3(Grad(p.x) / half.x, Grad(p.y) / half.y, Grad(p.z) / half.z).normalized;
            return true;
        }

        float Norm(Vector3 p) => Mathf.Pow(Mathf.Pow(Mathf.Abs(p.x), squareness) + Mathf.Pow(Mathf.Abs(p.y), squareness) + Mathf.Pow(Mathf.Abs(p.z), squareness), 1f / squareness);
        float Grad(float x) => Mathf.Sign(x) * Mathf.Pow(Mathf.Abs(x), squareness - 1f);

        // ------------------------------------------------------------------------------------------------ life cycle

        void OnEnable()
        {
            VoidFx.Register();
            if (!active.Contains(this)) active.Add(this);
            Restore();
            energy = energyShown = energySum = 0f;
            lastContact = -1e3f;
            Hide();
        }

        void OnDisable()
        {
            VoidFx.Unregister();
            active.Remove(this);
            if (voice) voice.Stop();
            if (hum) hum.Stop();
            Hide();
        }

        void LateUpdate()
        {
            if (Application.isPlaying) Tick(Time.deltaTime);
        }

        /// <summary>Advances the shield. Called every frame in play mode; call it yourself for previews and captures.</summary>
        public void Tick(float deltaTime)
        {
            float dt = deltaTime * speed;
            clock += dt;
            energy = energySum;
            if (energySum > 0.001f) { contact = contactSum / energySum; lastContact = clock; }
            energySum = 0f; contactSum = Vector3.zero;
            energyShown = energy > 0.001f ? energy : Mathf.MoveTowards(energyShown, 0f, dt * 9f);
            float idle = clock - lastContact;

            // ---- heat
            float before = heat;
            if (energy > 0.001f) stress = Mathf.Min(stress + energy * dt / capacity, 1f);
            else if (idle > 0.12f) stress = Mathf.Max(stress - dt / coolingTime, 0f);
            heat = Mathf.Clamp01((stress - Start) / (1f - Start));
            // the hiss of a hot shield as soon as nothing heats it any more
            if (energy > 0.001f || heat < 0.05f) cooling = false;
            else if (!cooling && idle > 0.12f && heat > 0.12f && !IsBroken) { cooling = true; Sound(coolSound, Mathf.Clamp01(0.3f + heat), 1.1f - 0.1f * heat); }
            if (dt > 1e-5f) heatRate = Mathf.Lerp(heatRate, (heat - before) / dt, 0.2f);
            if (heat >= 0.999f && !atLimit) { atLimit = true; onLimit.Invoke(); if (breakAtLimit) Break(); }
            else if (heat < 0.9f) atLimit = false;

            // ---- presence
            if (awake)
            {
                reveal += dt * 7.6f;
                if (!IsBroken)
                {
                    float left = idle < holdTime ? 1f : 1f - (idle - holdTime) / fadeTime;
                    Presence = left >= 1f ? 1f : Mathf.Max(VoidFx.SS(0f, 1f, left), 0f);
                    if (left <= 0f) { awake = false; Presence = 0f; if (hum) hum.Stop(); }
                }
            }
            else if (restVisibility > 0f && !IsBroken) reveal = 99f;
            if (IsBroken)
            {
                breakTime += dt;
                if (breakTime > 1.6f && awake) { awake = false; Presence = 0f; if (hum) hum.Stop(); }
                if (restoreAfter > 0f && breakTime > restoreAfter) Restore();
            }
            for (int i = 0; i < hits.Length; i++) hits[i].w = Mathf.Min(hits[i].w + dt, 99f);

            float shownPresence = Mathf.Max(Presence, IsBroken ? 0f : restVisibility);
            if (shownPresence <= 0.001f) { if (shown) Hide(); return; }
            Push(shownPresence);
        }

        void Push(float presence)
        {
            if (block == null) block = new MaterialPropertyBlock();
            float unit = Unit, crit = Mathf.Clamp01((heat - 0.6f) / 0.4f);
            Vector3 half = HalfWorld / unit;
            WriteState(block, presence);
            block.SetVector(VoidFx.Distortion, new Vector4(0, 4.2f, 0, 0));
            if (field)
            {
                var s = transform.lossyScale;
                var k = new Vector3(unit / Safe(s.x), unit / Safe(s.y), unit / Safe(s.z));
                if ((field.localScale - k).sqrMagnitude > 1e-10f) field.localScale = k;
            }
            var bounds = new Bounds(Vector3.zero, half * (IsBroken ? 6f : 2.4f));
            Draw(back, true, bounds);
            Draw(front, true, bounds);
            Draw(sparks, embers && (heat > 0.05f || heatRate < -0.01f), new Bounds(Vector3.up, half * 2f + Vector3.one * 7f));
            Draw(haze, distortion, new Bounds(Vector3.zero, Vector3.one * 8.8f));
            shown = true;
            VoidFx.NeedDepth(ref needDepth, distortion);
            VoidFx.NeedColor(ref needColor, distortion);
            float t = clock, on = Mathf.Min(Presence * 1.5f, 1f);
            if (glow)
            {
                glow.color = Color.Lerp(calmLight.linear, hotLight.linear, Mathf.Min(heat * 2.4f, 1f)).gamma;
                VoidFx.Set(glow, lights, lightIntensity * unit * unit * VoidFx.Watt * on * (IsBroken ? Mathf.Clamp01(1f - breakTime * 1.6f) : 1f)
                    * (60f * Presence + 1050f * heat * heat + 950f * crit * (0.5f + 0.5f * Mathf.Sin(t * 53f) * Mathf.Sin(t * 31f))));
            }
            if (hum && overheatLoop && Application.isPlaying)
            {
                hum.volume = volume * Mathf.Clamp01(heat * 1.1f) * on;
                hum.pitch = 0.9f + 0.25f * heat;
                if (heat > 0.02f && !hum.isPlaying) { hum.clip = overheatLoop; hum.loop = true; hum.Play(); }
            }
        }

        /// <summary>Writes the numbers that drive the shaders into a property block, for props that react to the shield.</summary>
        public void WriteState(MaterialPropertyBlock b) => WriteState(b, Presence);

        void WriteState(MaterialPropertyBlock b, float presence)
        {
            float unit = Unit, crit = Mathf.Clamp01((heat - 0.6f) / 0.4f);
            Vector3 half = HalfWorld / unit, up = Quaternion.Inverse(transform.rotation) * Vector3.up;
            float unfolded = reveal >= 90f ? 99f : -0.10f + 1.15f * (1f - Mathf.Exp(-reveal / 0.167f)) + reveal;
            float spread = heat < 0.001f ? -0.55f : -0.55f + 5.15f * Mathf.Pow(heat, 0.92f);
            b.SetVector(VoidFx.SHalf, new Vector4(half.x, half.y, half.z, squareness));
            b.SetVector(VoidFx.SState, new Vector4(unfolded, presence, heat, crit));
            b.SetVector(VoidFx.SState2, new Vector4(spread, clock, energyShown, IsBroken ? breakTime : 0f));
            b.SetVector(VoidFx.SContact, new Vector4(contact.x, contact.y, contact.z, unit));
            b.SetVector(VoidFx.SOrigin, new Vector4(origin.x, origin.y, origin.z, restVisibility));
            b.SetVectorArray(VoidFx.SHits, hits);
            b.SetVector(VoidFx.SHitPower, hitPower);
            b.SetVector(VoidFx.SBeamPos, beamPos);
            b.SetVector(VoidFx.SBeamDir, new Vector4(beamDir.x, beamDir.y, beamDir.z, beamPower * Mathf.Clamp01(energyShown * 3f)));
            b.SetVector(VoidFx.SUp, new Vector4(up.x, up.y, up.z, heatRate));
        }

        static float Safe(float x) => Mathf.Abs(x) < 1e-4f ? 1e-4f : x;

        void Draw(Renderer r, bool on, Bounds bounds)
        {
            VoidFx.Show(r, on && r && r.gameObject.activeInHierarchy);
            if (!on || !r) return;
            r.SetPropertyBlock(block);
            r.localBounds = bounds;
        }

        void Wake(Vector3 p)
        {
            if (awake) return;
            awake = true;
            reveal = 0f;
            Presence = 1f;
            origin = p;
            Sound(activateSound, 1f, 1f);
            onActivate.Invoke();
        }

        Vector3 ToField(Vector3 world) => Quaternion.Inverse(transform.rotation) * (world - transform.position) / Unit;

        Vector3 Snap(Vector3 world)
        {
            var h = HalfWorld;
            var p = Quaternion.Inverse(transform.rotation) * (world - transform.position);
            float n = Norm(new Vector3(p.x / h.x, p.y / h.y, p.z / h.z));
            return n < 1e-4f ? transform.position + transform.up * h.y : transform.position + transform.rotation * (p / n);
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
            VoidFx.Show(front, false); VoidFx.Show(back, false); VoidFx.Show(sparks, false); VoidFx.Show(haze, false);
            VoidFx.Set(glow, false, 0f);
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(0.45f, 0.5f, 1f, 0.8f);
            var h = HalfWorld;
            var rot = transform.rotation;
            for (int axis = 0; axis < 3; axis++)
            {
                Vector3 last = Vector3.zero;
                for (int i = 0; i <= 48; i++)
                {
                    float a = i / 48f * Mathf.PI * 2f, c = Mathf.Cos(a), s = Mathf.Sin(a);
                    var d = axis == 0 ? new Vector3(0, c, s) : axis == 1 ? new Vector3(c, 0, s) : new Vector3(c, s, 0);
                    d /= Norm(d);
                    var p = transform.position + rot * Vector3.Scale(d, h);
                    if (i > 0) Gizmos.DrawLine(last, p);
                    last = p;
                }
            }
        }
    }
}
