using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Dotmoss
{
    // The film clock is evaluated directly. All windows are in 60 Hz frames.
    public static class Volley
    {
        public struct Bolt
        {
            public DimensionalShield.Contact hit;
            public Vector3 velocity;
            public int lead;
            public Bolt(int frame,float x,float y,float power,float angle,int travel)
            {
                hit=new DimensionalShield.Contact(new Vector2(x,y),power,frame,frame);
                float a=angle*Deg2Rad;
                lead=travel;
                velocity=new Vector3(Cos(a),Sin(a),-.59f-.23f*Sin(frame*4))*2.34f/travel;
            }
            public Vector3 At(float age)
            {
                return DimensionalShield.Point(hit.point)+velocity*(-age)+
                    new Vector3(-velocity.y,velocity.x,0)*(.016f*age*age*Sin(hit.seed));
            }
        }
        public static readonly Bolt[] pattern={
            new Bolt(27,.26f,.32f,1.06f,58,13),
            new Bolt(45,-.48f,.18f,.53f,137,8),
            new Bolt(52,-.31f,-.27f,.68f,164,10),
            new Bolt(77,.52f,-.29f,.77f,17,11),
            new Bolt(83,.54f,.16f,.43f,40,7),
            new Bolt(121,-.18f,.42f,1.31f,113,19),
            new Bolt(135,.18f,-.5f,.6f,6,9),
            new Bolt(140,.38f,-.31f,.53f,14,8),
            new Bolt(146,.63f,-.14f,.74f,23,10),
            new Bolt(166,-.52f,-.13f,.81f,131,11),
            new Bolt(194,.06f,.08f,1.17f,76,16),
            new Bolt(197,-.67f,.29f,.67f,161,9),
            new Bolt(207,.62f,.36f,.63f,20,8),
            new Bolt(245,-.32f,-.3f,1.36f,125,17),
            new Bolt(268,.36f,.48f,.8f,44,11),
            new Bolt(276,-.45f,.44f,.57f,110,7),
            new Bolt(289,.52f,-.15f,.93f,27,12),
            new Bolt(292,-.45f,-.33f,.79f,158,10),
            new Bolt(321,-.53f,.13f,1.11f,139,16),
            new Bolt(332,-.2f,.55f,.58f,95,8),
            new Bolt(339,.15f,.28f,.69f,70,9),
            new Bolt(343,.4f,-.33f,.62f,22,8),
            new Bolt(360,.6f,.24f,.76f,46,10),
            new Bolt(392,.12f,-.11f,1.12f,118,16),
            new Bolt(398,-.58f,.21f,.62f,155,8),
            new Bolt(417,.27f,.54f,.76f,57,11),
            new Bolt(429,-.19f,-.43f,.63f,142,9)
        };
        public static float Assembly(float f)
        {
            float near=Min(f,480-f);
            return .444f+.556f*SmoothStep(0,1,Clamp01(near/22));
        }
        public static Vector3 Eye(float f)
        {
            float t=f*2*PI/480;
            Vector3 eye=new Vector3(.068f*Sin(t),1.958f+.023f*Cos(t),-3.75f);
            foreach(Bolt b in pattern)
            {
                float a=f-b.hit.frame;
                if(b.hit.power<1 || a<0||a>=14)continue;
                eye+=new Vector3(.017f*Sin(a*1.9f),.024f*Sin(a*1.52f+.2f),-.031f*Sin(a*.67f))*
                    ((b.hit.power-.8f)*Exp(-.24f*a)*(1-a/14));
            }
            return eye;
        }
        public static readonly Vector3 Center=new Vector3(0,1.37f,0);
        public static readonly Vector3 Look=new Vector3(0,1.32f,0);
        public static readonly Quaternion Facing=Quaternion.Euler(-6,-24,-6);
        public static void Sample(DimensionalShield shield,float frame,List<DimensionalShield.Contact> list,List<Bolt> bolts)
        {
            frame=Repeat(frame,480);
            list.Clear();bolts.Clear();
            foreach(Bolt bolt in pattern)
            {
                float age=frame-bolt.hit.frame;
                if(age>=0&&age<58)list.Add(bolt.hit);
                if(age>=-bolt.lead&&age<3)bolts.Add(bolt);
            }
            shield.timelineMode=true;
            shield.phase=frame/60;
            shield.assembly=Assembly(frame);
            shield.Apply(list,bolts);
        }
    }
}
