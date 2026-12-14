"""Use factory Blender with a live graphics context. Captures native overlays and the same camera."""
import sys,bpy,json,traceback,hashlib,struct
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'Source'))
from viewport import configure
todo=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['all']
def signature(sc,dg):
    geo=hashlib.sha256()
    amount=0
    for ob in sorted(sc.objects,key=lambda o:o.name):
        if ob.type!='MESH' or ob.name=='Graphite cyclorama':continue
        assert ob.hide_render==ob.hide_viewport,ob.name
        if ob.hide_render:continue
        ev=ob.evaluated_get(dg)
        geo.update(ob.name.encode())
        arr=[0.]*(3*len(ev.data.vertices));ev.data.vertices.foreach_get('co',arr)
        geo.update(struct.pack('%sf'%len(arr),*arr))
        geo.update(str(list(ev.matrix_world)).encode())
        amount+=1
    return {'camera':sc.camera.name,'projection':[list(r) for r in sc.camera.matrix_world],'width':sc.camera.data.ortho_scale,
            'visible':amount,'sha256':geo.hexdigest()}
def capture():
    try:
        mode=todo[0];win=bpy.context.window_manager.windows[0]
        area=next(a for a in win.screen.areas if a.type=='VIEW_3D')
        region=next(r for r in area.regions if r.type=='WINDOW')
        assert bpy.data.images['Boreal_Pigment.png'].packed_file
        checks={}
        for sc in sorted(bpy.data.scenes,key=lambda s:s.name):
            cast=sc.name.startswith('02');code=sc.name[:2]
            if not cast:continue
            if mode=='frames' and not cast:continue
            win.scene=sc
            with bpy.context.temp_override(window=win,area=area,region=region):
                sp=area.spaces.active;configure(sp);sp.camera=sc.camera
                sc.objects['Graphite cyclorama'].hide_set(True)
                for o in sc.objects:o.select_set(False)
                sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
                sc.render.film_transparent=False
                frames=range(330) if mode!='test' else (14,37,65,89,155)
                for f in frames:
                    sc.frame_set(f);bpy.context.view_layer.update()
                    if cast:checks[f]=signature(sc,bpy.context.evaluated_depsgraph_get())
                    out=P/'upper'/f'{f:03}.png' if cast else P/('Wire.png' if code=='01' else 'Proxy.png')
                    sc.render.filepath=str(out)
                    assert bpy.ops.render.opengl(write_still=True,view_context=True)=={'FINISHED'}
                # The identical camera evaluates a second time, with only studio equipment left.
                # Keep Blender's floor grid and both axes while hiding the artwork.
                for layer in sc.view_layers[0].layer_collection.children:
                    if not layer.name.startswith('00'):layer.exclude=True
                bpy.context.view_layer.update()
                import shutil
                recorded={}
                for f in frames:
                    sc.frame_set(f);bpy.context.view_layer.update()
                    pose=([list(row) for row in sc.camera.matrix_world],sc.camera.data.ortho_scale)
                    assert pose==(checks[f]['projection'],checks[f]['width'])
                    dest=P/'grid'/f'{f:03}.png'
                    if repr(pose) in recorded:
                        shutil.copyfile(recorded[repr(pose)],dest)
                    else:
                        sc.render.filepath=str(dest)
                        assert bpy.ops.render.opengl(write_still=True,view_context=True)=={'FINISHED'}
                        recorded[repr(pose)]=dest
                print('PLATES',len(recorded),flush=True)
                print(sc.name,sp.shading.background_type,sp.shading.type,sp.overlay.show_axis_x,sp.overlay.show_axis_y,sp.overlay.show_floor,sp.overlay.show_wireframes,flush=True)
        if checks:(P/'Validation'/'upper.json').write_text(json.dumps(checks))
        print('CAPTURE COMPLETE',flush=True)
    except Exception:traceback.print_exc()
    bpy.ops.wm.quit_blender()
if __name__=='__main__':bpy.app.timers.register(capture,first_interval=1.)
