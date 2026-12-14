"""Hold visibility of motes across keyed locks, save a new portable file, compare all geometry."""
import sys,bpy,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Source'))
from capture import signature
sc=bpy.context.scene
assert sc.name.startswith('02')
log=[]
for ob in sc.objects:
    if ob.type!='MESH' or not ob.animation_data:continue
    a=ob.animation_data.action
    if not a:continue
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    if c.data_path not in ('hide_render','hide_viewport'):continue
                    for t in (18,68,135):
                        start=c.evaluate(t)
                        if all(c.evaluate(t+j)==start for j in (1,2)):continue
                        end=c.evaluate(t+3)
                        log.append([ob.name,c.data_path,t,int(start),int(end)])
                        for dt in range(4):
                            c.keyframe_points.insert(t+dt,start if dt<3 else end,options={'FAST'}).interpolation='CONSTANT'
                        c.update()
print('CHANGES',log,flush=True)
initial=json.loads((P/'Validation'/'upper.json').read_text())
new={}
for f in range(330):
    sc.frame_set(f);bpy.context.view_layer.update()
    new[str(f)]=signature(sc,bpy.context.evaluated_depsgraph_get())
delta=[k for k in new if new[k]!=initial[k]]
print('CHANGED FRAMES',delta,flush=True)
for t in (18,68,135):
    print('CHECK',t,[new[str(t+j)]['sha256'][:9] for j in range(3)],flush=True)
assert set(delta)<=set(['69','70','137'])
assert all(new[str(t)]==new[str(t+1)]==new[str(t+2)] for t in (18,68,135))
(P/'Validation'/'locked.json').write_text(json.dumps(new))
sc.frame_set(104)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'FrostBloom_ATTACK.blend'),compress=True)
