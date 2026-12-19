// Explosion - minimal object pool showing the intended pooled use of ExplosionVFX.
// Copyright (C) 2026 Dotmoss. Explosion Asset License v1.0.
using System.Collections.Generic;
using UnityEngine;

namespace Dotmoss.VFX
{
    public class ExplosionPool : MonoBehaviour
    {
        public ExplosionVFX prefab;
        [Min(1)] public int prewarm = 4;
        readonly Stack<ExplosionVFX> _free = new Stack<ExplosionVFX>();

        void Awake()
        {
            for (int i = 0; i < prewarm; i++) _free.Push(Create());
        }

        ExplosionVFX Create()
        {
            var fx = Instantiate(prefab, transform);
            fx.playOnEnable = false;
            fx.finishAction = ExplosionVFX.FinishAction.Callback;
            fx.Finished += Release;
            fx.gameObject.SetActive(false);
            return fx;
        }

        /// <summary>Spawn an explosion at a position. Returns the instance (it comes back to the pool by itself).</summary>
        public ExplosionVFX Spawn(Vector3 position, float scale = 1f, int seed = 0)
        {
            var fx = _free.Count > 0 ? _free.Pop() : Create();
            fx.transform.SetPositionAndRotation(position, Quaternion.identity);
            fx.scale = scale;
            fx.seed = seed;
            fx.gameObject.SetActive(true);
            fx.Play();
            return fx;
        }

        void Release(ExplosionVFX fx)
        {
            fx.gameObject.SetActive(false);
            _free.Push(fx);
        }
    }
}
