"""Final render of the lower panel. Resumable: finished frames are skipped, files appear only when complete.
blender -b file.blend -P final.py -- outdir percent samples [first last]
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy,sys,time,json,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import upper as U
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]).resolve();out.mkdir(parents=True,exist_ok=True);s=bpy.context.scene;r=s.render
r.resolution_percentage=int(a[1]);s.eevee.taa_render_samples=int(a[2]);r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.compression=40;r.use_stamp=False
for n in dir(r):
    if n.startswith('use_stamp_'):setattr(r,n,False)
F=range(int(a[3]),int(a[4])+1) if len(a)>4 else range(360);J=out/'signature.json';sig=json.loads(J.read_text()) if J.exists() else {};t0=time.time();n=0
for f in F:
    p=out/f'{f:03}.png'
    if p.exists() and str(f) in sig:continue
    s.frame_set(f);sig[str(f)]=U.signature(s);q=out/'_part.png';r.filepath=str(q);bpy.ops.render.render(write_still=True);os.replace(q,p);J.write_text(json.dumps(sig));n+=1
    if n%20==0:print('FINAL',f,n,round(time.time()-t0),'s',flush=True)
print('FINAL DONE',len(list(out.glob('[0-9]*.png'))),round(time.time()-t0),'s',r.resolution_x*r.resolution_percentage//100,r.resolution_y*r.resolution_percentage//100,'samples',s.eevee.taa_render_samples,flush=True)
