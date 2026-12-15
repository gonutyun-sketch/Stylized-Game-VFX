"""Upper panel: the live Blender viewport in Solid mode with its own grid, axes and wireframes.
Needs a window: blender --factory-startup file.blend -P upper.py -- outdir percent [f1 f2 ...]
SPDX-License-Identifier: GPL-3.0-or-later"""
import bpy,sys,json,hashlib,traceback
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]).resolve();out.mkdir(parents=True,exist_ok=True)

def signature(sc):
    """Fingerprint of evaluated transforms and visibility. The lower pass writes the same list, so sync is testable."""
    dg=bpy.context.evaluated_depsgraph_get();h=hashlib.sha256();n=0
    for o in sorted(sc.objects,key=lambda o:o.name):
        e=o.evaluated_get(dg)
        if o.type!='MESH' or o.hide_render or o.name in('Atmosphere','Ground'):continue
        h.update(o.name.encode());h.update(repr([[round(v,4) for v in r] for r in e.matrix_world]).encode());h.update(str(len(e.data.vertices)).encode());n+=1
    c=sc.camera.evaluated_get(dg).matrix_world
    return dict(objects=n,sha=h.hexdigest()[:20],camera=[round(v,4) for r in c for v in r])

def configure(sp):
    sh,ov=sp.shading,sp.overlay
    sh.type='SOLID';sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.8,.8,.8);sh.background_type='THEME';sh.show_object_outline=True;sh.show_cavity=False
    sp.show_gizmo=False;ov.show_overlays=True;ov.show_floor=ov.show_axis_x=ov.show_axis_y=True;ov.show_axis_z=False;ov.show_cursor=ov.show_text=ov.show_extras=ov.show_relationship_lines=False
    ov.show_wireframes=True;ov.wireframe_threshold=1.;ov.wireframe_opacity=.38;sp.region_3d.view_perspective='CAMERA'

def capture():
    try:
        win=bpy.context.window_manager.windows[0];area=next(x for x in win.screen.areas if x.type=='VIEW_3D');reg=next(r for r in area.regions if r.type=='WINDOW');s=win.scene;sig={}
        s.render.resolution_percentage=int(a[1]);s.compositing_node_group=None
        bpy.data.objects['Atmosphere'].animation_data_clear();bpy.data.objects['Atmosphere'].hide_viewport=True
        bpy.data.objects['Ground'].hide_viewport=True        # the native grid is the floor here
        for o in s.objects:o.select_set(False)
        with bpy.context.temp_override(window=win,area=area,region=reg):
            configure(area.spaces.active);s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
            for f in (map(int,a[2:]) if len(a)>2 else range(s.frame_start,s.frame_end+1)):
                s.frame_set(f);sig[f]=signature(s);s.render.filepath=str(out/f'{f:03}.png');bpy.ops.render.opengl(write_still=True,view_context=True)
        (out/'signature.json').write_text(json.dumps(sig));print('UPPER DONE',len(sig),flush=True)
    except Exception:traceback.print_exc()
    bpy.ops.wm.quit_blender()
if __name__=='__main__':bpy.app.timers.register(capture,first_interval=1.)
