# SPDX-License-Identifier: GPL-3.0-or-later
# Explosion - builds the complete .blend from an empty factory scene.
# Usage: blender -b --factory-startup -P build.py -- out.blend
import sys
import os
import math
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsl
from dsl import Tree, node, out, connect, find_in, math_, clamp, mix, vec, sep, mapr, smoothstep, noise, maxf, minf
import xfx

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = ARGS[0] if ARGS else None
D = bpy.data
S = bpy.context.scene


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


PALETTE = {  # controller key -> default (sRGB hex), linearised on build
    'core_color': 'FFF2D2', 'gold_color': 'FFC93A', 'fire_color': 'FF8A1C', 'outer_color': 'E5370F',
    'char_color': '4A1206', 'smoke_color': '9A9089', 'ground_smoke_color': '857B73', 'ember_color': 'FFB040',
    'light_color': 'FFA24A',
}

PARAMS = [  # name, default, min, max, description
    ('seed', 3, 0, 9999, 'Random seed for every emitter'),
    ('overall_scale', 1.0, 0.05, 20.0, 'Uniform scale of the whole effect around the ground origin'),
    ('speed', 1.0, 0.1, 5.0, 'Playback speed of the whole effect'),
    ('start_frame', 13, -100000, 100000, 'Frame where the effect starts'),
    ('loop_period', 3.0, 0.0, 60.0, 'Restart the effect every N seconds (0 plays once)'),
    ('loop_seed_step', 1, 0, 100, 'Seed added on every loop so each explosion looks different'),
    ('fire_intensity', 1.0, 0.0, 4.0, 'Size and heat of the core and both fire layers'),
    ('emission', 1.0, 0.0, 10.0, 'Emission multiplier for core, fire, embers, fragments and ground shockwave'),
    ('fire_lifetime', 1.0, 0.3, 3.0, 'Lifetime multiplier for the fire layers'),
    ('smoke_enable', True, None, None, 'Show the main, ground and residual smoke'),
    ('smoke_density', 1.0, 0.0, 2.0, 'Density of the smoke volumes and of the soot in the cooling fire'),
    ('smoke_amount', 1.0, 0.0, 3.0, 'Puff count multiplier for all smoke layers'),
    ('shockwave_enable', True, None, None, 'Show the glowing ground shockwave'),
    ('shockwave_scale', 1.0, 0.1, 4.0, 'Final radius of the ground shockwave'),
    ('shockwave_intensity', 1.0, 0.0, 4.0, 'Brightness of the ground shockwave'),
    ('embers_enable', True, None, None, 'Show the three ember tiers'),
    ('ember_amount', 1.0, 0.0, 4.0, 'Ember count multiplier'),
    ('ember_lifetime', 1.0, 0.2, 3.0, 'Ember lifetime multiplier'),
    ('fragments_enable', True, None, None, 'Show the golden energy fragments'),
    ('anticipation_enable', True, None, None, 'Show the energy gathering before the detonation'),
    ('distortion_enable', True, None, None, 'Refraction shockwave: bend the background as the blast front passes'),
    ('distortion_strength', 1.0, 0.0, 4.0, 'Displacement of the refraction shockwave'),
    ('distortion_width', 1.0, 0.2, 3.0, 'Thickness of the refracting band'),
    ('distortion_scale', 1.0, 0.1, 4.0, 'Final radius of the refraction front'),
    ('distortion_noise', 1.0, 0.0, 3.0, 'Irregularity of the refracting edge'),
    ('distortion_falloff', 1.0, 0.2, 4.0, 'How fast the refraction weakens as it expands'),
    ('heat_enable', True, None, None, 'Heat haze around and above the flames'),
    ('heat_strength', 1.0, 0.0, 4.0, 'Displacement of the heat haze'),
    ('heat_scale', 1.0, 0.2, 4.0, 'Size of the haze ripples (higher is finer)'),
    ('heat_noise', 1.0, 0.0, 3.0, 'Amount of fine turbulent detail in the haze'),
    ('heat_duration', 1.0, 0.2, 3.0, 'How long the haze lingers after the fire'),
]


def coll(name, parent):
    c = D.collections.new(name)
    parent.children.link(c)
    return c


# ---------------------------------------------------------------------------------------------- drivers
def var(d, name, obj, path):
    v = d.variables.new()
    v.name = name
    v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'OBJECT'
    v.targets[0].id = obj
    v.targets[0].data_path = path
    return v


def drive(id_, path, expression, vars_, index=-1):
    fc = id_.driver_add(path, index) if index >= 0 else id_.driver_add(path)
    d = fc.driver
    d.type = 'SCRIPTED'
    for name, obj, p in vars_:
        var(d, name, obj, p)
    d.expression = expression
    assert d.is_simple_expression, (path, expression)
    return fc


def _scene_vars(d):
    for n, p in (('fps', 'render.fps'), ('fb', 'render.fps_base')):
        v = d.variables.new()
        v.name = n
        v.type = 'CONTEXT_PROP'
        v.targets[0].context_property = 'ACTIVE_SCENE'
        v.targets[0].data_path = p


def time_driver(ctl):
    raw = '(frame-st)*sp/(fps/fb)'
    loop = f'({raw}-(P>0)*floor(({raw})/max(P,0.001))*P)'
    for prop, expr, extra in (('ex_time', loop, ()),
                              ('ex_seed', f'sd+(P>0)*floor(({raw})/max(P,0.001))*step',
                               (('sd', '["seed"]'), ('step', '["loop_seed_step"]')))):
        fc = ctl.driver_add(f'["{prop}"]')
        d = fc.driver
        d.type = 'SCRIPTED'
        for n, p in (('st', '["start_frame"]'), ('sp', '["speed"]'), ('P', '["loop_period"]')) + extra:
            var(d, n, ctl, p)
        _scene_vars(d)
        d.expression = expr
        assert d.is_simple_expression, expr


def drive_color(sock, ctl, key):
    for ch in range(3):
        fc = sock.driver_add('default_value', ch)
        d = fc.driver
        d.type = 'AVERAGE'
        var(d, 'v', ctl, f'["{key}"][{ch}]')


def drive_value(sock, ctl, prop):
    fc = sock.driver_add('default_value')
    d = fc.driver
    d.type = 'AVERAGE'
    var(d, 'v', ctl, f'["{prop}"]')


# ---------------------------------------------------------------------------------------------- shaders
def geo_attr(name):
    return out(node('ShaderNodeAttribute', attribute_type='GEOMETRY', attribute_name=name), 'Factor')


def heat_group(ctl):
    """Temperature (0..1) -> stylised banded colour. Colours are driven by the controller palette."""
    ng = D.node_groups.new('EXP Heat Ramp', 'ShaderNodeTree')
    with Tree(ng) as T:
        T.socket('Color', 'color', 'OUTPUT')
        T.socket('Temperature', 'float')
        T.socket('Band Softness', 'float', default=0.09)
        t = T.gi('Temperature')
        w = T.gi('Band Softness')
        stops = [(0.0, 'char_color'), (0.22, 'outer_color'), (0.45, 'fire_color'), (0.68, 'gold_color'),
                 (0.9, 'core_color')]
        col = None
        for i, (pos, key) in enumerate(stops):
            rgb = node('ShaderNodeRGB', label=key)
            drive_color(rgb.outputs[0], ctl, key)
            c = out(rgb)
            if col is None:
                col = c
            else:
                f = smoothstep(pos - w, pos + w, t)
                mx = node('ShaderNodeMix', data_type='RGBA', ins={'Factor': f, 'A': col, 'B': c})
                col = out(mx, 'Result')
        T.output('Color', col)
        dsl.layout(ng)
    return ng


def ctl_value(ctl, prop):
    v = node('ShaderNodeValue', label=prop)
    drive_value(v.outputs[0], ctl, prop)
    return out(v)


def mat_fire(name, hg, ctl, core=False):
    """Living flame surface. Temperature follows the form (hot where the mass faces the camera and
    bulges out, cooler in creases and at the silhouette), is broken up by two upward-flowing,
    domain-warped noises, and is mapped through the painted heat ramp. As a lobe ages its cooler
    parts burn away with a soft, dark-red edge instead of a hard cut."""
    m = D.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = 'DITHERED'
    # back faces stay on: where the surface burns open, the inner wall shows as deeper, redder fire
    # (a thick body) instead of the empty inside of a paper shell
    m.use_backface_culling = False
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        a = geo_attr('age')
        lump = geo_attr('lump')
        back = out(node('ShaderNodeNewGeometry'), 'Backfacing')
        erode = geo_attr('erode')
        sd = geo_attr('seed')
        t = time_value(ctl)
        lw = node('ShaderNodeLayerWeight', ins={'Blend': 0.3})
        facing = out(lw, 'Facing')          # 0 facing the camera, 1 at the silhouette
        centre = 1.0 - facing
        co = out(node('ShaderNodeTexCoord'), 'Object')
        up = vec(0.0, 0.0, 1.0)
        flow = co * 1.3 - up * (t * 0.9) + vec(sd * 3.0, sd * 1.7, 0.0)
        warp = noise(flow * 0.8, 1.0, 2.0, 0.5, w=t * 0.4, color=True) - vec(0.5)
        # broad, vertically stretched flowing streaks (painterly), plus a whisper of fine detail
        n1 = noise(vec(1.0, 1.0, 0.45) * flow * 1.6 + warp * 1.3, 1.0, 2.0, 0.45, w=t * 0.6)
        n2 = noise(flow * 5.0 + warp * 2.0, 1.0, 2.0, 0.45, w=t * 1.4 + 2.0)
        heat = clamp(1.0 - a * 1.05)
        # form shading: creases (ambient occlusion) run cooler and redder, lobes that face up and
        # towards the camera run hotter, so the mass reads as a sculpted volume, not a flat blob
        cav = clamp(geo_attr('cav'), -1.0, 1.0)
        nw = out(node('ShaderNodeNewGeometry'), 'Normal')
        key = clamp(dsl.vmath('DOT_PRODUCT', nw, vec(0.25, -0.45, 0.86)))
        form = (cav + 0.15) * -0.16 + (key - 0.5) * 0.2
        cx, cy, cz = sep(co)
        # broad hot / cool zones that ignore the lobe boundaries, so the mass reads as one painted
        # fireball (white-gold heart low in the middle, orange body, red crown) and not as popcorn
        zone = noise(flow * 0.55 + warp * 0.6 + vec(4.0, 1.0, 0.0), 1.0, 1.0, 0.4, w=t * 0.25 + 7.0)
        high = smoothstep(0.6, 3.4, cz)
        if core:
            temp = 0.78 + heat * 0.22 + centre * 0.12 + (n1 - 0.5) * 0.22 + lump * 0.12
        else:
            temp = (heat * (0.5 + centre * 0.3) + (zone - 0.5) * (0.55 + heat * 0.2) + (n1 - 0.5) * 0.3
                    + (n2 - 0.5) * 0.05 + lump * 0.06 + form * (0.35 + heat * 0.4)
                    - high * (0.12 + a * 0.25) + 0.06)
        temp = temp - back * 0.22
        temp = temp * ctl_value(ctl, 'fire_intensity') ** 0.35
        # soft burn-away: cooler, older, outer regions first
        th = smoothstep(0.12 if core else 0.22, 0.85, a) * 1.45
        e = erode + (n1 - 0.5) * 0.35 + centre * 0.42 + heat * 0.05
        alpha = smoothstep(th, th + 0.12, e)
        burn = 1.0 - smoothstep(th, th + 0.30, e)
        temp = temp - burn * smoothstep(0.05, 0.3, a) * 0.32
        # ragged silhouette: flame wisps instead of a clean rounded outline
        rag = smoothstep(0.05, 0.32, centre + (n1 - 0.5) * 0.55 + (n2 - 0.5) * 0.25 + 0.12)
        alpha = alpha * smoothstep(0.05, 0.14, temp) * rag
        col = out(dsl.group(hg, ins={'Temperature': temp}))
        tc = clamp(temp, 0.0, 1.2)
        strength = (math_('POWER', tc, 2.2) * (2.4 if core else 2.2) + 0.3) * ctl_value(ctl, 'emission')
        em = node('ShaderNodeEmission', ins={'Color': col, 'Strength': strength})
        body = em
        if not core:
            # soot: dark, lit patches that spread over the fireball as it cools and hand it to the smoke
            ns = noise(flow * 0.9 + warp * 0.8 + vec(7.0, 3.0, 1.0), 1.0, 3.0, 0.55, w=t * 0.3 + 11.0)
            lim = 0.8 - smoothstep(0.25, 0.9, a) * 0.42
            soot = smoothstep(lim, lim + 0.18, ns + (1.0 - centre) * 0.1 - lump * 0.25)
            srgb = node('ShaderNodeRGB', label='smoke_color')
            drive_color(srgb.outputs[0], ctl, 'smoke_color')
            dif = node('ShaderNodeBsdfDiffuse', ins={'Color': out(srgb) * 0.16})
            sem = node('ShaderNodeEmission', ins={'Color': col, 'Strength': strength * 0.12})
            sadd = node('ShaderNodeAddShader', ins={0: out(dif), 1: out(sem)})
            body = node('ShaderNodeMixShader', ins={1: out(em), 2: out(sadd), 'Fac': soot})
            # soot is thin: it lets the smoke volume behind it show and burns away faster
            alpha = alpha * (1.0 - soot * (0.35 + smoothstep(0.4, 0.9, a) * 0.6))
        tr = node('ShaderNodeBsdfTransparent')
        mixs = node('ShaderNodeMixShader', ins={1: out(tr), 2: out(body), 'Fac': clamp(alpha)})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Surface'), out(mixs))
        aov = node('ShaderNodeOutputAOV', aov_name='fx')
        connect(find_in(aov, 'Value'), clamp(alpha))
        dsl.layout(nt)
    return m


def mat_smoke(name, hg, ctl, color_key):
    m = D.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = 'DITHERED'
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        a = geo_attr('age')
        lump = geo_attr('lump')
        erode = geo_attr('erode')
        glow = geo_attr('fire_glow')
        lw = node('ShaderNodeLayerWeight', ins={'Blend': 0.45})
        facing = out(lw, 'Facing')
        co = out(node('ShaderNodeTexCoord'), 'Object')
        fine = noise(co * 5.0, 1.0, 4.0, 0.62) - 0.5
        rgb = node('ShaderNodeRGB', label=color_key)
        drive_color(rgb.outputs[0], ctl, color_key)
        base = out(rgb)
        # stylised lighting: diffuse light captured with Shader to RGB, banded per channel so warm
        # explosion light tints the highlights while the studio light keeps the form readable
        dif = node('ShaderNodeBsdfDiffuse', ins={'Color': (1.0, 1.0, 1.0, 1.0)})
        c = out(node('ShaderNodeShaderToRGB', ins={'Shader': out(dif)}), 'Color')
        cr, cg, cb = sep(c)
        band = vec(smoothstep(0.004, 0.06, cr), smoothstep(0.004, 0.06, cg), smoothstep(0.004, 0.06, cb))
        hot = vec(smoothstep(0.08, 0.6, cr), smoothstep(0.08, 0.6, cg), smoothstep(0.08, 0.6, cb))
        cav = clamp(0.78 + lump * 0.9 + fine * 0.3, 0.3, 1.3)
        shade = (band * 1.5 + hot * 1.2 + vec(0.55)) * cav
        lit = node('ShaderNodeVectorMath', operation='MULTIPLY', ins={0: shade, 1: base})
        g = math_('POWER', clamp(glow), 1.5) * (1.0 - smoothstep(0.0, 0.7, a) * 0.6)
        gcol = out(dsl.group(hg, ins={'Temperature': g * 0.75 + 0.15}))
        glow_rgb = gcol * (g * 3.2 * ctl_value(ctl, 'emission'))
        em = node('ShaderNodeEmission', ins={'Color': out(lit, 0) + glow_rgb, 'Strength': 1.0})
        body = em
        th = smoothstep(0.55, 1.0, a) * 1.05
        dissolve = smoothstep(th - 0.02, th + 0.10, erode + fine * 0.25)
        edge = 1.0 - smoothstep(0.3 if 'Ground' in name else 0.5, 1.0, facing)
        alpha = clamp(dissolve * edge * ctl_value(ctl, 'smoke_density'))
        tr = node('ShaderNodeBsdfTransparent')
        mixs = node('ShaderNodeMixShader', ins={1: out(tr), 2: out(body), 'Fac': alpha})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Surface'), out(mixs))
        dsl.layout(nt)
    return m


def time_value(ctl):
    v = node('ShaderNodeValue', label='ex_time')
    drive_value(v.outputs[0], ctl, 'ex_time')
    return out(v)


def mat_smoke_volume(name, hg, ctl, color_key, dens_mul=8.0, ground=False):
    """Volumetric smoke. The blob gives a soft interior ramp (no hard surface); two flowing noises
    carve it into billows and wisps, more so as it ages, so it thins out instead of shrinking. A
    small ambient term keeps the shadowed side readable once the fire light is gone."""
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        dens = geo_attr('density')
        a = geo_attr('age')
        glow = geo_attr('fire_glow')
        t = time_value(ctl)
        co = out(node('ShaderNodeTexCoord'), 'Object')
        cx, cy, cz = sep(co)
        if ground:
            # dust rolls outward along the floor
            radial = dsl.vmath('NORMALIZE', vec(cx, cy, 0.0))
            adv = co - radial * (t * 0.7) + vec(0.0, 0.0, 0.0)
            sc1, sc2 = 2.2, 7.0
        else:
            adv = co - vec(0.0, 0.0, 0.8) * t
            sc1, sc2 = 1.15, 3.6
        warp = noise(adv * 0.7, 1.0, 2.0, 0.5, w=t * 0.3, color=True) - vec(0.5)
        n1 = noise(adv * sc1 + warp * 1.2, 1.0, 4.0, 0.6, w=t * 0.35)
        n2 = noise(adv * sc2 + warp * 1.8, 1.0, 3.0, 0.6, w=t * 0.7 + 3.0)
        # fine wisps only matter at the thin outer edge, where they fray the silhouette
        n3 = noise(adv * sc2 * 2.4 + warp * 2.5, 1.0, 2.0, 0.55, w=t * 1.1 + 6.0)
        nn = n1 * 0.55 + n2 * 0.3 + n3 * 0.15
        carve = 0.72 + smoothstep(0.2, 1.0, a) * 0.5
        shape = dens - (1.0 - nn) * carve + 0.26
        detail = smoothstep(0.02, 0.3, shape) * smoothstep(0.0, 0.1, dens)
        fade = 1.0 - smoothstep(0.45, 1.0, a)
        d = detail * math_('POWER', fade, 0.8) * dens_mul * ctl_value(ctl, 'smoke_density')
        if ground:
            d = d * smoothstep(0.0, 0.12, cz)        # depth fade where the dust meets the floor
        rgb = node('ShaderNodeRGB', label=color_key)
        drive_color(rgb.outputs[0], ctl, color_key)
        g = math_('POWER', clamp(glow), 1.4) * (1.0 - smoothstep(0.0, 0.75, a) * 0.7)
        gcol = out(dsl.group(hg, ins={'Temperature': g * 0.45 + 0.3}))
        # young smoke is sooty and dark, it greys and lightens as it ages
        sc = out(node('ShaderNodeMix', data_type='RGBA', ins={'Factor': smoothstep(0.08, 0.55, a),
                                                              'A': out(rgb) * 0.5, 'B': out(rgb)}), 'Result')
        amb = sc * 0.1
        emc = gcol * (g * 5.0 * ctl_value(ctl, 'emission')) + amb
        pv = node('ShaderNodeVolumePrincipled', ins={'Color': sc, 'Density': d, 'Anisotropy': 0.25,
                                                     'Absorption Color': (0.0, 0.0, 0.0, 1.0),
                                                     'Emission Color': emc,
                                                     'Emission Strength': detail * math_('POWER', fade, 0.8)})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Volume'), out(pv))
        dsl.layout(nt)
    return m


def mat_fire_volume(name, hg, ctl):
    """Fireball body as an emissive, lightly sooty volume. Emission builds up through the depth of
    the mass, so the thick heart reads white-gold and the thin rim deep orange-red without a hard
    surface. Flowing noises carve flame-like billows into the density, the temperature cools from
    the outside in and from the crown down as the fireball ages, and the same volume darkens into
    soot, so fire hands over to smoke without a cut."""
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        dens = geo_attr('density')
        a = geo_attr('age')
        t = time_value(ctl)
        co = out(node('ShaderNodeTexCoord'), 'Object')
        cx, cy, cz = sep(co)
        adv = co - vec(0.0, 0.0, 1.0) * (t * 1.1)
        warp = noise(adv * 0.8, 1.0, 2.0, 0.5, w=t * 0.5, color=True) - vec(0.5)
        n1 = noise(vec(1.0, 1.0, 0.55) * adv * 1.3 + warp * 1.3, 1.0, 3.0, 0.55, w=t * 0.6)
        n2 = noise(adv * 3.4 + warp * 2.0, 1.0, 3.0, 0.55, w=t * 1.2 + 3.0)
        n3 = noise(adv * 8.0 + warp * 2.6, 1.0, 2.0, 0.5, w=t * 1.8 + 6.0)
        nn = n1 * 0.55 + n2 * 0.3 + n3 * 0.15
        carve = 0.55 + smoothstep(0.15, 0.9, a) * 0.55
        shape = dens - (1.0 - nn) * carve + 0.3
        # the gate keeps noise from lighting up empty voxels around the mass
        body = smoothstep(0.03, 0.13, shape) * smoothstep(0.0, 0.1, dens)
        fade = 1.0 - smoothstep(0.55, 1.0, a)
        heat = clamp(1.0 - a * 1.1)
        high = smoothstep(0.8, 3.6, cz)
        inner = smoothstep(0.1, 0.9, shape)
        temp = (heat * (0.36 + inner * 0.44) + (n1 - 0.5) * 0.55 + (n2 - 0.5) * 0.22
                - high * (0.1 + a * 0.3) + 0.05
                # cooler lanes between billows give the mass sculpted, readable sub-forms
                - (1.0 - smoothstep(0.32, 0.56, n2)) * 0.22) * ctl_value(ctl, 'fire_intensity') ** 0.35
        col = out(dsl.group(hg, ins={'Temperature': temp}))
        tc = clamp(temp, 0.0, 1.2)
        glow = (math_('POWER', tc, 2.6) * 3.4 + 0.22) * smoothstep(0.08, 0.3, temp) * ctl_value(ctl, 'emission')
        # soot grows where the fire is cool, so the cooling mass greys into the smoke volume
        soot = smoothstep(0.42, 0.05, temp) * smoothstep(0.1, 0.5, a)
        srgb = node('ShaderNodeRGB', label='smoke_color')
        drive_color(srgb.outputs[0], ctl, 'smoke_color')
        d = body * fade * (0.9 + soot * 5.0) * ctl_value(ctl, 'smoke_density') ** 0.5
        pv = node('ShaderNodeVolumePrincipled', ins={'Color': out(srgb) * 0.6, 'Density': d * 3.5,
                                                     'Anisotropy': 0.2,
                                                     'Absorption Color': (0.0, 0.0, 0.0, 1.0),
                                                     'Emission Color': col,
                                                     'Emission Strength': body * fade * glow * (1.0 - soot)})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Volume'), out(pv))
        dsl.layout(nt)
    return m


def mat_distortion(name, kind, ctl):
    """Writes a screen-space displacement (fraction of frame height) to the AOV 'dist'. The surface
    itself is black and only renders in a distortion view layer."""
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        env = geo_attr('env')
        t = time_value(ctl)
        nrm = out(node('ShaderNodeNewGeometry'), 'Normal')
        nc = out(node('ShaderNodeVectorTransform', vector_type='NORMAL', convert_from='WORLD',
                      convert_to='CAMERA', ins={'Vector': nrm}))
        nx, ny, nz = sep(nc)
        co = out(node('ShaderNodeTexCoord'), 'Object')
        facing = dsl.absf(nz)
        if kind == 'shock':
            # a lens-shaped band at the dome silhouette pushes the background outward
            jit = noise(co * 2.0, 1.0, 2.0, 0.5, w=t * 2.0) - 0.5
            # band measured in projected radius (1 at the silhouette), so its on-screen width is even
            rr = dsl.sqrtf(dsl.maxf(1.0 - facing * facing, 0.0))
            W = ctl_value(ctl, 'distortion_width') * 0.2
            band = clamp((1.0 - rr) / W + jit * 0.5 * ctl_value(ctl, 'distortion_noise'))
            f = dsl.sinf(band * math.pi) ** 1.5
            tm = 0.55 + noise(co * 2.4, 1.0, 2.0, 0.5, w=t * 3.0 + 5.0) * 0.9
            dirv = dsl.vmath('NORMALIZE', vec(nx, ny, 0.0))
            disp = dirv * (f * tm)
            k = ctl_value(ctl, 'distortion_strength') * ctl_value(ctl, 'distortion_enable') * 0.03
        elif kind == 'ripple':
            across = geo_attr('across')
            ang = geo_attr('ang')
            f = dsl.expf(across * across * -2.6) * (1.0 - dsl.absf(across))
            brk = smoothstep(0.30, 0.62, noise(vec(dsl.cosf(ang) * 2.2, dsl.sinf(ang) * 2.2, t * 2.5),
                                               1.0, 2.0, 0.5))
            tm = 0.3 + brk * 0.9 * ctl_value(ctl, 'distortion_noise') + (1.0 - ctl_value(ctl, 'distortion_noise')) * 0.45
            wc = out(node('ShaderNodeVectorTransform', vector_type='VECTOR', convert_from='WORLD',
                          convert_to='CAMERA', ins={'Vector': vec(dsl.cosf(ang), dsl.sinf(ang), 0.0)}))
            wx, wy, _ = sep(wc)
            dirv = dsl.vmath('NORMALIZE', vec(wx, wy, 0.0))
            disp = dirv * (f * tm)
            k = ctl_value(ctl, 'distortion_strength') * ctl_value(ctl, 'distortion_enable') * 0.014
        else:
            plume = geo_attr('plume')
            hv = geo_attr('hv')
            edge = smoothstep(0.04, 0.55, facing)
            vert = mix(1.0, math_('POWER', 1.0 - hv, 1.6) * smoothstep(0.0, 0.15, hv), plume)
            sc = ctl_value(ctl, 'heat_scale') * 2.2
            up = vec(0.0, 0.0, 1.0)
            n1 = noise(co * sc - up * (t * 1.8), 1.0, 2.0, 0.55, w=t * 0.7, color=True) - vec(0.5)
            n2 = noise(co * (sc * 2.7) - up * (t * 3.2), 1.0, 2.0, 0.55, w=t * 1.3 + 4.0, color=True) - vec(0.5)
            nn = n1 + n2 * (ctl_value(ctl, 'heat_noise') * 0.5)
            hx, hy, _ = sep(nn)
            disp = vec(hx, hy * 1.4, 0.0) * (edge * vert)
            k = ctl_value(ctl, 'heat_strength') * ctl_value(ctl, 'heat_enable') * 0.012
        aov = node('ShaderNodeOutputAOV', aov_name='dist')
        connect(find_in(aov, 'Color'), disp * (env * k))
        em = node('ShaderNodeEmission', ins={'Color': (0.0, 0.0, 0.0, 1.0), 'Strength': 0.0})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Surface'), out(em))
        dsl.layout(nt)
    return m


def inst_attr(name):
    return out(node('ShaderNodeAttribute', attribute_type='INSTANCER', attribute_name=name), 'Factor')


def mat_ember(hg, ctl):
    """Embers, glints, flakes and anticipation streaks. Each particle has its own brightness and
    colour offset; streaks fade from a hot head to a transparent tail and every particle cools,
    flickers and fades out instead of popping."""
    m = D.materials.new('EXP_Ember')
    m.use_nodes = True
    m.surface_render_method = 'DITHERED'
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        a = clamp(inst_attr('age'))
        tier = inst_attr('tier')
        fl = inst_attr('flick')
        br = inst_attr('bright')
        hue = inst_attr('hue')
        lz = geo_attr('lz')                  # -1 tail .. +1 head of the stretched shape
        t = time_value(ctl)
        flick = dsl.sinf(t * 37.0 + fl * 40.0) * 0.07 + dsl.sinf(t * 23.0 + fl * 17.0) * 0.05
        head = smoothstep(-1.0, 0.7, lz)
        temp = (1.0 - a) * 0.85 + 0.12 + flick + hue + head * 0.12
        col = out(dsl.group(hg, ins={'Temperature': temp}))
        rgb = node('ShaderNodeRGB', label='ember_color')
        drive_color(rgb.outputs[0], ctl, 'ember_color')
        mx = out(node('ShaderNodeMix', data_type='RGBA', ins={'Factor': 0.3, 'A': col, 'B': out(rgb)}), 'Result')
        tc = clamp(temp, 0.0, 1.2)
        em = node('ShaderNodeEmission', ins={'Color': mx, 'Strength': (tc * tc * 3.0 + 0.35) * br * ctl_value(ctl, 'emission')})
        alpha = math_('POWER', head, 1.4) * (1.0 - smoothstep(0.7, 1.0, a)) * clamp(0.75 + flick * 2.0)
        tr = node('ShaderNodeBsdfTransparent')
        mixs = node('ShaderNodeMixShader', ins={1: out(tr), 2: out(em), 'Fac': clamp(alpha)})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Surface'), out(mixs))
        dsl.layout(nt)
    return m


def mat_glow(name, hg, ctl, temp0, strength):
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        a = clamp(dsl.maxf(inst_attr('age'), geo_attr('age')))
        temp = temp0 - a * 0.55
        col = out(dsl.group(hg, ins={'Temperature': temp}))
        em = node('ShaderNodeEmission', ins={'Color': col, 'Strength': (strength * (1.0 - a * 0.6)) * ctl_value(ctl, 'emission')})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Surface'), out(em))
        dsl.layout(nt)
    return m


def mat_ground_shock(hg, ctl):
    """Thin blast ring: bright leading edge, soft trailing falloff, arcs fading at their ends."""
    m = D.materials.new('EXP_GroundShockwave')
    m.use_nodes = True
    m.surface_render_method = 'BLENDED'
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        across = geo_attr('across')
        ring = geo_attr('ring')
        brk = geo_attr('brk')
        env = geo_attr('env')
        lead = smoothstep(-1.0, 0.55, across) * (1.0 - smoothstep(0.62, 1.0, across))
        soft = dsl.expf(across * across * -2.5)
        prof = mix(lead, soft * 0.45, ring)
        ends = smoothstep(0.30, 0.46, brk)
        alpha = clamp(prof * ends * dsl.minf(env, 1.0) * 0.8)
        temp = 0.42 + prof * 0.45 * env
        col = out(dsl.group(hg, ins={'Temperature': temp}))
        em = node('ShaderNodeEmission', ins={'Color': col, 'Strength': (0.5 + prof * 2.2) * env * ctl_value(ctl, 'emission')})
        tr = node('ShaderNodeBsdfTransparent')
        add = node('ShaderNodeAddShader', ins={0: out(tr), 1: out(em)})
        mixs = node('ShaderNodeMixShader', ins={1: out(tr), 2: out(add), 'Fac': alpha})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Surface'), out(mixs))
        dsl.layout(nt)
    return m


def principled(name, color, rough, spec=0.5, metal=0.0):
    m = D.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    return m


def mat_floor():
    m = D.materials.new('Floor_Charcoal')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    with Tree(nt):
        co = out(node('ShaderNodeTexCoord'), 'Object')
        n = noise(co, 0.35, 4.0, 0.55)
        n2 = noise(co, 3.0, 3.0, 0.6)
        base = mix(0.016, 0.024, n)
        connect(find_in(b, 'Base Color'), dsl.vec(base, base * 1.01, base * 1.08))
        # rough, uneven reflections: no mirror-like pool of light under the fire
        connect(find_in(b, 'Roughness'), clamp(0.42 + (n - 0.5) * 0.3 + (n2 - 0.5) * 0.35, 0.25, 0.8))
        connect(find_in(b, 'Metallic'), 0.0)
        connect(find_in(b, 'Specular IOR Level'), 0.4)
        dsl.layout(nt)
    return m


# ---------------------------------------------------------------------------------------------- objects
MOD_MAP = {'Time': 'ex_time', 'Seed': 'ex_seed'}


def socket_id(ng, name):
    for it in ng.interface.items_tree:
        if getattr(it, 'in_out', None) == 'INPUT' and it.name == name:
            return it.identifier
    raise KeyError(name)


def effect_object(name, ng, col, ctl, mod_map, shadow=False):
    ob = D.objects.new(name, D.meshes.new(name))
    col.objects.link(ob)
    ob.parent = ctl
    ob.visible_shadow = shadow
    ob.hide_probe_sphere = True
    ob.hide_probe_volume = True
    md = ob.modifiers.new('EXP ' + name.replace('EXP_', ''), 'NODES')
    md.node_group = ng
    for it in ng.interface.items_tree:
        if getattr(it, 'in_out', None) != 'INPUT' or it.socket_type == 'NodeSocketGeometry':
            continue
        expr = mod_map.get(it.name)
        if expr is None:
            continue
        fc = getattr(md.properties.inputs, it.identifier).driver_add('value')
        d = fc.driver
        if isinstance(expr, str):
            d.type = 'AVERAGE'
            var(d, 'v', ctl, f'["{expr}"]')
        else:
            d.type = 'SCRIPTED'
            src, props = expr
            for k, p in props.items():
                var(d, k, ctl, f'["{p}"]')
            d.expression = src
    return ob


ENV_LIGHT = {  # light envelopes in effect time t (seconds); simple expressions shared with the docs
    'core': '0.25*smoothstep(0.02,0.15,t)*(1-smoothstep(0.15,0.17,t))'
            '+smoothstep(0.14,0.17,t)*(1-smoothstep(0.17,0.75,t))*1.0+0.35*smoothstep(0.3,0.5,t)*(1-smoothstep(0.5,1.5,t))',
    'fire': 'smoothstep(0.17,0.32,t)*(1-smoothstep(0.45,1.5,t))',
    'low': '0.6*smoothstep(0.15,0.2,t)*(1-smoothstep(0.25,0.9,t))',
}


def light(name, col, ctl, loc, radius, base_energy, env, shadow=True):
    ld = D.lights.new(name, 'POINT')
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ld.use_soft_falloff = True
    ld.specular_factor = 0.15
    ob = D.objects.new(name, ld)
    col.objects.link(ob)
    ob.parent = ctl
    ob.location = loc
    drive(ld, 'energy', f'{base_energy}*L*I*max(({env}),0)',
          [('t', ctl, '["ex_time"]'), ('L', ctl, '["dynamic_lights_enable"]'), ('I', ctl, '["light_intensity"]')])
    for i in range(3):
        drive(ld, 'color', 'c', [('c', ctl, f'["light_color"][{i}]')], index=i)
    return ob


DIST_LAYERS = (('Distortion_Shockwave', 'SHOCKWAVE_DISTORTION'), ('Distortion_GroundRipple', 'GROUND_RIPPLE_DISTORTION'),
               ('Distortion_Heat', 'HEAT_DISTORTION'))
BG = lin('14171C')
BG_STRENGTH = 0.6


def _layer_tree(vl, keep):
    """Exclude every collection except `keep`, its ancestors and its children."""
    def walk(lc, ancestors):
        names = [c.name for c in ancestors] + [lc.collection.name]
        inside = keep in names
        has_keep = keep in [c.name for c in lc.collection.children_recursive] or lc.collection.name == keep
        if lc.collection.name != S.collection.name and not inside and not has_keep:
            lc.exclude = True
            return
        for ch in lc.children:
            walk(ch, ancestors + [lc.collection])
    walk(vl.layer_collection, [])


def setup_layers():
    """Beauty renders the effect and showcase; each distortion view layer renders one set of
    invisible distortion meshes into the AOV 'dist'."""
    vb = S.view_layers[0]
    vb.name = 'Beauty'
    a = vb.aovs.add()
    a.name = 'fx'
    a.type = 'VALUE'
    root = vb.layer_collection
    root.children['EXPLOSION'].children['DISTORTION'].exclude = True
    root.children['VALIDATION'].exclude = True
    for name, keep in DIST_LAYERS:
        vl = S.view_layers.new(name)
        a = vl.aovs.add()
        a.name = 'dist'
        a.type = 'COLOR'
        vl.samples = 16
        _layer_tree(vl, keep)
    S.render.film_transparent = True


def compositor():
    """Beauty over the studio colour, displaced by the sum of the distortion passes except where
    flames are drawn, then a restrained fog glow."""
    ct = D.node_groups.new('EXP Compositor', 'CompositorNodeTree')
    ct.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    with Tree(ct):
        rb = node('CompositorNodeRLayers', label='Beauty')
        rb.layer = 'Beauty'
        bg = node('CompositorNodeRGB', label='Studio background')
        bg.outputs[0].default_value = (*[c * BG_STRENGTH for c in BG], 1.0)
        over = node('CompositorNodeAlphaOver', ins={'Background': out(bg), 'Foreground': out(rb, 'Image')})
        total = None
        for name, _ in DIST_LAYERS:
            r = node('CompositorNodeRLayers', label=name)
            r.layer = name
            v = out(r, 'dist')
            total = v if total is None else dsl.vmath('ADD', total, v)
        fxb = node('CompositorNodeBlur', label='Flame mask feather', ins={'Image': out(rb, 'fx'), 'Size': (5.0, 5.0)})
        fr, _, _ = sep(out(fxb))
        keep = 1.0 - clamp(fr * 1.6)
        rel = dsl.vmath('SCALE', total, scale=keep)
        rp = node('CompositorNodeRelativeToPixel', label='Height-relative to pixels')
        rp.data_type = 'VECTOR'
        for k, v in (('reference_dimension', 'Y'),):
            try:
                setattr(rp, k, v)
            except Exception as e:
                print('RelativeToPixel', k, e, [p.identifier for p in rp.bl_rna.properties])
        connect(rp.inputs[0], rel)
        connect(find_in(rp, 'Image'), out(rb, 'Image'))
        chans = []
        for i, f in enumerate((1.0, 1.045, 1.09)):
            dv = dsl.vmath('SCALE', out(rp, 0), scale=f)
            d_ = node('CompositorNodeDisplace', label=f'Displace {"RGB"[i]}', ins={'Image': out(over), 'Displacement': dv})
            chans.append(sep(out(d_))[i])
        dsp = node('ShaderNodeCombineXYZ', label='Prism recombine', ins={0: chans[0], 1: chans[1], 2: chans[2]})
        gl = node('CompositorNodeGlare', label='Glow')
        for k, v in (('Type', 'Fog Glow'), ('Quality', 'High')):
            s_ = find_in(gl, k)
            try:
                s_.default_value = v
            except Exception:
                s_.default_value = v.upper().replace(' ', '_')
        for k, v in (('Threshold', 1.2), ('Strength', 0.2), ('Size', 0.6), ('Saturation', 1.0)):
            find_in(gl, k).default_value = v
        connect(find_in(gl, 'Image'), out(dsp))
        go_ = node('NodeGroupOutput')
        connect(go_.inputs[0], out(gl, 'Image'))
        dsl.layout(ct)
    S.compositing_node_group = ct
    S.render.use_compositing = True


def validation_set(root):
    """VALIDATION: a high-contrast grid wall and floor pattern with its own camera and light, used to
    prove that the background really bends. Excluded from the showcase render."""
    VA = coll('VALIDATION', root)
    VC = {n: coll(n, VA) for n in ('DISTORTION_TEST_PATTERN', 'TEST_CAMERA', 'TEST_LIGHTING')}
    m = D.materials.new('Test_Grid_Pattern')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    with Tree(nt):
        co = out(node('ShaderNodeNewGeometry'), 'Position')
        x, y, z = sep(co)

        def lines(v, step, w):
            f = dsl.fract(v / step)
            return 1.0 - smoothstep(w * 0.4, w, dsl.minf(f, 1.0 - f))
        yz = y + z  # the wall varies in z, the floor in y
        g = dsl.maxf(lines(x, 0.5, 0.05), lines(yz, 0.5, 0.05))
        chk = dsl.fract((dsl.floor(x) + dsl.floor(yz)) * 0.5) * 2.0
        col = mix(0.02, 0.07, chk)
        val = mix(col, 0.55, g)
        em = node('ShaderNodeEmission', ins={'Color': vec(val, val, val), 'Strength': 1.0})
        o = node('ShaderNodeOutputMaterial')
        connect(find_in(o, 'Surface'), out(em))
        dsl.layout(nt)
    import bmesh
    for nm, loc, rot, size in (('Test_Pattern_Wall', (0, 7.5, 5.0), (math.radians(90), 0, 0), (24, 12)),
                               ('Test_Pattern_Floor', (0, 0, 0.003), (0, 0, 0), (24, 24))):
        ob = D.objects.new(nm, D.meshes.new(nm))
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
        bm.to_mesh(ob.data)
        bm.free()
        ob.location = loc
        ob.rotation_euler = rot
        ob.scale = (size[0], size[1], 1)
        ob.data.materials.append(m)
        VC['DISTORTION_TEST_PATTERN'].objects.link(ob)
    cam = D.objects.new('Test_Camera', D.cameras.new('Test_Camera'))
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.lens = 28
    cam.location = (0.0, -11.0, 2.6)
    cam.rotation_euler = (math.radians(86), 0, 0)
    VC['TEST_CAMERA'].objects.link(cam)
    ld = D.lights.new('Test_Light', 'AREA')
    ld.energy = 200
    ld.size = 8
    lo = D.objects.new('Test_Light', ld)
    lo.location = (0, -4, 8)
    VC['TEST_LIGHTING'].objects.link(lo)


CAM = dict(lens=31.0, az=30.0, dist=12.0, h=5.0, impact_y=0.76)


def build():
    for o in list(D.objects):
        D.objects.remove(o)
    for c in list(D.collections):
        D.collections.remove(c)
    for m in list(D.materials):
        D.materials.remove(m)
    S.name = 'Explosion'
    S.render.fps = 60
    S.frame_start = 1
    S.frame_end = 360

    root = S.collection
    EX = coll('EXPLOSION', root)
    names = ('EXPLOSION_CONTROLLER', 'CORE', 'PRIMARY_FIRE', 'SECONDARY_FIRE', 'SMOKE', 'GROUND_SMOKE',
             'RESIDUAL_SMOKE', 'DISTORTION', 'GROUND_SHOCKWAVE', 'EMBERS', 'ENERGY_FRAGMENTS', 'LIGHTING')
    C = {n: coll(n, EX) for n in names}
    C['ENERGY_ANTICIPATION'] = coll('ENERGY_ANTICIPATION', EX)
    for n in ('SHOCKWAVE_DISTORTION', 'GROUND_RIPPLE_DISTORTION', 'HEAT_DISTORTION'):
        C[n] = coll(n, C['DISTORTION'])
    SH = coll('SHOWCASE', root)
    SC = {n: coll(n, SH) for n in ('CAMERA', 'GROUND', 'ENVIRONMENT', 'SHOWCASE_LIGHTING')}

    ctl = D.objects.new('EXP_Controller', None)
    ctl.empty_display_type = 'SPHERE'
    ctl.empty_display_size = 0.4
    C['EXPLOSION_CONTROLLER'].objects.link(ctl)
    params = PARAMS + [('dynamic_lights_enable', True, None, None, 'Use the animated Blender lights'),
                       ('light_intensity', 1.0, 0.0, 10.0, 'Multiplier for the animated lights')]
    for name, dv, lo, hi, desc in params:
        ctl[name] = dv
        ui = ctl.id_properties_ui(name)
        if isinstance(dv, bool):
            ui.update(description=desc)
        else:
            ui.update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=desc)
    for k, hx in PALETTE.items():
        ctl[k] = list(lin(hx))
        ctl.id_properties_ui(k).update(subtype='COLOR', min=0.0, max=1.0, soft_min=0.0, soft_max=1.0,
                                       description='Effect palette colour (linear)')
    ctl['ex_time'] = 0.0
    ctl.id_properties_ui('ex_time').update(description='Read-only: effect time in seconds, computed by a driver')
    ctl['ex_seed'] = 3
    ctl.id_properties_ui('ex_seed').update(description='Read-only: seed for the current loop, computed by a driver')
    time_driver(ctl)
    for i in range(3):
        drive(ctl, 'scale', 's', [('s', ctl, '["overall_scale"]')], index=i)

    hg = heat_group(ctl)
    xfx.MATS.update(core=mat_fire('EXP_Core', hg, ctl, core=True), fire=mat_fire('EXP_Fire', hg, ctl), fire_vol=mat_fire_volume('EXP_FireVolume', hg, ctl),
                    smoke=mat_smoke_volume('EXP_Smoke', hg, ctl, 'smoke_color'),
                    smoke_ground=mat_smoke_volume('EXP_GroundSmoke', hg, ctl, 'ground_smoke_color', 6.0, ground=True),
                    dist_shock=mat_distortion('EXP_Distortion_Shockwave', 'shock', ctl),
                    dist_ripple=mat_distortion('EXP_Distortion_GroundRipple', 'ripple', ctl),
                    dist_heat=mat_distortion('EXP_Distortion_Heat', 'heat', ctl),
                    ground_shock=mat_ground_shock(hg, ctl), ember=mat_ember(hg, ctl),
                    fragment=mat_glow('EXP_EnergyFragment', hg, ctl, 0.95, 3.2), seed=mat_glow('EXP_AnticipationSeed', hg, ctl, 1.1, 5.0))
    G = xfx.build_all()
    G.update(xfx.build_distortion())
    G.update(xfx.build_secondary())
    for k in ('core', 'fire', 'fire2', 'smoke', 'ground', 'residual'):
        G[k].is_modifier = True

    fire_map = dict(MOD_MAP, Size=('f**0.5', {'f': 'fire_intensity'}), Life='fire_lifetime')
    smoke_map = dict(MOD_MAP, Amount='smoke_amount', Enabled='smoke_enable')
    effect_object('EXP_Core', G['core'], C['CORE'], ctl, fire_map)
    effect_object('EXP_PrimaryFire', G['fire'], C['PRIMARY_FIRE'], ctl, fire_map)
    effect_object('EXP_SecondaryFire', G['fire2'], C['SECONDARY_FIRE'], ctl, fire_map)
    effect_object('EXP_MainSmoke', G['smoke'], C['SMOKE'], ctl, smoke_map)
    effect_object('EXP_GroundSmoke', G['ground'], C['GROUND_SMOKE'], ctl, smoke_map)
    effect_object('EXP_ResidualSmoke', G['residual'], C['RESIDUAL_SMOKE'], ctl, smoke_map)
    for k in ('shock', 'ripple', 'heat', 'gshock', 'embers', 'frags', 'antic'):
        G[k].is_modifier = True
    effect_object('EXP_EnergyAnticipation', G['antic'], C['ENERGY_ANTICIPATION'], ctl,
                  dict(MOD_MAP, Enabled='anticipation_enable'))
    effect_object('EXP_GroundShockwave', G['gshock'], C['GROUND_SHOCKWAVE'], ctl,
                  dict(MOD_MAP, Scale='shockwave_scale', Intensity='shockwave_intensity', Enabled='shockwave_enable'))
    effect_object('EXP_Embers', G['embers'], C['EMBERS'], ctl,
                  dict(MOD_MAP, Amount='ember_amount', Life='ember_lifetime', Enabled='embers_enable'))
    effect_object('EXP_EnergyFragments', G['frags'], C['ENERGY_FRAGMENTS'], ctl,
                  dict(MOD_MAP, Enabled='fragments_enable'))
    dist_map = dict(MOD_MAP, Scale='distortion_scale', Noise='distortion_noise', Falloff='distortion_falloff',
                    Width='distortion_width', Enabled='distortion_enable')
    effect_object('EXP_Distortion_Shockwave', G['shock'], C['SHOCKWAVE_DISTORTION'], ctl, dist_map)
    effect_object('EXP_Distortion_GroundRipple', G['ripple'], C['GROUND_RIPPLE_DISTORTION'], ctl, dist_map)
    effect_object('EXP_Distortion_Heat', G['heat'], C['HEAT_DISTORTION'], ctl,
                  dict(fire_map, Duration='heat_duration', Enabled='heat_enable'))

    L = C['LIGHTING']
    light('EXP_Light_Core', L, ctl, (0, 0, 0.9), 0.8, 5200, ENV_LIGHT['core'])
    light('EXP_Light_Fire', L, ctl, (0, 0, 1.8), 1.2, 3600, ENV_LIGHT['fire'])
    light('EXP_Light_Ground', L, ctl, (0, 0, 0.35), 1.0, 1100, ENV_LIGHT['low'], shadow=False)

    # ------------------------------------------------------------------ showcase
    import bmesh
    fl = D.objects.new('Ground', D.meshes.new('Ground'))
    SC['GROUND'].objects.link(fl)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30)
    bm.to_mesh(fl.data)
    bm.free()
    fl.data.materials.append(mat_floor())

    gm = D.meshes.new('Grid_Lines')
    verts, faces = [], []
    w = 0.009
    for i in range(-24, 25):
        for axis in (0, 1):
            a, b = -24.0, 24.0
            base = len(verts)
            if axis == 0:
                verts += [(a, i - w, 0.0015), (b, i - w, 0.0015), (b, i + w, 0.0015), (a, i + w, 0.0015)]
            else:
                verts += [(i - w, a, 0.0016), (i + w, a, 0.0016), (i + w, b, 0.0016), (i - w, b, 0.0016)]
            faces.append((base, base + 1, base + 2, base + 3))
    gm.from_pydata(verts, [], faces)
    go = D.objects.new('Grid_Lines', gm)
    SC['GROUND'].objects.link(go)
    glm = principled('Grid_Line', (0.16, 0.165, 0.18), 0.5)
    gb = glm.node_tree.nodes['Principled BSDF']
    gb.inputs['Emission Color'].default_value = (0.30, 0.32, 0.36, 1.0)
    gb.inputs['Emission Strength'].default_value = 0.06
    gm.materials.append(glm)

    cam = D.objects.new('Camera', D.cameras.new('Camera'))
    SC['CAMERA'].objects.link(cam)
    S.camera = cam
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.sensor_height = 24.0
    cam.data.lens = CAM['lens']
    cam.data.clip_end = 200
    az = math.radians(CAM['az'])
    dist = CAM['dist']
    cam.location = (dist * math.sin(az), -dist * math.cos(az), CAM['h'])
    half = math.atan(cam.data.sensor_height / 2 / cam.data.lens)
    below = math.atan(cam.location.z / dist)
    off = math.atan((CAM['impact_y'] - 0.5) * 2 * math.tan(half))
    pitch = below - off
    tgt = Vector((0.0, 0.0, cam.location.z - dist * math.tan(pitch)))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()

    for nm, loc, rot, size, en, col in (('Studio_Top', (0, 0, 9), (0, 0, 0), 10, 2400, lin('8A93A8')),
                                         ('Studio_Rim', (-3, 9, 3.5), (math.radians(70), 0, math.radians(200)), 8, 600,
                                          lin('7F8CA8'))):
        ld = D.lights.new(nm, 'AREA')
        ld.size = size
        ld.energy = en
        ld.color = col
        ob = D.objects.new(nm, ld)
        ob.location = loc
        ob.rotation_euler = rot
        SC['SHOWCASE_LIGHTING'].objects.link(ob)

    # smoke key and rim: suns linked to the smoke collections only, so they model the clouds
    # without lifting the dark floor
    smoke_cols = [C['SMOKE'], C['GROUND_SMOKE'], C['RESIDUAL_SMOKE'], C['PRIMARY_FIRE'], C['SECONDARY_FIRE']]
    rc = D.collections.new('Smoke_Light_Receivers')
    for c in smoke_cols:
        rc.children.link(c)
    # the rim area light stands close to the floor; lighting the floor too would cut a hard-edged
    # bright patch where its emitting side crosses the ground, so it only rims the effect
    D.objects['Studio_Rim'].light_linking.receiver_collection = rc
    for nm, rot, en, col in (('Smoke_Key', (math.radians(38), 0, math.radians(-35)), 6.5, lin('F2E6D8')),
                             ('Smoke_Rim', (math.radians(-62), 0, math.radians(25)), 4.5, lin('B9C6E0'))):
        ld = D.lights.new(nm, 'SUN')
        ld.energy = en
        ld.angle = math.radians(8)
        ld.color = col
        ob = D.objects.new(nm, ld)
        ob.rotation_euler = rot
        SC['SHOWCASE_LIGHTING'].objects.link(ob)
        ob.light_linking.receiver_collection = rc

    pr = D.lightprobes.new('Reflection_Sphere', 'SPHERE')
    po = D.objects.new('Reflection_Sphere_Probe', pr)
    pr.influence_distance = 14.0
    po.location = (0, 0, 2.0)
    SC['ENVIRONMENT'].objects.link(po)

    wd = D.worlds.new('Studio') if not S.world else S.world
    S.world = wd
    wd.use_nodes = True
    bg = wd.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (*lin('14171C'), 1)
    bg.inputs['Strength'].default_value = 0.6

    S.render.engine = 'BLENDER_EEVEE'
    e = S.eevee
    e.taa_render_samples = 64
    e.taa_samples = 16
    e.use_raytracing = True
    e.ray_tracing_method = 'SCREEN'
    e.ray_tracing_options.resolution_scale = '1'
    e.ray_tracing_options.trace_max_roughness = 0.6
    e.use_shadows = True
    e.shadow_ray_count = 2
    e.shadow_step_count = 8
    e.use_fast_gi = False
    e.shadow_pool_size = '1024'
    e.volumetric_tile_size = '2'
    e.volumetric_samples = 96
    e.volumetric_sample_distribution = 0.75
    e.use_volumetric_shadows = True
    e.volumetric_shadow_samples = 24
    e.use_volume_custom_range = True
    e.volumetric_start = 5.0
    e.volumetric_end = 24.0
    e.volumetric_light_clamp = 0.0
    S.render.filepath = "//Renders/Explosion_"     # relative to the .blend, no machine paths
    S.render.resolution_x = 1080
    S.render.resolution_y = 1920
    S.render.resolution_percentage = 100
    S.view_settings.view_transform = 'Khronos PBR Neutral'
    S.view_settings.look = 'None'
    S.view_settings.exposure = 0.0
    S.render.use_motion_blur = False
    for k in dir(S.render):
        if k.startswith('use_stamp'):
            try:
                setattr(S.render, k, False)
            except (AttributeError, TypeError):
                pass
    validation_set(root)
    setup_layers()
    compositor()
    S.frame_set(40)
    return ctl


if __name__ == '__main__':
    build()
    if OUT:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True)
        print('SAVED', OUT)
