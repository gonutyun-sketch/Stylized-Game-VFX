// SPDX-License-Identifier: LicenseRef-Celestial-Judgment-Asset-1.0 (see LICENSE.md)
using System;
using UnityEngine;
namespace CelestialJudgment
{
    /// <summary>60 Hz tracks of the effect. One shared, read-only asset for every instance.</summary>
    public sealed class CelestialJudgmentData : ScriptableObject
    {
        [Serializable] public struct Channel { public string name; public int offset, count; }
        [Serializable] public struct Track { public string name; public Channel[] channels; }
        public int frames, rate, hit, fall;
        public string[] layers;
        public Track[] tracks;
        public Channel[] floor, camera;
        [HideInInspector] public float[] values;
        public float Length => frames / (float)rate;

        /// <summary>Linear read between two stored frames. Constant channels store one value.</summary>
        public float Read(in Channel c, float frame)
        {
            if (c.count < 2) return c.count == 0 ? 0f : values[c.offset];
            int a = Mathf.Clamp((int)frame, 0, c.count - 1), b = Mathf.Min(a + 1, c.count - 1);
            float x = values[c.offset + a];
            return x + (values[c.offset + b] - x) * Mathf.Clamp01(frame - a);
        }
        /// <summary>Read without interpolation, for on/off channels.</summary>
        public float Step(in Channel c, float frame) => c.count == 0 ? 0f : values[c.offset + Mathf.Clamp((int)frame, 0, c.count - 1)];
    }
}
