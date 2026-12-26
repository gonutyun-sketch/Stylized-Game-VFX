// HOLY SHIELD - Dotmoss. The demo scene: every function of the shield on buttons, an orbit camera and a self-running show.
using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Dotmoss.HolyShield.Demo
{
    [RequireComponent(typeof(UIDocument))]
    public sealed class HolyShieldDemo : MonoBehaviour
    {
        public HolyShieldController shield;
        public Camera view;
        public Material boltTrail, boltHead;
        public StyleSheet style;
        [Tooltip("Start with the self-running show.")] public bool autoDemo = true;
        [Tooltip("Show the panel.")] public bool showInterface = true;

        struct Bolt { public GameObject body; public TrailRenderer trail; public Vector3 velocity; public float strength; public Color color; public bool flying; }
        readonly Bolt[] bolts = new Bolt[24];
        static readonly (string name, Color baseColor, Color second, Color pure)[] Colours =
        {
            ("Divine", new Color(1f, 0.965f, 0.90f), new Color(1f, 0.86f, 0.68f), new Color(1f, 0.84f, 0.55f)), ("Azure", new Color(0.90f, 0.97f, 1f), new Color(0.50f, 0.78f, 1f), new Color(0.62f, 0.88f, 1f)),
            ("Verdant", new Color(0.94f, 1f, 0.92f), new Color(0.56f, 0.93f, 0.62f), new Color(0.78f, 1f, 0.55f)), ("Rose", new Color(1f, 0.94f, 0.95f), new Color(1f, 0.58f, 0.66f), new Color(1f, 0.74f, 0.62f))
        };
        static readonly Color Attack = new Color(0.62f, 0.34f, 1f);
        VisualElement root, panel, energyFill; Label fps, state, energyText; Slider strength, rate, size; Toggle auto, stream, purify; Button[] presets, tints;
        float yaw, pitch = 9f, distance = 10.5f, wantedYaw, wantedPitch = 9f, wantedDistance = 10.5f, streamTime, showTime, frames, frameTime, sinceStats; int step, shots; bool dragging, moved; Vector2 grab; System.Random random = new System.Random(7);

        void OnEnable()
        {
            root = GetComponent<UIDocument>().rootVisualElement; if (root == null) return; root.Clear(); if (style) root.styleSheets.Add(style); root.AddToClassList("root");
            var stage = new VisualElement { name = "stage" }; stage.AddToClassList("stage"); root.Add(stage);
            stage.RegisterCallback<PointerDownEvent>(e => { dragging = true; moved = false; grab = e.position; stage.CapturePointer(e.pointerId); });
            stage.RegisterCallback<PointerMoveEvent>(e => { if (!dragging) return; Vector2 d = (Vector2)e.position - grab; if (!moved && d.magnitude < 5f) return; moved = true; grab = e.position; wantedYaw += d.x * 0.3f; wantedPitch = Mathf.Clamp(wantedPitch + d.y * 0.2f, -2f, 80f); });
            stage.RegisterCallback<PointerUpEvent>(e => { stage.ReleasePointer(e.pointerId); if (dragging && !moved) Shoot(e.position); dragging = false; });
            stage.RegisterCallback<WheelEvent>(e => wantedDistance = Mathf.Clamp(wantedDistance * Mathf.Exp(e.delta.y * 0.04f), 1.5f, 40f));
            Build(); root.style.display = showInterface ? DisplayStyle.Flex : DisplayStyle.None; yaw = wantedYaw; showTime = 0f; step = 0;
        }

        // ---- interface ----------------------------------------------------------------------------------------------------------------
        void Build()
        {
            panel = new VisualElement(); panel.AddToClassList("panel"); root.Add(panel); var title = new Label("HOLY SHIELD"); title.AddToClassList("title"); panel.Add(title); var by = new Label("DOTMOSS  /  Unity URP"); by.AddToClassList("by"); panel.Add(by);
            auto = Check(panel, "Auto demo", autoDemo, v => { autoDemo = v; showTime = 0f; step = 0; });
            Head("Shield"); var r = Row(); Press(r, "Activate", () => shield.ActivateShield()); Press(r, "Deactivate", () => shield.DeactivateShield()); Press(r, "Reset", () => shield.ResetShield());
            Head("Impacts"); r = Row(); Press(r, "Left", () => Fire(-view.transform.right)); Press(r, "Front", () => Fire(-view.transform.forward)); Press(r, "Right", () => Fire(view.transform.right)); r = Row(); Press(r, "Top", () => Fire(Vector3.up + 0.2f * view.transform.right)); Press(r, "Random", () => Fire(Anywhere())); Press(r, "Volley x8", Volley);
            strength = Slide("Strength", 0.1f, 2f, 1f, null); stream = Check(panel, "Continuous fire", false, v => { if (v) Manual(); }); rate = Slide("Per second", 1f, 15f, 4f, null);
            Head("Divine Purification"); purify = Check(panel, "Purify absorbed magic", shield.purification.enabled, v => { if (v) shield.ActivatePurification(); else shield.DeactivatePurification(); });
            var bar = new VisualElement(); bar.AddToClassList("bar"); energyFill = new VisualElement(); energyFill.AddToClassList("fill"); bar.Add(energyFill); energyText = new Label(); energyText.AddToClassList("bar-text"); bar.Add(energyText); panel.Add(bar); r = Row(); Press(r, "Energy 0", () => shield.SetEnergy(0f)); Press(r, "Energy +25 %", () => shield.AddEnergy(0.25f)); Press(r, "Overdrive", () => { shield.ActivateShield(); shield.ActivateOverdrive(); }).AddToClassList("gold");
            Head("Colour"); r = Row(); tints = new Button[Colours.Length]; for (int i = 0; i < Colours.Length; i++) { int k = i; tints[i] = Press(r, Colours[i].name, () => Tint(k), false); }
            Head("Size"); size = Slide("Radius", 1f, 8f, shield.shape.radius, v => { shield.SetShieldScale(v); wantedDistance = Mathf.Max(wantedDistance, v * 2.2f); }); r = Row(); Press(r, "Dome", () => Form(ShieldForm.Dome), false); Press(r, "Sphere", () => Form(ShieldForm.Sphere), false);
            Head("Quality"); r = Row(); presets = new Button[3]; for (int i = 0; i < 3; i++) { var q = (ShieldQuality)i; presets[i] = Press(r, q.ToString(), () => { shield.SetQualityPreset(q); Mark(); }, false); }
            var corner = new VisualElement { pickingMode = PickingMode.Ignore }; corner.AddToClassList("corner"); root.Add(corner); fps = new Label("- FPS") { pickingMode = PickingMode.Ignore }; fps.AddToClassList("fps"); corner.Add(fps); state = new Label { pickingMode = PickingMode.Ignore }; state.AddToClassList("state"); corner.Add(state);
            var hint = new Label("Drag: orbit     Wheel: zoom     Click the shield: impact") { pickingMode = PickingMode.Ignore }; hint.AddToClassList("hint"); root.Add(hint); Mark(); tints[0].AddToClassList("on");
        }

        void Head(string text) { var l = new Label(text.ToUpperInvariant()); l.AddToClassList("head"); panel.Add(l); }
        VisualElement Row() { var r = new VisualElement(); r.AddToClassList("row"); panel.Add(r); return r; }
        Button Press(VisualElement to, string text, Action act, bool manual = true) { var b = new Button(() => { if (manual) Manual(); act(); }) { text = text, focusable = false }; b.AddToClassList("button"); to.Add(b); return b; }
        Toggle Check(VisualElement to, string text, bool on, Action<bool> set) { var t = new Toggle(text) { value = on, focusable = false }; t.AddToClassList("check"); t.RegisterValueChangedCallback(e => set(e.newValue)); to.Add(t); return t; }
        Slider Slide(string text, float min, float max, float value, Action<float> set) { var s = new Slider(text, min, max) { value = value, showInputField = false, focusable = false }; s.AddToClassList("slide"); if (set != null) s.RegisterValueChangedCallback(e => set(e.newValue)); panel.Add(s); return s; }
        void Mark() { for (int i = 0; i < 3; i++) presets[i].EnableInClassList("on", (int)shield.Quality == i); }
        void Manual() { if (!autoDemo) return; autoDemo = false; auto.SetValueWithoutNotify(false); shield.ActivateShield(); }
        void Tint(int k) { var c = Colours[k]; shield.SetShieldColor(c.baseColor, c.second); shield.colors.purifiedColor = c.pure; shield.overdrive.color = Color.Lerp(c.pure, c.second, 0.4f); for (int i = 0; i < tints.Length; i++) tints[i].EnableInClassList("on", i == k); }
        void Form(ShieldForm f) { shield.shape.form = f; shield.Sanitize(); shield.transform.position = f == ShieldForm.Sphere ? new Vector3(0f, shield.shape.radius * 0.62f, 0f) : Vector3.zero; }

        // ---- attacks ------------------------------------------------------------------------------------------------------------------
        Vector3 Anywhere() { float a = (float)random.NextDouble() * Mathf.PI * 2f, y = 0.05f + 0.85f * (float)random.NextDouble(), r = Mathf.Sqrt(1f - y * y); return new Vector3(r * Mathf.Cos(a), y, r * Mathf.Sin(a)); }
        void Volley() { for (int i = 0; i < 8; i++) Fire(Anywhere(), i * 2.2f); }

        void Shoot(Vector2 at) { var p = RuntimePanelUtils.ScreenToPanel(root.panel, new Vector2(Screen.width, Screen.height)); var ray = view.ViewportPointToRay(new Vector3(at.x / p.x, 1f - at.y / p.y)); if (shield.Raycast(ray, out var point, out _)) { Manual(); shield.RegisterImpact(point, ray.direction, strength.value); } }

        /// <summary>A bolt from this side. later: extra way, so that a volley does not land at once.</summary>
        public void Fire(Vector3 side, float later = 0f, float power = -1f)
        {
            int k = Array.FindIndex(bolts, x => !x.flying); if (k < 0) return; ref Bolt b = ref bolts[k]; side.Normalize(); if (!b.body) Make(ref b); Vector3 target = shield.SurfacePoint(side), from = target + side * (9f + later) + Vector3.Cross(side, Vector3.up) * ((float)random.NextDouble() - 0.5f) * 5f; from.y = Mathf.Max(from.y, 0.6f);
            b.strength = power > 0f ? power : strength.value; b.color = Attack; b.flying = true; b.velocity = (target - from).normalized * 26f; b.body.transform.SetPositionAndRotation(from, Quaternion.identity); b.body.transform.localScale = Vector3.one * Mathf.Lerp(0.5f, 1.3f, b.strength * 0.5f); b.trail.widthMultiplier = Mathf.Lerp(0.35f, 1.1f, b.strength * 0.5f); b.body.SetActive(true); b.trail.Clear(); b.trail.emitting = true;
        }

        void Make(ref Bolt b)
        {
            b.body = new GameObject("Bolt"); b.body.transform.SetParent(transform, false); b.trail = b.body.AddComponent<TrailRenderer>(); b.trail.sharedMaterial = boltTrail; b.trail.time = 0.22f; b.trail.minVertexDistance = 0.25f; b.trail.alignment = LineAlignment.View; b.trail.startColor = Attack; b.trail.endColor = new Color(Attack.r, Attack.g, Attack.b, 0f); b.trail.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var g = new GameObject("Head"); g.transform.SetParent(b.body.transform, false); var p = g.AddComponent<ParticleSystem>(); var m = p.main; m.loop = true; m.startLifetime = 0.12f; m.startSpeed = 0f; m.startSize = 1.1f; m.startColor = Color.Lerp(Attack, Color.white, 0.25f).linear; m.simulationSpace = ParticleSystemSimulationSpace.Local; m.scalingMode = ParticleSystemScalingMode.Hierarchy; m.maxParticles = 8; var e = p.emission; e.rateOverTime = 40f; var s = p.shape; s.enabled = false;
            var r = g.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = boltHead; r.SetActiveVertexStreams(new System.Collections.Generic.List<ParticleSystemVertexStream> { ParticleSystemVertexStream.Position, ParticleSystemVertexStream.Color, ParticleSystemVertexStream.UV, ParticleSystemVertexStream.AgePercent, ParticleSystemVertexStream.StableRandomX });
        }

        void Fly(float dt)
        {
            for (int i = 0; i < bolts.Length; i++)
            {
                ref Bolt b = ref bolts[i]; if (!b.flying) continue; Vector3 p = b.body.transform.position, step_ = b.velocity * dt; float far = step_.magnitude;
                if (shield.Raycast(new Ray(p, step_ / Mathf.Max(far, 1e-5f)), out var point, out _, far)) { shield.RegisterImpact(new ShieldImpact { position = point, direction = b.velocity, strength = b.strength, color = b.color }); b.flying = false; b.body.SetActive(false); }
                else { b.body.transform.position = p + step_; if (p.y < -0.2f || p.sqrMagnitude > 2500f) { b.flying = false; b.body.SetActive(false); } }
            }
        }

        // ---- the show -----------------------------------------------------------------------------------------------------------------
        void Show(float dt)
        {
            showTime += dt; wantedYaw += dt * 5f; if (step == 0) { shield.ResetShield(); shield.DeactivateShield(); shield.ResetShield(); shield.ActivatePurification(); purify.SetValueWithoutNotify(true); step = 1; shots = 0; }
            if (step == 1 && showTime > 0.6f) { shield.ActivateShield(); step = 2; }
            float t = showTime - 3f; Vector3 right = view.transform.right, near = -view.transform.forward; if (t < 0f) return; int due = t < 9f ? (int)(t / 1.5f) + 1 : t < 14f ? 6 + (int)((t - 9f) / 0.28f) : 24;
            while (shots < due && shots < 24) { float g = shots * 2.4f; Vector3 side = shots < 6 ? (shots % 2 == 0 ? -right : right) + Vector3.up * (0.2f + 0.1f * shots) + near * 0.35f : right * Mathf.Cos(g) + near * Mathf.Sin(g) + Vector3.up * (0.15f + 0.7f * Mathf.Repeat(shots * 0.618f, 1f)); Fire(side, 0f, shots < 6 ? 0.8f + 0.08f * shots : 0.45f + 0.4f * Mathf.Repeat(shots * 0.37f, 1f)); shots++; }
            if (step == 2 && t > 15.5f) { shield.SetEnergy(1f); shield.ActivateOverdrive(); step = 3; }
            if (step == 3 && t > 25f) { shield.DeactivateShield(); step = 4; }
            if (step == 4 && t > 27f) { showTime = 0f; step = 0; }
        }

        void Update()
        {
            if (!shield || !view || root == null) return; float dt = Time.deltaTime; if (autoDemo) Show(dt); else if (stream.value) { streamTime += dt * rate.value; for (; streamTime >= 1f; streamTime -= 1f) Fire(Anywhere()); }
            Fly(dt); float k = 1f - Mathf.Exp(-dt * 8f); yaw = Mathf.Lerp(yaw, wantedYaw, k); pitch = Mathf.Lerp(pitch, wantedPitch, k); distance = Mathf.Lerp(distance, wantedDistance, k); Vector3 centre = Vector3.Lerp(shield.transform.position, shield.Center, 0.95f) + Vector3.up * shield.shape.radius * 0.18f; var q = Quaternion.Euler(pitch, yaw, 0f); Vector3 at = centre - q * Vector3.forward * distance; at.y = Mathf.Max(at.y, 0.25f); view.transform.SetPositionAndRotation(at, Quaternion.LookRotation(centre - at));
            float e = shield.GetEnergy(); energyFill.style.width = Length.Percent(e * 100f); frames++; frameTime += Time.unscaledDeltaTime; sinceStats += Time.unscaledDeltaTime; if (sinceStats < 0.5f) return;
            fps.text = $"{frames / Mathf.Max(frameTime, 1e-5f):0} FPS"; state.text = $"{shield.State}   {shield.ActiveImpacts} impacts   {frameTime / Mathf.Max(frames, 1f) * 1000f:0.0} ms"; energyText.text = $"Energy {e * 100f:0} %"; frames = frameTime = sinceStats = 0f;
        }
    }
}
