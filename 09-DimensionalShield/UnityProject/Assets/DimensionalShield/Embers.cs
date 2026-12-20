using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Dotmoss
{
    // Each strip carries cross-section, heat, hue and the billboarding mode.
    internal sealed class Embers
    {
        public readonly Mesh mesh=new Mesh{name="Flight and afterimage",indexFormat=UnityEngine.Rendering.IndexFormat.UInt32};
        readonly List<Vector3> points=new List<Vector3>();
        readonly List<Vector4> data=new List<Vector4>();
        readonly List<int> triangles=new List<int>();
        static float R(int i)=>Repeat(Sin(i*7.3412f)*8313.845f,1);
        static Vector3 Side(Vector3 a)=>new Vector3(-a.y,a.x,0).normalized;
        static Vector3 D(float a)=>new Vector3(Cos(a),Sin(a),0);
        void Pair(Vector3 p,Vector3 n,float power,float hue,bool connect,float x=0)
        {
            int a=points.Count;
            points.Add(p-n);points.Add(p+n);
            data.Add(new Vector4(x,-1,power,hue));data.Add(new Vector4(x,1,power,hue));
            if(!connect)return;
            triangles.Add(a-2);triangles.Add(a-1);triangles.Add(a);
            triangles.Add(a-1);triangles.Add(a+1);triangles.Add(a);
        }
        void Star(Vector3 p,Vector3 d,float w,float h,float power,float hue)
        {
            var n=Side(d)*h;
            Pair(p-d*w,n,power,hue,false,-1);
            Pair(p+d*w,n,power,hue,true,1);
        }
        void Flight(Volley.Bolt b,float f)
        {
            float age=f-b.hit.frame;
            if(Mathf.Abs(age)<.0001f)age=0;
            float weight=b.hit.power,fade=1-Clamp01(age/3);
            float hue=b.hit.seed%3==0?.95f:b.hit.seed%3==1?.53f:.12f;
            Vector3 face=-b.velocity.normalized;
            Vector3 side=Side(face);
            Vector3 head=b.At(Min(age,0))+Vector3.back*.038f;
            bool mass=weight>=1.07f;
            float size=(.045f+weight*weight*.098f);
            if(mass && age<1){
                // A rotating, compressed core enclosed by slanted, eye-shaped orbits.
                float rad=size*.89f;
                for(int belt=0;belt<4;belt++){
                    Vector3 ax=Vector3.Lerp(side,face,.07f+belt*.21f).normalized;
                    Vector3 by=Side(ax);
                    float spin=age*.32f+belt*.89f;
                    for(int k=0;k<=48;k++){
                        float a=spin+k*2*PI/48;
                        float u=Sin(a),v=Cos(a);
                        Vector3 arm=ax*u+(by*.48f+Vector3.forward*.87f)*v;
                        Vector3 pt=head+arm*rad*(1+belt*.14f);
                        Pair(pt,arm*(.005f+.007f*Abs(u)),(.86f+.87f*Sin(2*a+spin))*fade,hue,k>0);
                    }
                }
                Star(head,side,rad*1.21f,rad,2.4f*fade,hue);
                for(int k=0;k<12;k++){
                    float a=k*.524f+.14f*age;
                    Vector3 r=D(a);
                    Pair(head+r*rad*.67f,Side(r)*.014f,1.75f*fade,hue,false);
                    Pair(head+r*rad*1.53f,Side(r)*.001f,0,hue,true);
                }
            }
            for(int strand=0;strand<8;strand++)
            for(int j=0;j<=28;j++)
            {
                float u=j/28f;
                float ripple=Sin((mass?11:17)*u+strand*4+age*.56f)*((mass?.066f:.024f)+.11f*u)*weight;
                Vector3 q=b.At(Min(0,age)-u*b.lead*.92f)+Vector3.back*.038f;
                if(strand>1)q+=side*ripple+Vector3.forward*.09f*Cos(u*15+strand*6)*u;
                float width=strand==0?(mass?.67f:.95f):strand==1?(mass?.083f:.19f):.054f+strand*.006f;
                Pair(q,side*width*size*(1-.86f*u),fade*weight*(strand==0?1.75f:strand==1?6:2)*(mass?.58f:1)*Pow(1-u,1.6f),hue,j!=0);
            }
            Star(head,face,size*1.65f,size,5*fade,hue);
            Star(head,side,size*1.24f,size*.13f,4*fade,.15f);
            if(weight>1 && !mass)
            for(int k=0;k<3;k++)
            for(int j=0;j<=40;j++){
                float a=j*PI/20;float s=size*(.58f+k*.24f);
                Vector3 q=head-face*k*.084f+(side*Sin(a)+Vector3.forward*Cos(a))*s;
                Pair(q,D(a)*.009f,fade*1.7f,hue,j>0);
            }
        }
        void Spray(DimensionalShield.Contact h,float age,float density)
        {
            Vector3 p=DimensionalShield.Point(h.point)+Vector3.back*.103f;
            float pow=h.power;
            float hue=h.seed%3==0?.88f:h.seed%3==1?.64f:.18f;
            float pulse=Exp(-.205f*age)*pow;
            Vector3 axis=D(.15f+Sin(h.seed)*.35f);
            if(age<27){
                float s=(.16f+pow*.19f)*(.72f+.48f*Exp(-.3f*age));
                Star(p,axis,s,s*.76f,pulse*3.9f,hue);
                Star(p,axis,s*1.51f,s*.039f,pulse*7,.18f);
                Star(p,Side(axis),s*.72f,s*.022f,pulse*4,.22f);
                for(int k=0;k<10;k++)
                {
                    Vector3 d=D(k*2.4f+h.seed);
                    float reach=(.1f+.43f*R(k+h.seed))*pow*(.36f+.76f*Clamp01(age*.25f));
                    Pair(p,Side(d)*.026f,pulse*3,hue,false);
                    Pair(p+d*reach,Side(d)*.001f,0,hue,true);
                }
            }
            int count=RoundToInt(density*(28+47*pow));
            for(int k=0;k<count;k++)
            {
                int id=h.seed*851+k*27;
                float life=11+R(id)*32, u=age/life;
                if(u>=1)continue;
                float a=R(id+1)*PI*2;
                Vector3 dir=D(a)+Vector3.back*(.17f+R(id+2)*1.16f);
                float speed=(.21f+R(id+3)*1.2f)*pow;
                float len=speed*(1-Pow(1-u,3));
                Vector3 q=p+dir*len+Vector3.down*(u*u*.52f);
                float s=(.002f+.011f*Pow(R(id+5),4))*pow;
                float bright=(1-u)*(1-u)*(.7f+R(id+6)*4);
                if(k%5==0){
                    Vector3 longAxis=D(a+age*.17f);
                    var transverse=Side(longAxis)*s*1.48f;
                    Pair(q-longAxis*(s*5),transverse*.03f,bright,hue,false);
                    Pair(q,transverse,bright*2,hue,true);
                    Pair(q+longAxis*(s*3),transverse*.02f,bright*.25f,hue,true);
                }
                else {
                    Pair(q-dir*(.21f*speed*sq(1-u)),Side(dir)*s*.03f,0,hue,false);
                    Pair(q,Side(dir)*s,bright*2.1f,hue,true);
                }
                if(k%9==0)Star(q,Vector3.right,.039f,.039f,bright,hue);
            }
            // Surface arcs race outward, curl along a meridian, then return to the wound.
            for(int j=0;j<6;j++)
            {
                float t=Clamp01((age-j*.73f)/45);
                float val=Sin(t*PI);
                if(val<=0)continue;
                for(int k=0;k<=21;k++)
                {
                    float u=k/21f, a=j*PI/3+.36f*Sin(j+h.seed)+t*2.68f-u*.98f;
                    Vector2 x=h.point+(Vector2)D(a)*(.69f-.23f*u)*pow*val;
                    Vector3 q=DimensionalShield.Point(x)+Vector3.back*(.084f+.053f*val);
                    float intensity=SmoothStep(1,0,Clamp01((x.magnitude-.9f)*10));
                    Pair(q,D(a)*(.003f+.008f*u),val*intensity*pow*(1-u)*2.9f,hue,k>0);
                }
            }
        }
        float sq(float f)=>f*f;
        public void Draw(List<DimensionalShield.Contact> hits,List<Volley.Bolt> arriving,float frame,float density,float assembly)
        {
            points.Clear();data.Clear();triangles.Clear();
            if(arriving!=null)foreach(var bolt in arriving)Flight(bolt,frame);
            foreach(var h in hits)Spray(h,Max(0,frame-h.frame),density);
            float t=frame*PI/240;
            // An interrupted arming wave threads the outside of the shell.
            float gather=Sin(Clamp01((assembly-.44f)/.56f)*PI);
            for(int a=0;a<8;a++)
            for(int k=0;k<=36;k++){
                float u=k/36f;
                float angle=(a+u*.747f)*PI*.25f+.04f*Sin(2*t)+gather*.54f;
                float rr=1.038f+.057f*Sin(u*PI)+.093f*gather;
                float z=-.057f+.092f*Sin(4*angle+2*t);
                Vector3 center=D(angle)*rr+Vector3.forward*z;
                Pair(center,D(angle)*(.0036f+.005f*gather),(.75f+1.48f*gather)*assembly*Sin(u*PI),a%2==0?.12f:.62f,k>0);
            }
            for(int i=0;i<density*162;i++)
            {
                float a=R(37*i)*2*PI+t*(i%2==0?1:-1);
                float r=.78f+.51f*R(21*i+9)+.085f*Sin(t*2+i);
                Vector3 p=D(a)*r+Vector3.forward*(.34f*Sin(i+t*2)-.12f);
                float heat=.72f+.68f*Sin(i*77+t*4);
                float w=.008f+.012f*R(11*i+5);
                Star(p,Vector3.right,w,w,heat*assembly,R(i+342));
                if(i%4==0){
                    Pair(p, D(a)*.0023f,heat*.84f,.43f,false);
                    Pair(D(a-.057f)*r+Vector3.forward*p.z,D(a)*.0003f,0,.43f,true);
                }
            }
            mesh.Clear();
            mesh.SetVertices(points);mesh.SetUVs(0,data);mesh.SetTriangles(triangles,0);
            mesh.bounds=new Bounds(Vector3.zero,Vector3.one*16);
        }
    }
}
