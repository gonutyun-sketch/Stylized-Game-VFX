using System;
using System.IO;

namespace Dotmoss.HealingVFX
{
    // Little-endian quantized XYZ plus a material index and an opacity byte.
    internal sealed class ClipData
    {
        private readonly byte[] data;
        private readonly int offset;
        internal readonly int Count, Frames;
        internal readonly int[] Indices;
        internal ClipData(byte[] bytes)
        {
            data = bytes;
            if (bytes == null || bytes.Length < 16 || BitConverter.ToUInt32(bytes, 0) != 0x31564d44)
                throw new InvalidDataException("Expected a DMV1 clip.");
            Count = BitConverter.ToInt32(bytes, 4);
            int length = BitConverter.ToInt32(bytes, 8);
            Frames = BitConverter.ToInt32(bytes, 12);
            if (Count < 3 || Count > 65535 || Frames < 2 || Frames > 2000 || length < 3 ||
                length % 3 != 0 || bytes.LongLength != 16L + 2L * length + 8L * Frames * Count)
                throw new InvalidDataException("Unexpected clip dimensions.");
            offset = 16 + 2 * length;
            Indices = new int[length];
            for (int i = 0; i < length; ++i)
            {
                int index = BitConverter.ToUInt16(data, 16 + i * 2);
                if (index >= Count) throw new InvalidDataException("Invalid triangle.");
                Indices[i] = index;
            }
        }

        private int Short(int p) { return (short)(data[p] | (data[p + 1] << 8)); }
        private float Lerp(int p, int q, float w)
        {
            int a = Short(p);
            return (a + (Short(q) - a) * w) / 8192f;
        }
        internal void Sample(float position, Action<int,float,float,float,int,float> write)
        {
            float frame = Math.Max(0f, Math.Min(1f, position)) * (Frames - 1);
            int n = Math.Min((int)frame, Frames - 2);
            float u = frame - n;
            int p = offset + n * Count * 8;
            for (int i = 0; i < Count; i++, p += 8)
            {
                int q = p + Count * 8;
                float alpha = (data[p+7] + (data[q+7]-data[p+7])*u) / 127f;
                write(i, Lerp(p,q,u), Lerp(p+2,q+2,u), Lerp(p+4,q+4,u), data[p+6], alpha);
            }
        }
    }
}
