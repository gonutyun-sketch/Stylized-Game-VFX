// Explosion - performance test used by the measurement player build. Plays explosions on a loop from a pool,
// records frame time (and GPU time when the platform reports it) and writes a JSON report next to the player.
// Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;

namespace Dotmoss.VFX
{
    public class ExplosionPerfRunner : MonoBehaviour
    {
        public ExplosionPool pool;
        public float warmup = 3f;
        public float caseSeconds = 12f;
        public int[] concurrent = { 1, 4, 8 };
        [Tooltip("Save one screenshot per case next to the player, as proof of what was measured")]
        public bool screenshots = true;

        readonly List<float> _cpu = new List<float>(4096);
        readonly List<float> _gpu = new List<float>(4096);
        readonly StringBuilder _json = new StringBuilder();
        readonly FrameTiming[] _ft = new FrameTiming[1];
        int _case = -1;
        float _clock, _spawnClock;
        int _seed;
        bool _shot;

        void Start()
        {
            QualitySettings.vSyncCount = 0;
            Application.targetFrameRate = -1;
            Screen.SetResolution(1920, 1080, FullScreenMode.Windowed);
            _json.Append("{\"gpu\":\"").Append(SystemInfo.graphicsDeviceName).Append("\",\"api\":\"")
                 .Append(SystemInfo.graphicsDeviceType).Append("\",\"unity\":\"").Append(Application.unityVersion)
                 .Append("\",\"cases\":[");
        }

        void Update()
        {
            _clock += Time.unscaledDeltaTime;
            if (_case < 0) { if (_clock > warmup) Next(); return; }
            int n = concurrent[_case];
            _spawnClock += Time.deltaTime;
            if (_spawnClock >= ExplosionVFX.Length / n)
            {
                _spawnClock = 0f;
                float a = _seed * 2.39996f;
                var pos = n == 1 ? Vector3.zero : new Vector3(Mathf.Cos(a) * 3f, 0f, Mathf.Sin(a) * 3f);
                pool.Spawn(pos, 1f, _seed++);
            }
            _cpu.Add(Time.unscaledDeltaTime * 1000f);
            FrameTimingManager.CaptureFrameTimings();
            if (FrameTimingManager.GetLatestTimings(1, _ft) > 0 && _ft[0].gpuFrameTime > 0) _gpu.Add((float)_ft[0].gpuFrameTime);
            // one screenshot per case, 6.6 s in (0.6 s into an explosion); that frame is left out of the stats
            if (screenshots && !_shot && _clock > 6.6f)
            {
                _shot = true;
                ScreenCapture.CaptureScreenshot(Path.Combine(Application.dataPath, "..", $"explosion_perf_{n}.png"));
                _cpu.RemoveAt(_cpu.Count - 1);
            }
            if (_clock > caseSeconds) Next();
        }

        static string Stats(List<float> v)
        {
            if (v.Count == 0) return "null";
            var s = new List<float>(v); s.Sort();
            float sum = 0f; foreach (var x in s) sum += x;
            float avg = sum / s.Count;
            return string.Format(System.Globalization.CultureInfo.InvariantCulture,
                "{{\"frames\":{0},\"avg_ms\":{1:0.00},\"p95_ms\":{2:0.00},\"p99_ms\":{3:0.00},\"max_ms\":{4:0.00},\"avg_fps\":{5:0.0}}}",
                s.Count, avg, s[(int)(s.Count * 0.95f)], s[(int)(s.Count * 0.99f)], s[s.Count - 1], 1000f / avg);
        }

        void Next()
        {
            if (_case >= 0)
            {
                if (_case > 0) _json.Append(',');
                _json.Append("{\"concurrent\":").Append(concurrent[_case]).Append(",\"resolution\":\"")
                     .Append(Screen.width).Append('x').Append(Screen.height).Append("\",\"frame\":").Append(Stats(_cpu))
                     .Append(",\"gpu\":").Append(Stats(_gpu)).Append('}');
            }
            _case++;
            _clock = 0f; _spawnClock = 999f; _shot = false;
            _cpu.Clear(); _gpu.Clear();
            if (_case >= concurrent.Length)
            {
                _json.Append("]}");
                File.WriteAllText(Path.Combine(Application.dataPath, "..", "explosion_perf.json"), _json.ToString());
                Application.Quit();
            }
        }
    }
}
