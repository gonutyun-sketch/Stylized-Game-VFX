using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

namespace DOTMOSS.VoidCannon
{
    public enum VoidQuality { Low, Medium, High }

    /// <summary>Shared by cannon and shield: curves, shader property ids and the values that depend on the camera.</summary>
    static class VoidFx
    {
        public const int Hits = 4;
        public const float Watt = 0.0253f;      // turns the lamp powers of the original scene into URP intensities

        public static readonly int State0 = Shader.PropertyToID("_VCState0"), State1 = Shader.PropertyToID("_VCState1"),
            State2 = Shader.PropertyToID("_VCState2"), State3 = Shader.PropertyToID("_VCState3"), Hit = Shader.PropertyToID("_VCHit"),
            Shield = Shader.PropertyToID("_VCShield"), BeamToShield = Shader.PropertyToID("_VCBeamToShield"),
            StreamHit = Shader.PropertyToID("_VCStreamHit"), StreamN = Shader.PropertyToID("_VCStreamN"), StreamE = Shader.PropertyToID("_VCStreamE"),
            StreamHalf = Shader.PropertyToID("_VCStreamHalf"), StreamHull = Shader.PropertyToID("_VCStreamHull"),
            Times = Shader.PropertyToID("_VPTimes"), PulseHits = Shader.PropertyToID("_VPHits"), PulseUp = Shader.PropertyToID("_VPUp"),
            Distortion = Shader.PropertyToID("_VDState"),
            SHalf = Shader.PropertyToID("_VSHalf"), SState = Shader.PropertyToID("_VSState"), SState2 = Shader.PropertyToID("_VSState2"),
            SContact = Shader.PropertyToID("_VSContact"), SOrigin = Shader.PropertyToID("_VSOrigin"), SHits = Shader.PropertyToID("_VSHits"),
            SHitPower = Shader.PropertyToID("_VSHitPower"), SBeamPos = Shader.PropertyToID("_VSBeamPos"), SBeamDir = Shader.PropertyToID("_VSBeamDir"),
            SUp = Shader.PropertyToID("_VSUp");
        static readonly int CameraId = Shader.PropertyToID("_VCCamera"), ToneId = Shader.PropertyToID("_VCTone"), CullId = Shader.PropertyToID("_VCCull"), ZTestId = Shader.PropertyToID("_VCZTest"), BlendId = Shader.PropertyToID("_VCBlend");

        static int users, depthUsers, colorUsers;
        static Request request;
        public static bool KeepColors = true;

        public static void Register()
        {
            if (users++ > 0) return;
            RenderPipelineManager.beginCameraRendering -= OnCamera;
            RenderPipelineManager.beginCameraRendering += OnCamera;
        }

        public static void Unregister()
        {
            if (--users > 0) return;
            users = 0;
            RenderPipelineManager.beginCameraRendering -= OnCamera;
        }

        /// <summary>Asks URP for the depth and colour of the opaque scene, exactly while an effect is on screen. No project setting is needed.</summary>
        sealed class Request : ScriptableRenderPass
        {
            public Request() { renderPassEvent = RenderPassEvent.BeforeRenderingTransparents; }
            public void Ask(bool color) { ConfigureInput(color ? ScriptableRenderPassInput.Depth | ScriptableRenderPassInput.Color : ScriptableRenderPassInput.Depth); }
            public override void RecordRenderGraph(RenderGraph renderGraph, ContextContainer frameData) { }
        }

        /// <summary>Counts who needs the depth or colour of the scene right now; mine remembers the last answer of the caller.</summary>
        public static void NeedDepth(ref bool mine, bool now) { if (mine != now) { mine = now; depthUsers += now ? 1 : -1; } }
        public static void NeedColor(ref bool mine, bool now) { if (mine != now) { mine = now; colorUsers += now ? 1 : -1; } }

        static void OnCamera(ScriptableRenderContext context, Camera cam)
        {
            var pipeline = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
            bool hdr = pipeline && pipeline.supportsHDR && cam.allowHDR && (!cam.targetTexture || GraphicsFormatUtility.IsHDRFormat(cam.targetTexture.graphicsFormat)), depth = false, opaque = false, post;
            float scale = pipeline ? pipeline.renderScale : 1f;
            UniversalAdditionalCameraData data = null;
            if (cam.cameraType == CameraType.SceneView || !cam.TryGetComponent(out data)) post = CoreUtils.ArePostProcessesEnabled(cam) && cam.cameraType == CameraType.SceneView;
            else
            {
                post = data.renderPostProcessing;
                if (!post && data.renderType == CameraRenderType.Base && data.cameraStack != null)
                    for (int i = 0; i < data.cameraStack.Count; i++)
                        if (data.cameraStack[i] && data.cameraStack[i].TryGetComponent(out UniversalAdditionalCameraData top)) post |= top.renderPostProcessing;
            }
            var renderer = !pipeline ? null : data && cam.cameraType != CameraType.SceneView ? data.scriptableRenderer : pipeline.scriptableRenderer;
            if (depthUsers > 0 && renderer is UniversalRenderer)
            {
                depth = true;
                opaque = colorUsers > 0;
                if (request == null) request = new Request();
                request.Ask(opaque);
                renderer.EnqueuePass(request);
            }
            float h = Mathf.Max(cam.pixelHeight * scale, 1f);
            float pixel = cam.orthographic ? 2f * cam.orthographicSize / h * 1e-4f : 2f * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) / h;
            Shader.SetGlobalVector(CameraId, new Vector4(depth ? 1 : 0, 0, pixel, opaque ? 1 : 0));
            Shader.SetGlobalVector(ToneId, new Vector4(!KeepColors ? 0f : post ? 1f + ToneMapping(data) : 1f, hdr ? 1f : 0f, 0, 0));
            Shader.SetGlobalFloat(BlendId, (float)(hdr ? BlendMode.SrcAlpha : BlendMode.OneMinusSrcAlpha));
            // With a depth texture the volumes are drawn from their back side, so the camera may stand inside them.
            Shader.SetGlobalFloat(CullId, (float)(depth ? CullMode.Front : CullMode.Back));
            Shader.SetGlobalFloat(ZTestId, (float)(depth ? CompareFunction.Always : CompareFunction.LessEqual));
        }

        // 0 none, 1 Neutral, 2 ACES: what the volumes of the scene ask for
        static int ToneMapping(UniversalAdditionalCameraData data)
        {
            var stack = data && data.volumeStack != null ? data.volumeStack : VolumeManager.instance.isInitialized ? VolumeManager.instance.stack : null;
            var tone = stack?.GetComponent<Tonemapping>();
            return tone != null && tone.IsActive() ? (int)tone.mode.value : 0;
        }

        public static float SS(float a, float b, float x)
        {
            x = Mathf.Clamp01((x - a) / (b - a));
            return x * x * (3f - 2f * x);
        }

        /// <summary>Smooth interpolation through (time, value) points.</summary>
        public static float Key(float t, Vector2[] k)
        {
            if (t <= k[0].x) return k[0].y;
            for (int i = 1; i < k.Length; i++)
                if (t <= k[i].x) return Mathf.Lerp(k[i - 1].y, k[i].y, SS(k[i - 1].x, k[i].x, t));
            return k[k.Length - 1].y;
        }

        /// <summary>Smooth irregular signal in -1..1.</summary>
        public static float Wobble(float t, float f)
        {
            float a = t * f * 6.283f;
            return (Mathf.Sin(a + 1f) + Mathf.Sin(a * 1.618f + 4f) + Mathf.Sin(a * 2.414f + 3.1f)) / 3f;
        }

        public static Vector3 ToBeam(Vector3 v) => new Vector3(v.z, -v.x, v.y);

        // beam space (x along the beam) -> object space (z along the beam)
        public static readonly Matrix4x4 FromBeam = new Matrix4x4(new Vector4(0, 0, 1, 0), new Vector4(-1, 0, 0, 0), new Vector4(0, 1, 0, 0), new Vector4(0, 0, 0, 1));

        public static void Show(Renderer r, bool on) { if (r && r.enabled != on) r.enabled = on; }

        public static void Set(Light l, bool on, float intensity)
        {
            if (!l) return;
            on &= intensity > 0.01f;
            if (l.enabled != on) l.enabled = on;
            if (on) l.intensity = intensity;
        }
    }
}
