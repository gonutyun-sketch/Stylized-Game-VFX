using UnityEngine;
namespace Dotmoss.HealingVFX
{
    // Put the gallery prefab in an empty 3D scene with a camera.
    public sealed class HealingVFXGallery : MonoBehaviour
    {
        public HealingVFXPlayer[] effects;
        public Material surface;
        void Start()
        {
            Camera cam = Camera.main;
            if (!cam)
            {
                var go = new GameObject("Gallery Camera");
                go.transform.SetParent(transform,false);
                cam = go.AddComponent<Camera>();
            }
            cam.transform.position = transform.TransformPoint(0,3.3f,-7f);
            cam.transform.LookAt(transform.TransformPoint(0,1,0));
            cam.orthographic = true;
            cam.orthographicSize = Mathf.Max(1.8f,4.65f/Mathf.Max(.1f,cam.aspect));
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(.075f,.085f,.105f);
            for (int i=0; i<effects.Length; i++)
            {
                var anchor = new GameObject(effects[i].name);
                anchor.transform.SetParent(transform,false);
                anchor.transform.localPosition = new Vector3((i-1.5f)*2.24f,0,0);
                var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                body.transform.SetParent(anchor.transform,false);
                body.transform.localPosition = Vector3.up*.919f;
                body.transform.localScale = new Vector3(.838f,.919f,.838f);
                Destroy(body.GetComponent<Collider>());
                var renderer = body.GetComponent<MeshRenderer>();
                renderer.sharedMaterial = surface;
                var fx = Instantiate(effects[i],anchor.transform,false);
                fx.loop = true;
            }
        }
    }
}
