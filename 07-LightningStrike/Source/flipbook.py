# SPDX-License-Identifier: GPL-3.0-or-later
# Lightning Strike - renders the frames of two flipbooks with orthographic cameras.
#   Bolt:  side view of the sky-to-ground channel (cells 1:2), for a camera-facing billboard.
#   Decal: top view of the ground discharge, impact and shockwave (square cells), for a floor decal.
# Usage: blender -b LightningStrike.blend -P flipbook.py -- <output folder>
# Frames are rendered on black with glare off; atlas.py packs them and derives alpha from brightness.
import math
import os
import sys

import bpy

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(ARGS[0])
S = bpy.context.scene
CTL = next(o for o in S.objects if 'ls_time' in o)

BOOKS = {
    'Bolt': dict(objs=('LS_PrimaryLightning', 'LS_SecondaryBranches', 'LS_MicroArcs', 'LS_SkyCrackle'),
                 frames=32, t0=0.42, t1=1.95, res=(512, 1024), scale=8.4, loc=(0.0, -20.0, 3.95),
                 rot=(math.radians(90), 0.0, 0.0)),
    'GroundDecal': dict(objs=('LS_GroundDischarge', 'LS_Shockwave', 'LS_ImpactCore', 'LS_ResidualEnergy'),
                        frames=64, t0=0.59, t1=2.25, res=(512, 512), scale=7.2, loc=(0.0, 0.0, 20.0),
                        rot=(0.0, 0.0, 0.0)),
}

CTL['loop_period'] = 0.0
CTL['seed'] = 7
CTL.update_tag()
vl = bpy.context.view_layer
for lc in vl.layer_collection.children:
    if lc.name == 'SHOWCASE':
        lc.exclude = True
for o in S.objects:
    if o.type == 'LIGHT':
        o.hide_render = True
S.render.film_transparent = False
S.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0
S.render.use_compositing = False
S.eevee.taa_render_samples = 32
S.render.resolution_percentage = 100
S.render.image_settings.file_format = 'PNG'
S.render.image_settings.color_mode = 'RGB'

cam_data = bpy.data.cameras.new('LS_FlipbookCam')
cam_data.type = 'ORTHO'
cam = bpy.data.objects.new('LS_FlipbookCam', cam_data)
S.collection.objects.link(cam)
S.camera = cam
fps = S.render.fps / S.render.fps_base
fx_objs = [o for o in S.objects if o.name.startswith('LS_') and o.type == 'MESH']

for name, b in BOOKS.items():
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    for o in fx_objs:
        o.hide_render = o.name not in b['objs']
    cam.location = b['loc']
    cam.rotation_euler = b['rot']
    cam_data.ortho_scale = b['scale']
    cam_data.sensor_fit = 'AUTO'
    S.render.resolution_x, S.render.resolution_y = b['res']
    for i in range(b['frames']):
        t = b['t0'] + (b['t1'] - b['t0']) * i / (b['frames'] - 1)
        f = CTL['start_frame'] + t * fps / CTL['speed']
        S.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        S.render.filepath = os.path.join(d, f'{i:03d}.png')
        bpy.ops.render.render(write_still=True)
    print('BOOK', name, b['frames'])
