using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;
namespace Dotmoss
{
    internal sealed class Lattice
    {
        readonly List<Vector3> vertices=new List<Vector3>();
        readonly List<Vector4> uvs=new List<Vector4>(),centers=new List<Vector4>();
        readonly List<int> indices=new List<int>();
        const float Tau=PI*2;
        static Vector2 Polar(float a,float r)=>r*new Vector2(Cos(a),Sin(a));
        void Vertex(Vector3 p,Vector4 uv,Vector4 center)
        {vertices.Add(p);uvs.Add(uv);centers.Add(center);}
        void Cell(int i,int step)
        {indices.Add(i);indices.Add(i+step);indices.Add(i+1);indices.Add(i+step);indices.Add(i+step+1);indices.Add(i+1);}
        Mesh Finish()
        {
            var m=new Mesh{name="Folded aperture",indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};
            m.SetVertices(vertices);m.SetUVs(0,uvs);m.SetUVs(1,centers);m.SetTriangles(indices,0);
            m.bounds=new Bounds(Vector3.zero,Vector3.one*5);
            return m;
        }
        public static Mesh Skin(int quality)
        {
            var m=new Lattice();
            int n=quality==2?196:quality==1?112:72, rings=n/3;
            for(int j=0;j<=rings;j++)
            for(int k=0;k<=n;k++)
            {
                Vector2 p=Polar(Tau*k/n,(float)j/rings);
                m.Vertex(DimensionalShield.Point(p)+Vector3.forward*.035f,Vector4.zero,Vector4.zero);
                if(k<n&&j<rings)m.Cell(j*(n+1)+k,n+1);
            }
            return m.Finish();
        }
        // Each band has its own shear. Opposing cuts interlock along the same curved seam.
        static float Boundary(int ring,float a)
        {
            if(ring==0)return .025f;
            if(ring==4)return 1;
            return (ring==1?.306f:ring==2?.597f:.821f)+.044f*Sin(4*a+.6f*ring)+.026f*Sin(7*a+ring);
        }
        static float Cut(int i,int n,int b,float v)
        {
            float a=Tau*i/n;
            return a+.31f*b+.49f/n*Sin(5*a+1.7f*b)+v*(b%2==0?1:-1)*(.255f+.087f*Cos(3*a));
        }
        static Vector2 At(int i,int n,int b,float u,float v)
        {
            float a=Lerp(Cut(i,n,b,v),Cut(i+1,n,b,v),u);
            return Polar(a,Lerp(Boundary(b,a),Boundary(b+1,a),v));
        }
        public static Mesh Vanes(int quality)
        {
            var m=new Lattice();
            int steps=quality==2?18:quality==1?10:5;
            var rng=new System.Random(8104);
            for(int b=0;b<4;b++)
            {
                int n=new[]{7,11,17,23}[b];
                for(int i=0;i<n;i++)
                {
                    float id=(float)rng.NextDouble();
                    Vector2 c=At(i,n,b,.5f,.5f);
                    var pivot=new Vector4(c.x,c.y,id,1);
                    int start=m.vertices.Count;
                    for(int j=0;j<=steps;j++)
                    for(int k=0;k<=steps;k++)
                    {
                        float u=(float)k/steps,v=(float)j/steps;
                        Vector2 p=At(i,n,b,Lerp(.004f,.996f,u),Lerp(.005f,.995f,v));
                        var pos=DimensionalShield.Point(p);
                        pos.z-=.01f+id*.022f;
                        m.Vertex(pos,new Vector4(u,v,b,0),pivot);
                        if(k<steps&&j<steps)m.Cell(start+j*(steps+1)+k,steps+1);
                    }
                    for(int side=0;side<4;side++)
                    for(int k=0;k<=steps;k++)
                    {
                        int x=side<2?k:side==2?0:steps;
                        int y=side<2?side*steps:k;
                        Vector3 p=m.vertices[start+y*(steps+1)+x];
                        if(k<steps)m.Cell(m.vertices.Count,2);
                        m.Vertex(p,new Vector4((float)k/steps,0,b,1),pivot);
                        m.Vertex(p+Vector3.forward*.041f,new Vector4((float)k/steps,1,b,1),pivot);
                    }
                }
            }
            return m.Finish();
        }
        // Cut floating lozenges with a raised ridge, in a broken orbit around the rim.
        void Fin(float angle,float rad,float length,float width,float tilt,float z,float id)
        {
            Vector2 center=Polar(angle,rad),a=Polar(angle+tilt,length),b=Polar(angle+tilt+PI/2,width);
            Vector2[] outline={center+a,center+b-.33f*a,center-a,center-b-.33f*a};
            var data=new Vector4(center.x,center.y,id,2);
            for(int k=0;k<4;k++)
            {
                int t=vertices.Count;
                Vertex((Vector3)outline[k]+Vector3.forward*z,new Vector4(0,0,k,0),data);
                Vertex((Vector3)outline[(k+1)%4]+Vector3.forward*z,new Vector4(1,0,k,0),data);
                Vertex((Vector3)(center-.18f*a)+Vector3.forward*(z-width*.82f),new Vector4(0,1,k,0),data);
                indices.Add(t);indices.Add(t+1);indices.Add(t+2);
            }
        }
        public static Mesh Crown()
        {
            var m=new Lattice();
            for(int k=0;k<8;k++)
            {
                float a=k*PI/4;
                bool vertical=k%4==2;
                m.Fin(a,1.013f,vertical?.295f:k%2==0?.149f:.187f,vertical?.052f:.033f,0,-.105f,k/8f);
                foreach(int sign in new[]{-1,1})
                {
                    m.Fin(a+sign*.069f,1.026f,vertical?.158f:.085f,.017f,-sign*.34f,-.081f,.71f);
                    m.Fin(a+sign*.21f,1.038f,.104f,.014f,sign*1.18f,-.028f,.35f);
                }
            }
            for(int k=0;k<48;k++)m.Fin(k*Tau/48+.033f,1.087f+.042f*Sin(k*11),.014f+.017f*Abs(Sin(k*7)),.007f,k*.18f,.04f*Cos(k),k/48f);
            return m.Finish();
        }
    }
}
