# SPDX-License-Identifier: GPL-3.0-or-later
# Explosion - game asset export from the built scene.
#   blender -b Explosion.blend -P export_assets.py -- <out_dir> [flipbooks|meshes|all]
# Writes:
#   Flipbooks/<name>/f00..f63.png  64 transparent frames per element (assembled to 8x8 atlases by make_textures.py)
#   Meshes/EXP_Parts.fbx / .glb     refraction dome, ground ring, shard and ember streak meshes
#   (fire and smoke are volumes in Blender; in a game they ship as the flipbooks)
#   flipbooks.json                  billboard size / centre / time span of every flipbook
import bpy, sys, os, json, math

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(ARGS[0])
WHAT = ARGS[1] if len(ARGS) > 1 else 'all'
S = bpy.context.scene
CTL = bpy.data.objects['EXP_Controller']
FPS = 60.0
START = CTL['start_frame']
CTL['loop_seed_step'] = 0

FLIPBOOKS = {
    # name: (objects, first second, last second, cell px, camera elevation deg, frame size m, centre height m)
    # Fire and smoke are volumes, whose object bounds Blender reports as empty, so the framing is
    # fixed here and checked afterwards (no frame may touch the cell border). Fire and smoke are
    # baked together: the smoke takes its look from the fire glowing through it, and rendered apart
    # it comes out much darker than in the showcase.
    'EXP_Explosion': (['EXP_Core', 'EXP_PrimaryFire', 'EXP_SecondaryFire', 'EXP_MainSmoke', 'EXP_ResidualSmoke'],
                      0.16, 2.60, 256, 20.0,
                      float(os.environ.get('FB_BODY_SIZE', 7.6)), float(os.environ.get('FB_BODY_Z', 3.0))),
    'EXP_GroundDust': (['EXP_GroundSmoke'], 0.17, 1.60, 256, 20.0,
                       float(os.environ.get('FB_DUST_SIZE', 8.0)), float(os.environ.get('FB_DUST_Z', 0.9))),
}
VOLUME_OBJECTS = {'EXP_Core', 'EXP_PrimaryFire', 'EXP_SecondaryFire', 'EXP_MainSmoke', 'EXP_ResidualSmoke',
                  'EXP_GroundSmoke'}
PROBE = os.environ.get('FB_PROBE') == '1'     # render 4 frames per flipbook only, to check framing
EFFECT_OBJECTS = [o for o in S.objects if o.name.startswith('EXP_') and o.type in {'MESH', 'VOLUME'}]


def set_time(t):
    f = START + t * FPS
    S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))


def flipbooks():
    info = {}
    # render only the Beauty layer, transparent film, no compositing, no showcase set
    for vl in S.view_layers:
        vl.use = vl.name == 'Beauty'
    S.render.use_compositing = False
    S.render.film_transparent = True
    S.render.image_settings.file_format = 'PNG'
    S.render.image_settings.color_mode = 'RGBA'
    S.eevee.taa_render_samples = int(os.environ.get('SAMPLES', 32))
    # the floor stays in the scene for its bounce light and is only hidden from the camera
    for name in ('Ground', 'Grid_Lines'):
        bpy.data.objects[name].visible_camera = False
    ember = bpy.data.materials['EXP_Ember'].node_tree
    hold = ember.nodes.new('ShaderNodeHoldout')
    for n in ember.nodes:
        if n.bl_idname == 'ShaderNodeOutputMaterial':
            ember.links.new(hold.outputs[0], n.inputs['Surface'])
    cam_data = bpy.data.cameras.new('Flipbook_Camera')
    cam_data.type = 'ORTHO'
    cam = bpy.data.objects.new('Flipbook_Camera', cam_data)
    S.collection.objects.link(cam)
    S.camera = cam
    for name, (objs, t0, t1, px, elev, size, cz) in FLIPBOOKS.items():
        keep = [bpy.data.objects[n] for n in objs]
        # Volume layers that are not part of this flipbook switch their node modifier off (EEVEE
        # ignores camera visibility for volumes). Other parts are hidden from the camera, except the
        # embers, which render as holdouts: EEVEE only allocates sun shadow-map pages around visible
        # surfaces, and with nothing visible inside the cloud the smoke reads as fully shadowed and
        # comes out nearly black. The embers fill the cloud and keep those pages alive.
        for o in EFFECT_OBJECTS:
            vol = o.name in VOLUME_OBJECTS
            for md in o.modifiers:
                md.show_render = md.show_viewport = (o in keep) or not vol
            o.visible_camera = o in keep or o.name == 'EXP_Embers'
        times = [t0 + (t1 - t0) * i / 63.0 for i in range(64)]
        el = math.radians(elev)
        d = 20.0
        # EEVEE only renders volumes inside its volumetric range, measured from the camera
        S.eevee.volumetric_start = d - 10.0
        S.eevee.volumetric_end = d + 10.0
        cam_data.clip_start = 1.0
        az = math.radians(30.0)              # same side as the showcase camera, so the lighting matches
        cam.location = (d * math.cos(el) * math.sin(az), -d * math.cos(el) * math.cos(az), cz + d * math.sin(el))
        cam.rotation_euler = (math.pi / 2 - el, 0.0, az)
        cam_data.ortho_scale = size
        cam_data.clip_end = 200
        S.render.resolution_x = S.render.resolution_y = px
        S.render.resolution_percentage = 100
        folder = os.path.join(OUT, 'Flipbooks', name)
        os.makedirs(folder, exist_ok=True)
        for i, t in enumerate(times):
            if PROBE and i not in (0, 12, 24, 36, 48, 63):
                continue
            S.render.filepath = os.path.join(folder, f'f{i:02d}.png')
            if os.path.exists(S.render.filepath):     # resumable
                continue
            set_time(t)
            bpy.ops.render.render(write_still=True)
        info[name] = dict(size_m=round(size, 3), centre_height_m=round(cz, 3), first_s=t0, last_s=t1, frames=64,
                          grid='8x8', cell_px=px, camera_elevation_deg=elev, camera_azimuth_deg=30.0, projection='orthographic',
                          alpha='straight')
        print('FLIPBOOK', name, info[name], flush=True)
    for o in EFFECT_OBJECTS:
        o.visible_camera = True
        for md in o.modifiers:
            md.show_render = md.show_viewport = True
    with open(os.path.join(OUT, 'flipbooks.json'), 'w') as f:
        json.dump(info, f, indent=2)


def export(objs, base):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    os.makedirs(os.path.join(OUT, 'Meshes'), exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'Meshes', base + '.fbx'), use_selection=True,
                             apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y',
                             mesh_smooth_type='FACE', add_leaf_bones=False, path_mode='STRIP')
    scrub_fbx(os.path.join(OUT, 'Meshes', base + '.fbx'))
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'Meshes', base + '.glb'), use_selection=True,
                              export_format='GLB', export_apply=True)


def scrub_fbx(path):
    """The FBX exporter records the absolute path of the source .blend file. Replace it with a relative
    path of the same byte length, so the binary layout stays valid and no local folder names ship."""
    import re
    data = open(path, 'rb').read()
    for m in set(re.findall(rb'[A-Za-z]:\\[^\x00]*?\.blend|/[^\x00]*?\.blend', data)):
        tail = b'Explosion.blend'
        n = len(m) - len(tail)
        if n < 0:
            continue
        data = data.replace(m, b'./' * (n // 2) + (b'/' if n % 2 else b'') + tail)
    open(path, 'wb').write(data)


def meshes():
    # simple shapes used by the refraction and ground parts (radius 1, Z up in Blender)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1.0)
    dome = bpy.context.active_object; dome.name = 'EXP_ShockDome'
    import bmesh
    bm = bmesh.new(); bm.from_mesh(dome.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
    bm.to_mesh(dome.data); bm.free()
    bpy.ops.mesh.primitive_circle_add(vertices=256, radius=1.0, fill_type='NOTHING')
    ring = bpy.context.active_object; ring.name = 'EXP_GroundRing'
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.extrude_region_shrink_fatten(TRANSFORM_OT_shrink_fatten={'value': 0.07})
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.45, radius2=0.0, depth=2.2)
    shard = bpy.context.active_object; shard.name = 'EXP_Shard'
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
    streak = bpy.context.active_object; streak.name = 'EXP_EmberStreak'
    streak.scale = (0.12, 0.12, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    parts = [dome, ring, shard, streak]
    export(parts, 'EXP_Parts')


if WHAT in ('flipbooks', 'all'):
    flipbooks()
if WHAT in ('meshes', 'all'):
    meshes()
print('EXPORT DONE', OUT)
