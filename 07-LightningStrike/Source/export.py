# SPDX-License-Identifier: GPL-3.0-or-later
# Lightning Strike - bakes static game meshes (FBX and GLB) from the procedural effect.
# Usage: blender -b LightningStrike.blend -P export.py -- <output folder>
# The Game-Friendly preset is applied first. Each mesh is the hot core of the effect at one moment,
# with the effect colour in the vertex colour "Col" (alpha = normalised energy). Camera-facing glow
# ribbons are not exported: they depend on the Blender camera and are rebuilt by the engine material.
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(ARGS[0])
os.makedirs(OUT, exist_ok=True)
S = bpy.context.scene
CTL = next(o for o in S.objects if 'ls_time' in o)

GAME = dict(profile_resolution=4, glow_shells=1, branch_count=6, micro_branches=1.0, arc_density=0.5,
            spark_count=0.35)
STOPS = (0.0, 0.16, 0.40, 0.70, 1.0)
KEYS = ('residue_color', 'accent_color', 'outer_color', 'inner_color', 'core_color')

# name, seed, effect time in seconds, source objects
SHOTS = [
    ('Game_Bolt_A', 7, 0.600, ('LS_PrimaryLightning', 'LS_SecondaryBranches', 'LS_MicroArcs')),
    ('Game_Bolt_B', 8, 0.600, ('LS_PrimaryLightning', 'LS_SecondaryBranches', 'LS_MicroArcs')),
    ('Game_Bolt_C', 9, 0.600, ('LS_PrimaryLightning', 'LS_SecondaryBranches', 'LS_MicroArcs')),
    ('Game_GroundDischarge', 7, 0.760, ('LS_GroundDischarge',)),
    ('Game_ImpactBurst', 7, 0.610, ('LS_ImpactCore',)),
]


def heat_rgb(h):
    pal = [np.array(CTL[k][:3]) for k in KEYS]
    h = np.clip(h, 0.0, 1.0)[:, None]
    c = np.repeat(pal[0][None, :], len(h), 0)
    for i in range(1, 5):
        f = np.clip((h - STOPS[i - 1]) / (STOPS[i] - STOPS[i - 1]), 0.0, 1.0)
        c = c * (1 - f) + pal[i][None, :] * f
    return c


def attr(me, name, n):
    a = np.zeros(n)
    me.attributes[name].data.foreach_get('value', a)
    return a


def frame_for(t):
    fps = S.render.fps / S.render.fps_base
    return CTL['start_frame'] + t * fps / CTL['speed']


def bake(name, objs):
    dg = bpy.context.evaluated_depsgraph_get()
    verts, faces, cols = [], [], []
    base = 0
    for on in objs:
        ob = S.objects[on].evaluated_get(dg)
        me = ob.to_mesh()
        nv = len(me.vertices)
        if nv == 0:
            ob.to_mesh_clear()
            continue
        co = np.zeros(nv * 3)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3) @ np.array(ob.matrix_world)[:3, :3].T + np.array(ob.matrix_world)[:3, 3]
        lay, e, heat = attr(me, 'ls_layer', nv), attr(me, 'ls_e', nv), attr(me, 'ls_heat', nv)
        keep = (lay < 0.5) & (e > 0.05)
        remap = -np.ones(nv, dtype=np.int64)
        idx = np.nonzero(keep)[0]
        remap[idx] = np.arange(len(idx)) + base
        for p in me.polygons:
            vs = remap[list(p.vertices)]
            if (vs >= 0).all():
                faces.append(tuple(int(v) for v in vs))
        verts.append(co[idx])
        cols.append(np.concatenate([heat_rgb(heat[idx]), np.clip(e[idx] / 3.0, 0, 1)[:, None]], 1))
        base += len(idx)
        ob.to_mesh_clear()
    V = np.concatenate(verts) if verts else np.zeros((0, 3))
    C = np.concatenate(cols) if cols else np.zeros((0, 4))
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], faces)
    me.validate(clean_customdata=False)
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', C.astype(np.float32).ravel())
    me.color_attributes.active_color = ca
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(MAT)
    return ob


def material():
    m = bpy.data.materials.new('LS_Energy')
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    vc = nt.nodes.new('ShaderNodeVertexColor')
    vc.layer_name = 'Col'
    nt.links.new(vc.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 4.0
    return m


for k, v in GAME.items():
    CTL[k] = v
CTL['loop_period'] = 0.0
MAT = material()
col = bpy.data.collections.new('LS_GameExport')
S.collection.children.link(col)
made = []
for name, seed, t, objs in SHOTS:
    CTL['seed'] = seed
    CTL.update_tag()
    S.frame_set(int(round(frame_for(t))))
    bpy.context.view_layer.update()
    ob = bake(name, objs)
    col.objects.link(ob)
    made.append(ob)
    print('BAKED', name, 'verts', len(ob.data.vertices), 'tris', sum(len(p.vertices) - 2 for p in ob.data.polygons))

# Export from an empty, unsaved session: FBX records the open .blend path otherwise.
tmp = os.path.join(OUT, '_bake_tmp.blend')
bpy.data.libraries.write(tmp, set(made), fake_user=False)
names = [o.name for o in made]
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(tmp, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in names]
for o in dst.objects:
    bpy.context.scene.collection.objects.link(o)
    o.select_set(True)
bpy.context.view_layer.objects.active = dst.objects[0]
os.remove(tmp)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'LightningStrike_GameMeshes.glb'), export_format='GLB',
                          use_selection=True, export_vertex_color='ACTIVE', export_apply=False, export_yup=True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'LightningStrike_GameMeshes.fbx'), use_selection=True,
                         colors_type='LINEAR', use_metadata=False, axis_forward='-Z', axis_up='Y',
                         apply_scale_options='FBX_SCALE_UNITS', use_custom_props=False)
print('EXPORTED', OUT)
