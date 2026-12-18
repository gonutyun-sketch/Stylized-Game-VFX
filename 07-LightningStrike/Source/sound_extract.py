# SPDX-License-Identifier: GPL-3.0-or-later
# Lightning Strike - reads what the sound design needs from the scene:
#   sync.json  camera matrix and ground-light positions (for stereo placement)
#   chan.json  centre line of the primary bolt for seeds 7 and 8 (the thunder channels)
# Usage: blender -b LightningStrike.blend -P sound_extract.py -- <output folder>
import bpy, json, os, sys
import numpy as np

out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
S = bpy.context.scene

S.frame_set(55)
lights = [o for o in S.objects if o.type == 'LIGHT' and o.name.startswith('LS_Light_Ground')]
frames = [{} for _ in range(55)]
frames[54] = dict(L_pos={o.name[9:]: list(o.matrix_world.translation) for o in lights})
json.dump(dict(cam=[list(r) for r in S.camera.matrix_world], frames=frames), open(os.path.join(out, 'sync.json'), 'w'))

res = {}
for f in (49, 229):         # impact frames of the two showcase strikes (seeds 7 and 8)
    S.frame_set(f)
    e = bpy.data.objects['LS_PrimaryLightning'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    m = e.to_mesh()
    n = len(m.vertices)
    co = np.zeros(n * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    lay = np.zeros(n); m.attributes['ls_layer'].data.foreach_get('value', lay)
    u = np.zeros(n); m.attributes['ls_u'].data.foreach_get('value', u)
    sel = lay == 0
    uu = np.round(u[sel], 5); P = co[sel]
    keys = np.unique(uu)
    res[str(f)] = dict(u=keys.tolist(), c=np.array([P[uu == k].mean(0) for k in keys]).tolist())
    e.to_mesh_clear()
json.dump(res, open(os.path.join(out, 'chan.json'), 'w'))
print('SOUND DATA', out)
