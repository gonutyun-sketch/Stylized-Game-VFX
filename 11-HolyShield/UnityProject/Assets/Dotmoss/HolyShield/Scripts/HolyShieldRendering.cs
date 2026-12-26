// HOLY SHIELD - Dotmoss
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace Dotmoss.HolyShield
{
    /// <summary>Shader property ids, and the one thing the effect needs from URP: the depth of the scene. It is requested per camera and only while a shield is on screen, so no project setting has to be changed.</summary>
    static class HolyShieldRendering
    {
        public static readonly int Shape = Shader.PropertyToID("_HSShape"), Center = Shader.PropertyToID("_HSCenter"), Clock = Shader.PropertyToID("_HSTime"), Level = Shader.PropertyToID("_HSLevel"),
            Surface = Shader.PropertyToID("_HSSurface"), Corona = Shader.PropertyToID("_HSCorona"), Rings = Shader.PropertyToID("_HSRings"), Base = Shader.PropertyToID("_HSBase"), Secondary = Shader.PropertyToID("_HSSecondary"),
            Pure = Shader.PropertyToID("_HSPure"), Map0 = Shader.PropertyToID("_HSMap0"), Map1 = Shader.PropertyToID("_HSMap1"), Map2 = Shader.PropertyToID("_HSMap2"),
            HitA = Shader.PropertyToID("_HSHitA"), HitB = Shader.PropertyToID("_HSHitB"), HitC = Shader.PropertyToID("_HSHitC"), HitD = Shader.PropertyToID("_HSHitD"), HitInfo = Shader.PropertyToID("_HSHitInfo"), HitInfo2 = Shader.PropertyToID("_HSHitInfo2");
        static readonly int CameraId = Shader.PropertyToID("_HSCamera"), CullId = Shader.PropertyToID("_HSCull"), ZTestId = Shader.PropertyToID("_HSZTest");

        static readonly List<HolyShieldController> shields = new List<HolyShieldController>();
        static DepthRequest request;

        sealed class DepthRequest : ScriptableRenderPass
        {
            public DepthRequest() { renderPassEvent = RenderPassEvent.BeforeRenderingTransparents; ConfigureInput(ScriptableRenderPassInput.Depth); }
            public override void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData) { }
        }

        public static void Register(HolyShieldController shield)
        {
            if (shields.Contains(shield)) return;
            if (shields.Count == 0) RenderPipelineManager.beginCameraRendering += OnCamera;
            shields.Add(shield);
        }

        public static void Unregister(HolyShieldController shield)
        {
            if (shields.Remove(shield) && shields.Count == 0) RenderPipelineManager.beginCameraRendering -= OnCamera;
        }

        static void OnCamera(ScriptableRenderContext context, Camera camera)
        {
            bool needed = false;
            for (int i = 0; i < shields.Count; i++) needed |= shields[i].SeenBy(camera);
            bool depth = false;
            if (needed && GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset pipeline)
            {
                var renderer = camera.cameraType != CameraType.SceneView && camera.TryGetComponent(out UniversalAdditionalCameraData data) ? data.scriptableRenderer : pipeline.scriptableRenderer;
                if (renderer is UniversalRenderer) { depth = true; renderer.EnqueuePass(request ??= new DepthRequest()); }
            }
            // With depth the hull is drawn from its back side, so the camera may stand inside of the shield.
            Shader.SetGlobalVector(CameraId, new Vector4(depth ? 1f : 0f, 0f, 0f, 0f));
            Shader.SetGlobalFloat(CullId, (float)(depth ? CullMode.Front : CullMode.Back));
            Shader.SetGlobalFloat(ZTestId, (float)(depth ? CompareFunction.Always : CompareFunction.LessEqual));
        }
    }
}
