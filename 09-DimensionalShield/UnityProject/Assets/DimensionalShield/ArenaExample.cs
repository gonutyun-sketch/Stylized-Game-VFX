using UnityEngine;

namespace Dotmoss
{
    // A game-side example. Assign a scene camera and an instance of the prefab.
    public class ArenaExample : MonoBehaviour
    {
        public Camera view;
        public DimensionalShield shield;
        public bool automaticVolley=true;
        float elapsed;
        int index;
        bool shown=true;
        void Update()
        {
            if(!shown || !automaticVolley)return;
            elapsed+=Time.deltaTime;
            while(index<Volley.pattern.Length && Volley.pattern[index].hit.frame<=elapsed*60)
            {
                var hit=Volley.pattern[index++].hit;
                shield.Strike(shield.WorldPoint(hit.point),hit.power);
            }
            if(elapsed>=8){elapsed%=8;index=0;}
        }
        public void Toggle()
        {
            shown=!shown;
            if(shown)shield.Show();else shield.Hide();
        }
        void OnGUI()
        {
            var e=Event.current;
            if(e.type==EventType.KeyDown)
            {
                if(e.keyCode==KeyCode.Space)Toggle();
                if(e.keyCode==KeyCode.A)automaticVolley=!automaticVolley;
            }
            if(e.type!=EventType.MouseDown || !shown)return;
            var xy=new Vector3(e.mousePosition.x,Screen.height-e.mousePosition.y,0);
            Cast(view.ScreenPointToRay(xy),e.button==1?1.3f:.74f);
        }
        // Trace the rest paraboloid, so hits still register when the plates separate.
        public bool Cast(Ray ray,float power)
        {
            Vector3 p=shield.transform.InverseTransformPoint(ray.origin)/shield.radius;
            Vector3 d=shield.transform.InverseTransformVector(ray.direction).normalized;
            float a=.33f*(d.x*d.x+d.y*d.y);
            float b=.66f*(d.x*p.x+d.y*p.y)-d.z;
            float c=.33f*(p.x*p.x+p.y*p.y-1)-p.z;
            float discriminant=b*b-4*a*c;
            if(discriminant<0)return false;
            float t;
            if(a<.000001f){
                if(Mathf.Abs(b)<.00001f)return false;
                t=-c/b;
            }
            else{
                float delta=Mathf.Sqrt(discriminant);
                t=(-b-delta)/(2*a);
                if(t<0||((Vector2)(p+d*t)).sqrMagnitude>1)t=(-b+delta)/(2*a);
            }
            Vector2 point=p+d*t;
            if(t<0||point.sqrMagnitude>1)return false;
            shield.Strike(shield.WorldPoint(point),power);
            return true;
        }
    }
}
