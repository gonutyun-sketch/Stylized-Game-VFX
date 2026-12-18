# SPDX-License-Identifier: GPL-3.0-or-later
# Lightning Strike presets. Select a controller (or keep the default LS_Controller),
# set PRESET below and press Run Script in the Text Editor.
import bpy

PRESET = 'SHOWCASE'  # or 'GAME_FRIENDLY'

PRESETS = {
    'SHOWCASE': dict(profile_resolution=6, glow_shells=2, branch_count=10, micro_branches=2.5,
                     arc_density=1.0, spark_count=1.0, dynamic_lights_enable=True, light_intensity=1.0,
                     shockwave_enable=True, ground_discharge_enable=True),
    'GAME_FRIENDLY': dict(profile_resolution=4, glow_shells=1, branch_count=6, micro_branches=1.0,
                          arc_density=0.5, spark_count=0.35, dynamic_lights_enable=True, light_intensity=0.6,
                          shockwave_enable=True, ground_discharge_enable=True),
}


def apply(preset, ctl=None):
    ctl = ctl or bpy.context.active_object
    if ctl is None or 'ls_time' not in ctl:
        ctl = next(o for o in bpy.data.objects if 'ls_time' in o)
    for k, v in PRESETS[preset].items():
        ctl[k] = v
    ctl.update_tag()
    bpy.context.view_layer.update()
    print('Applied', preset, 'to', ctl.name)


if __name__ == '__main__':
    apply(PRESET)
