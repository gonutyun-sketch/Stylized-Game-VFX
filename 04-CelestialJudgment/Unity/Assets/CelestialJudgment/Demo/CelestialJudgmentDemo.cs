// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
using UnityEngine;
namespace CelestialJudgment
{
    /// <summary>Demo only: replays the film camera or a fixed game camera and darkens the demo ground. The prefab does not need it.</summary>
    [RequireComponent(typeof(Camera))]
    public sealed class CelestialJudgmentDemo : MonoBehaviour
    {
        public enum View { Film, Game, Free }
        public CelestialJudgmentVFX effect; public Renderer ground; public View view = View.Game; public Color backdrop = new Color(.0141f, .0141f, .0141f); public bool buttons = true;
        static readonly int Emission = Shader.PropertyToID("_EmissionColor"); Camera cam; MaterialPropertyBlock block;
        void LateUpdate() => Apply();
        public void Apply()
        {
            if (!effect || !effect.data) return; if (!cam) cam = GetComponent<Camera>(); block ??= new MaterialPropertyBlock();
            if (view != View.Free)
            {
                var d = effect.data; int o = view == View.Film ? 0 : 9; float t = effect.Elapsed, h = effect.ImpactTime, f = (t <= h ? t : h + (t - h) / effect.aftermathDuration) * d.rate;
                Vector3 V(int i) => new Vector3(d.Read(d.camera[o + i], f), d.Read(d.camera[o + i + 1], f), d.Read(d.camera[o + i + 2], f));
                transform.SetPositionAndRotation(effect.transform.position + V(0) * effect.size, Quaternion.LookRotation(V(3), V(6)));
                cam.fieldOfView = 2f * Mathf.Atan(12f / (view == View.Film ? 33f : 24f)) * Mathf.Rad2Deg;
            }
            Color c = backdrop * (1f - effect.SuggestedDim); c.a = 1f; cam.backgroundColor = c.gamma;
            if (ground) { block.SetVector(Emission, c); ground.SetPropertyBlock(block); }
        }
        void OnGUI()
        {
            if (!buttons) return; GUILayout.BeginArea(new Rect(12, 12, 170, 130));
            if (GUILayout.Button("Replay")) effect.Play();
            if (GUILayout.Button("Camera: " + view)) view = view == View.Game ? View.Film : View.Game;
            if (GUILayout.Button("Quality: " + effect.quality)) effect.quality = (CelestialJudgmentVFX.Quality)(((int)effect.quality + 1) % 3);
            if (GUILayout.Button("Lights: " + (effect.dynamicLights ? "On" : "Off"))) effect.dynamicLights = !effect.dynamicLights;
            GUILayout.EndArea();
        }
    }
}
