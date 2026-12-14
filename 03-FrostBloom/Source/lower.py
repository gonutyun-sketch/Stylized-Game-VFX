import bpy,sys,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Source'))
from capture import signature
sc=next(s for s in bpy.data.scenes if s.name.startswith('02'))
assert sc==bpy.context.scene
# Rebuild Cycles state as the transparent wind meshes enter and leave the scene.
sc.render.use_persistent_data=False
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
print('DEVICES',[(d.name,d.type) for d in prefs.devices if d.use],flush=True)
proof={}
assert len([im for im in bpy.data.images if im.packed_file])==3
assert sc.render.resolution_x==2160 and sc.render.resolution_y==1920 and sc.render.film_transparent
assert sc.cycles.device=='GPU' and any(d.use for d in prefs.devices)
ref=P/'Validation'/'locked.json'
ref=json.loads(ref.read_text()) if ref.is_file() else None
import shutil, time
start=time.monotonic()
first=[106,78,142,277,185]
for i,f in enumerate(first+[f for f in range(330) if f not in first]):
    sc.frame_set(f);bpy.context.view_layer.update()
    proof[f]=signature(sc,bpy.context.evaluated_depsgraph_get())
    if ref is not None: assert proof[f]==ref[str(f)],f
    out=P/'lower'/f'{f:03}.png'
    if not out.exists():
        hold=next((base for base in (18,68,135) if base<f<=base+2),None)
        temp=out.with_suffix('.tmp.png')
        if hold is not None:
            assert proof[f]==proof[hold]
            shutil.copyfile(out.with_name(f'{hold:03}.png'),temp)
        else:
            sc.render.filepath=str(temp)
            assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
        temp.replace(out)
    if i%10==0 or i==329:
        (P/'Validation'/'lower.json').write_text(json.dumps(dict(sorted(proof.items()))))
    print('CAST',i+1,'frame',f,'visible',proof[f]['visible'],'elapsed',round(time.monotonic()-start,1),flush=True)
print('PASS cast 330',flush=True)
