using UnityEditor;
using UnityEngine;
using System;
using System.IO;
using System.Collections.Generic;
namespace Dotmoss.Editor
{
    public static partial class Film
    {
        [Serializable]
        class Trace
        {
            public int frame,lead;
            public float power;
            public Vector2 site;
            public Vector2[] center, panel;
        }
        static Vector2 ProjectAt(Chamber c,Vector3 p,bool wide,int frame)
        {
            c.Aim(frame);
            c.eye.aspect=wide ? 9f/8 : 9f/16;
            c.eye.fieldOfView=wide?53:60;
            var v=c.eye.WorldToViewportPoint(c.shield.transform.TransformPoint(p));
            return new Vector2(v.x,1-v.y);
        }
        public static void Cues()
        {
            var c=Open(540);
            using(var file=new StreamWriter(Path.Combine(Folder,"trajectory.jsonl"))){
                foreach(var b in Volley.pattern){
                    var trace=new Trace{frame=b.hit.seed,lead=b.lead,power=b.hit.power,site=b.hit.point,
                     center=new Vector2[b.lead+1],panel=new Vector2[b.lead+1]};
                    for(int j=0;j<=b.lead;j++){
                        int f=b.hit.seed-b.lead+j;
                        Vector3 point=b.At(j-b.lead)+Vector3.back*(j==b.lead?.103f:.038f);
                        trace.center[j]=ProjectAt(c,point,false,f);
                        trace.panel[j]=ProjectAt(c,point,true,f);
                    }
                    file.WriteLine(JsonUtility.ToJson(trace));
                }
            }
            Debug.Log("PASS trajectory output");
        }
    }
}
