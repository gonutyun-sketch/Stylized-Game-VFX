using UnityEngine;
using System.Collections.Generic;
using System;

namespace Dotmoss
{
    // A local unit is the radius of the shield. Front is local -Z.
    [DisallowMultipleComponent]
    public sealed class DimensionalShield : MonoBehaviour
    {
        public enum Detail { Low, Medium, Film }
        public Detail quality = Detail.Medium;
        [Min(.05f)] public float radius = 1;
        [ColorUsage(false,true)] public Color blue = new Color(.024f,.266f,1.22f);
        [ColorUsage(false,true)] public Color violet = new Color(.42f,.039f,1.1f);
        [Range(0,2)] public float refraction = 1;
        [Range(0,3)] public float glow = 1;
        [Range(0,2)] public float particleDensity = 1;
        public bool formOnStart = true;
        public Material surface, fragments, ornaments, streaks;
        public Texture2D noise;
        [NonSerialized] public float phase, assembly = 1;
        [NonSerialized] public bool timelineMode;
        public const int Capacity=12;
        public struct Contact
        {
            public Vector2 point;
            public float power, frame;
            public int seed;
            public Contact(Vector2 p, float strength, float start, int index)
            {
                point=Vector2.ClampMagnitude(p,.94f);
                power=Mathf.Clamp(strength,.05f,1.5f);
                frame=start; seed=index;
            }
        }
        readonly List<Contact> contacts=new List<Contact>();
        readonly Vector4[] buffer=new Vector4[Capacity];
        readonly List<GameObject> pieces=new List<GameObject>();
        readonly List<Mesh> meshes=new List<Mesh>();
        MaterialPropertyBlock block;
        Transform root;
        internal Embers sparks;
        Detail built;
        float goal=1;
        int serial;
        [NonSerialized] public bool diagnosticMesh;
        public int ActiveContacts=>contacts.Count;
        public float TimeFrames=>phase*60;
        public static Vector3 Point(Vector2 p)=>new Vector3(p.x,p.y,-.33f*(1-p.sqrMagnitude));
        public Vector3 WorldPoint(Vector2 p)=>transform.TransformPoint(Point(p)*radius);
        void OnEnable()
        {
            if(!Application.isPlaying)return;
            assembly=formOnStart ? 0 : 1;
            goal=1;
            Build();
        }
        public void Show()=>goal=1;
        public void Hide()=>goal=0;
        public void Strike(Vector3 worldPosition,float power=1)
        {
            Vector3 p=transform.InverseTransformPoint(worldPosition)/Mathf.Max(radius,.05f);
            StrikeLocal(new Vector2(p.x,p.y),power);
        }
        public void StrikeLocal(Vector2 normalizedPoint,float power=1)
        {
            if(contacts.Count==Capacity)contacts.RemoveAt(0);
            contacts.Add(new Contact(normalizedPoint,power,TimeFrames,++serial));
        }
        void Update()
        {
            if(timelineMode)return;
            phase+=Time.deltaTime;
            assembly=Mathf.MoveTowards(assembly,goal,Time.deltaTime*2.15f);
            contacts.RemoveAll(c=>TimeFrames-c.frame>=58);
            Apply(contacts,null);
        }
        public void Apply(List<Contact> live,List<Volley.Bolt> incoming)
        {
            if(root==null || quality!=built)Build();
            root.localScale=Vector3.one*Mathf.Max(.05f,radius);
            root.gameObject.SetActive(assembly>0);
            float now=TimeFrames;
            int count=Math.Min(Capacity,live.Count);
            for(int k=0;k<count;k++)
            {
                Contact h=live[live.Count-count+k];
                buffer[k]=new Vector4(h.point.x,h.point.y,Mathf.Max(0,now-h.frame),h.power);
            }
            block.SetFloat("_TimeDS",phase);
            block.SetFloat("_Fold",assembly);
            block.SetFloat("_Power",glow);
            block.SetFloat("_Bend",refraction);
            block.SetVector("_Cold",blue);
            block.SetVector("_Iris",violet);
            block.SetInt("_Count",count);
            block.SetFloat("_Detail",(int)quality);
            block.SetVectorArray("_Hits",buffer);
            if(noise)block.SetTexture("_Grain",noise);
            foreach(GameObject item in pieces)item.GetComponent<MeshRenderer>().SetPropertyBlock(block);
            sparks.Draw(live,incoming,now,particleDensity*(quality==Detail.Low?.32f:quality==Detail.Medium?.62f:1f),assembly);
        }
        void Clear()
        {
            if(root) {root.gameObject.SetActive(false);Dispose(root.gameObject);}
            foreach(Mesh mesh in meshes)Dispose(mesh);
            meshes.Clear();pieces.Clear();
        }
        static void Dispose(UnityEngine.Object obj)
        {
            if(Application.isPlaying)Destroy(obj);else DestroyImmediate(obj);
        }
        void OnDestroy()=>Clear();
        public void Build()
        {
            Clear(); built=quality;
            block=new MaterialPropertyBlock();
            root=new GameObject("Folds").transform;
            root.SetParent(transform,false);
            Add("A + D   Refractive well", Lattice.Skin((int)quality),surface);
            Add("B   Split vanes",Lattice.Vanes((int)quality),fragments);
            Add("C   Meridian cage",Lattice.Crown(),ornaments);
            sparks=new Embers();
            Add("Impact wakes",sparks.mesh,streaks);
        }
        static void AddBarycentricCoordinates(Mesh mesh)
        {
            var ids=mesh.triangles;
            var positions=mesh.vertices;
            var uv=new List<Vector4>();var pivot=new List<Vector4>();
            mesh.GetUVs(0,uv);mesh.GetUVs(1,pivot);
            var output=new Vector3[ids.Length];
            var coords=new Vector4[ids.Length];
            var centers=new Vector4[ids.Length];
            var barycentric=new Vector3[ids.Length];
            for(int i=0;i<ids.Length;i++){
                int src=ids[i];
                output[i]=positions[src];
                coords[i]=uv[src];centers[i]=pivot[src];
                barycentric[i]=i%3==0?Vector3.right:i%3==1?Vector3.up:Vector3.forward;
                ids[i]=i;
            }
            var bounds=mesh.bounds;
            mesh.Clear();
            mesh.vertices=output;mesh.SetUVs(0,coords);mesh.SetUVs(1,centers);mesh.SetUVs(2,barycentric);
            mesh.triangles=ids;mesh.bounds=bounds;
        }
        void Add(string title,Mesh mesh,Material mat)
        {
            if(diagnosticMesh && (sparks==null || mesh!=sparks.mesh)) AddBarycentricCoordinates(mesh);
            var go=new GameObject(title);
            go.layer=gameObject.layer;
            go.transform.SetParent(root,false);
            go.AddComponent<MeshFilter>().sharedMesh=mesh;
            var r=go.AddComponent<MeshRenderer>();
            r.sharedMaterial=mat;
            r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows=false;
            meshes.Add(mesh); pieces.Add(go);
        }
    }
}
