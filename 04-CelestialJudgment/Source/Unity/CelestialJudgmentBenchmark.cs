// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Unity.Profiling;
using UnityEngine;
namespace CelestialJudgment
{
    /// <summary>Runs inside a built player: behaviour checks first, then frame times with and without the effect. Writes a text report.</summary>
    public sealed class CelestialJudgmentBenchmark : MonoBehaviour
    {
        readonly StringBuilder log = new StringBuilder(); int errors, fail;
        void Say(string s) { log.AppendLine(s); Debug.Log("CJ " + s); }
        void Check(string n, bool ok, string d = "") { if (!ok) fail++; Say($"{(ok ? "PASS" : "FAIL")} {n} {d}"); }
        static float Pick(List<float> a, float q) { if (a.Count == 0) return -1; a.Sort(); return a[Mathf.Min(a.Count - 1, (int)(a.Count * q))]; }
        IEnumerator Start()
        {
            Application.logMessageReceived += (m, s, t) => { if (t == LogType.Error || t == LogType.Exception || t == LogType.Assert) { errors++; log.AppendLine("CONSOLE " + m); } };
            var demo = FindAnyObjectByType<CelestialJudgmentDemo>(); var fx = demo.effect; demo.buttons = false; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1;
            Say($"{SystemInfo.graphicsDeviceName} | {SystemInfo.graphicsDeviceType} | {SystemInfo.processorType} | {SystemInfo.systemMemorySize} MB | Unity {Application.unityVersion} development player | {Screen.width}x{Screen.height}");
            yield return new WaitForSecondsRealtime(2f);
            if (System.Environment.GetCommandLineArgs().Contains("-shots"))
            {
                fx.Pause(); foreach (var v in new[] { CelestialJudgmentDemo.View.Game, CelestialJudgmentDemo.View.Film }) for (int f = 6; f < 360; f += f >= 114 && f < 180 ? 2 : 6) { demo.view = v; fx.Seek(f / 60f); yield return null; yield return null; ScreenCapture.CaptureScreenshot(Path.Combine(Application.dataPath, $"../shot_{v}_{f:000}.png")); yield return null; yield return null; }
                Application.Quit(errors); yield break;
            }
            // ---- behaviour
            int On() => fx.parts.Count(p => p.renderer && p.renderer.enabled) + fx.parts.Count(p => p.light && p.light.enabled); int impacts = 0, ends = 0; fx.onImpact.AddListener(() => impacts++); fx.onFinished.AddListener(() => ends++);
            fx.ResetEffect(); yield return null; Check("reset hides everything", On() == 0, $"visible {On()}");
            fx.Seek(2.5f); int a = On(); Check("seek shows the impact", a > 10, $"visible {a}"); Vector3 p0 = fx.parts[2].node.position; fx.Seek(5f); fx.Seek(2.5f); Check("seek is repeatable", On() == a && (fx.parts[2].node.position - p0).sqrMagnitude < 1e-10f);
            fx.loop = false; fx.speed = 4f; fx.Play(); float t0 = Time.time; while (fx.IsPlaying) yield return null; float took = Time.time - t0; Check("plays once at 4x speed", Mathf.Abs(took - fx.Duration / 4f) < .1f, $"{took:0.00} s of {fx.Duration / 4f:0.00}"); Check("one impact and one finish event", impacts == 1 && ends == 1, $"{impacts}/{ends}"); Check("nothing left after the end", On() == 0);
            fx.speed = 1f; fx.aftermathDuration = 2f; Check("aftermath duration stretches only the end", Mathf.Abs(fx.Duration - (fx.ImpactTime + (6f - fx.ImpactTime) * 2f)) < .001f, $"{fx.Duration:0.00} s"); fx.aftermathDuration = 1f;
            fx.Seek(2.5f); fx.dynamicLights = false; fx.Evaluate(); Check("lights off", fx.parts.All(p => !p.light || !p.light.enabled)); fx.dynamicLights = true; fx.Evaluate(); Check("lights on", fx.parts.Any(p => p.light && p.light.enabled));
            bool layersOk = true; for (int l = 0; l < 12; l++) { fx.layers[l] = false; fx.Evaluate(); layersOk &= fx.parts.Where(p => p.layer == l).All(p => (!p.renderer || !p.renderer.enabled) && (!p.light || !p.light.enabled)); fx.layers[l] = true; } Check("each of 12 layers switches off", layersOk); fx.size = 2f; fx.Evaluate(); Check("size", Mathf.Abs(fx.scaleRoot.lossyScale.x - 2f) < 1e-4f); fx.size = 1f;
            // ---- cost
            var gc = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "GC Allocated In Frame"); var mem = ProfilerRecorder.StartNew(ProfilerCategory.Memory, "Total Used Memory"); var script = new System.Diagnostics.Stopwatch(); var ft = new FrameTiming[1];
            foreach (var view in new[] { CelestialJudgmentDemo.View.Game, CelestialJudgmentDemo.View.Film }) foreach (var q in new[] { -1, 2, 1, 0 })
            {
                demo.view = view; fx.gameObject.SetActive(true); fx.loop = true; fx.quality = (CelestialJudgmentVFX.Quality)Mathf.Max(q, 0); fx.Play(); if (q < 0) fx.ResetEffect(); yield return new WaitForSecondsRealtime(q < 0 ? 1f : 6.1f);   // first pass warms every shader
                if (q >= 0) fx.Play(); var cpu = new List<float>(40000); var gpu = new List<float>(40000); long alloc = 0; int glitches = 0; float end = Time.realtimeSinceStartup + (q < 0 ? 3f : 12f); int n = 0;
                while (Time.realtimeSinceStartup < end)
                {
                    yield return null; n++; cpu.Add(Time.unscaledDeltaTime * 1000f); FrameTimingManager.CaptureFrameTimings(); if (FrameTimingManager.GetLatestTimings(1, ft) > 0 && ft[0].gpuFrameTime > 0) { float g = (float)ft[0].gpuFrameTime; if (g < 1000f) gpu.Add(g); else glitches++; }
                    if (n > 5) alloc = System.Math.Max(alloc, gc.LastValue);
                }
                Say($"COST {view} {(q < 0 ? "no effect" : ((CelestialJudgmentVFX.Quality)q).ToString())} | frames {n} | frame ms median {Pick(cpu, .5f):0.00} p95 {Pick(cpu, .95f):0.00} p99 {Pick(cpu, .99f):0.00} | gpu ms median {Pick(gpu, .5f):0.00} p95 {Pick(gpu, .95f):0.00} p99 {Pick(gpu, .99f):0.00} | discarded timer glitches {glitches} | managed alloc max {alloc} B/frame");
            }
            var counts = fx.parts.Where(p => p.renderer).ToDictionary(p => p, p => (int)p.renderer.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3);
            for (int q = 2; q >= 0; q--) { fx.quality = (CelestialJudgmentVFX.Quality)q; int dm = 0, tm = 0, df = 0; for (int f = 0; f < 360; f++) { fx.Seek(f / 60f); int d = 0, t = 0; foreach (var p in fx.parts) if (p.renderer && p.renderer.enabled) { int k = p.renderer.sharedMaterial.passCount; d += k; t += counts[p] * k; } if (d > dm) { dm = d; df = f; } tm = Mathf.Max(tm, t); } Say($"LOAD {fx.quality} | effect draw calls at most {dm} (frame {df}) | triangles submitted at most {tm}"); }
            fx.quality = CelestialJudgmentVFX.Quality.High; long b0 = System.GC.GetAllocatedBytesForCurrentThread(); for (int i = 0; i < 360; i++) fx.Seek(i / 60f); Check("Evaluate allocates nothing", System.GC.GetAllocatedBytesForCurrentThread() - b0 == 0, $"{System.GC.GetAllocatedBytesForCurrentThread() - b0} B in 360 calls");
            demo.view = CelestialJudgmentDemo.View.Game; fx.Pause(); foreach (var f in new[] { 130, 150, 165 }) for (int q = 2; q >= 0; q -= 2) { fx.quality = (CelestialJudgmentVFX.Quality)q; fx.Seek(f / 60f); yield return null; yield return null; ScreenCapture.CaptureScreenshot(Path.Combine(Application.dataPath, $"../player_{fx.quality}_{f}.png")); yield return null; yield return null; }
            fx.quality = CelestialJudgmentVFX.Quality.High; for (int i = 0; i < 500; i++) fx.Seek(i % 360 / 60f); script.Start(); for (int i = 0; i < 3600; i++) fx.Seek(i % 360 / 60f); script.Stop(); Say($"SCRIPT Evaluate average {script.Elapsed.TotalMilliseconds / 3600:0.000} ms");
            long m0 = mem.LastValue; fx.speed = 12f; fx.Play(); yield return new WaitForSecondsRealtime(20f); long m1 = mem.LastValue; fx.speed = 1f; Check("memory steady over 40 replays", m1 - m0 < 4000000, $"{m0 / 1e6f:0.0} > {m1 / 1e6f:0.0} MB"); Check("no console errors", errors == 0, errors.ToString());
            // ---- several at once
            var extra = new List<GameObject>(); for (int i = 0; i < 2; i++) { var o = Instantiate(fx.gameObject, new Vector3(i * 14 - 7, 0, 8), Quaternion.identity); extra.Add(o); } demo.view = CelestialJudgmentDemo.View.Game; foreach (var o in extra) o.GetComponent<CelestialJudgmentVFX>().Play(); fx.Play(); yield return new WaitForSecondsRealtime(6f); var three = new List<float>(); float stop = Time.realtimeSinceStartup + 6f; while (Time.realtimeSinceStartup < stop) { yield return null; FrameTimingManager.CaptureFrameTimings(); if (FrameTimingManager.GetLatestTimings(1, ft) > 0 && ft[0].gpuFrameTime > 0) three.Add((float)ft[0].gpuFrameTime); }
            Say($"COST three at once High | gpu ms median {Pick(three, .5f):0.00} p95 {Pick(three, .95f):0.00} p99 {Pick(three, .99f):0.00}");
            Say($"RESULT failed checks {fail} console errors {errors}"); File.WriteAllText(Path.Combine(Application.dataPath, "../benchmark.txt"), log.ToString()); Application.Quit(fail + errors);
        }
    }
}
