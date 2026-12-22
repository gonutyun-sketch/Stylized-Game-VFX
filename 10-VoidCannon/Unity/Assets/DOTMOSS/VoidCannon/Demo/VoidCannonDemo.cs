using UnityEngine;

namespace DOTMOSS.VoidCannon.Demo
{
    /// <summary>Plays the 14 second sequence of the showcase video with the normal public functions of cannon and shield.</summary>
    [ExecuteAlways, DefaultExecutionOrder(0)]
    public sealed class VoidCannonDemo : MonoBehaviour
    {
        public VoidCannon cannon;
        public VoidShield shield;
        public Transform cameraPivot;
        public Camera view;
        public Renderer floor, cube;
        public bool sequence = true;
        public bool cameraMove = true;
        public bool showControls = true;
        [Range(-1.5f, 14f), Tooltip("Without play mode the scene shows this moment of the sequence.")]
        public float preview = 10.4f;

        const float FireAt = 1.15f, StopAt = 12f, Lead = 1.5f, LoopAt = 14.4f;
        static readonly float[] SurgeTime = { 3.10f, 4.80f, 6.40f, 7.80f, 9.00f, 10.00f, 10.80f, 11.42f };
        static readonly float[] SurgePower = { 0.55f, 0.65f, 0.75f, 0.85f, 0.95f, 1.05f, 1.15f, 1.35f };
        static readonly Vector2[] Power = { new Vector2(5f, 1f), new Vector2(8.5f, 1.12f), new Vector2(10.6f, 1.30f), new Vector2(11.8f, 1.62f), new Vector2(12f, 1.70f) };
        static readonly int WorldToBeam = Shader.PropertyToID("_VDWorldToBeam"), Shield = Shader.PropertyToID("_VDShield"), Contact = Shader.PropertyToID("_VDContact"), Haze = Shader.PropertyToID("_VDHaze");

        /// <summary>Time in the sequence; the beam fires at 1.15 s, the source starts to charge at -1.5 s.</summary>
        public float Clock { get; private set; } = -Lead;
        int surge;
        bool started, stopped;
        float previewed = float.NaN;
        MaterialPropertyBlock block;

        void Start() { if (Application.isPlaying) Restart(); }

        public void Restart()
        {
            Clock = -Lead;
            surge = 0;
            started = stopped = false;
            cannon.power = 1f;
            cannon.Clear();
            shield.Restore();
        }

        void Update()
        {
            if (Application.isPlaying) { Advance(Time.deltaTime); return; }
            if (previewed == preview || !cannon || !shield) return;
            previewed = preview;
            Show(preview);
        }

        void LateUpdate() { if (cannon && shield) Mirror(); }

        /// <summary>Runs the script of the sequence. Cannon and shield advance on their own in play mode.</summary>
        public void Advance(float dt)
        {
            if (sequence)
            {
                Clock += dt;
                if (!started) { started = true; cannon.chargeTime = FireAt + Lead; cannon.Play(); }
                if (Clock < StopAt)
                {
                    cannon.power = 1f;
                    for (int i = 1; i < Power.Length; i++)
                        if (Clock > Power[i - 1].x) cannon.power = Mathf.Lerp(Power[i - 1].y, Power[i].y, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(Power[i - 1].x, Power[i].x, Clock)));
                }
                while (surge < SurgeTime.Length && Clock >= SurgeTime[surge] - 0.08f) cannon.Pulse(SurgePower[surge++]);
                if (!stopped && Clock >= StopAt) { stopped = true; cannon.Stop(); }
                if (Clock >= LoopAt) Restart();
            }
            if (cameraPivot && cameraMove)
            {
                float a = (Clock + Lead) * 2f * Mathf.PI / 14f;
                cameraPivot.localRotation = Quaternion.Euler(-0.4f * Mathf.Sin(a + 0.9f), -1.375f * Mathf.Sin(a - 0.6f), 0f);
            }
        }

        /// <summary>For captures: shows the sequence at a given time without play mode.</summary>
        public void Show(float time, float step = 1f / 120f)
        {
            Restart();
            float t = -Lead;
            while (t < time - 1e-5f)
            {
                float dt = Mathf.Min(step, time - t);
                Advance(dt);
                cannon.Tick(dt);
                shield.Tick(dt);
                t += dt;
            }
            Mirror();
        }

        // The demo floor and the cube read the same numbers as the effect, so they can mirror it and catch its light.
        public void Mirror()
        {
            if (block == null) block = new MaterialPropertyBlock();
            // a trace of dust in the air: the far end of the floor and the background take on the light of the effect
            var haze = new Color(0.0042f, 0.0048f, 0.0160f) + new Color(0.0010f, 0.0001f, 0.0010f) * Mathf.Max(cannon.Charge01, Mathf.Min(cannon.Energy, 1.2f)) + new Color(0.0055f, 0.0001f, 0.0012f) * (shield.Heat * shield.Heat * shield.Presence);
            if (view) view.backgroundColor = haze.gamma;
            if (floor)
            {
                block.Clear();
                cannon.WriteState(block);
                shield.WriteState(block);
                var toBeam = Matrix4x4.zero;
                toBeam.SetRow(0, new Vector4(0, 0, 1, 0)); toBeam.SetRow(1, new Vector4(-1, 0, 0, 0)); toBeam.SetRow(2, new Vector4(0, 1, 0, 0)); toBeam.SetRow(3, new Vector4(0, 0, 0, 1));
                block.SetMatrix(WorldToBeam, toBeam * cannon.transform.worldToLocalMatrix);
                var c = shield.transform.position;
                block.SetVector(Shield, new Vector4(c.x, c.y, c.z, 1.27f / shield.MeanHalf));
                block.SetVector(Contact, cannon.HitPoint);
                block.SetVector(Haze, haze);
                floor.SetPropertyBlock(block);
            }
            if (cube)
            {
                block.Clear();
                shield.WriteState(block);
                cube.SetPropertyBlock(block);
            }
        }

        void OnGUI()
        {
            if (!showControls || !Application.isPlaying) return;
            float s = Mathf.Max(1f, Screen.height / 900f);
            GUI.matrix = Matrix4x4.Scale(new Vector3(s, s, 1f));
            GUILayout.BeginArea(new Rect(16, 16, 190, 300));
            bool was = sequence;
            sequence = GUILayout.Toggle(sequence, " Play the sequence");
            if (sequence && !was) Restart();
            GUI.enabled = !sequence;
            if (GUILayout.Button(cannon.Phase == VoidCannon.State.Firing || cannon.Phase == VoidCannon.State.Charging ? "Stop" : "Charge and fire"))
            {
                if (cannon.Phase == VoidCannon.State.Firing || cannon.Phase == VoidCannon.State.Charging) cannon.Stop(); else cannon.Play();
            }
            if (GUILayout.Button("Power pulse")) cannon.Pulse(1f);
            if (GUILayout.Button(shield.IsBroken ? "Restore shield" : "Break shield")) { if (shield.IsBroken) shield.Restore(); else shield.Break(); }
            GUI.enabled = true;
            GUILayout.Label("Quality");
            cannon.quality = (VoidQuality)GUILayout.Toolbar((int)cannon.quality, new[] { "Low", "Mid", "High" });
            GUILayout.EndArea();
        }
    }
}
