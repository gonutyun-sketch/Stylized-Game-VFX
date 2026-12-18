# SPDX-License-Identifier: GPL-3.0-or-later
# Lightning Strike - builds the complete .blend from an empty factory scene.
# Usage: blender -b --factory-startup -P build.py -- out.blend
import sys
import os
import math
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dsl
from dsl import Tree, node, out, connect, find_in, math_, clamp, mix, vec, sep, mapr, smoothstep, noise, absf, fract
import fx

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = ARGS[0] if ARGS else None
D = bpy.data
S = bpy.context.scene


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


PALETTE = {'core_color': lin('EAFBFF'), 'inner_color': lin('46E6FF'), 'outer_color': lin('2266FF'),
           'accent_color': lin('8C52FF'), 'residue_color': lin('0B1D5C')}

PARAMS = [  # name, default, min, max, description
    ('seed', 7, 0, 9999, 'Random seed for the bolt path, branches, arcs and sparks'),
    ('bolt_height', 7.0, 0.5, 60.0, 'Height of the strike origin above the impact point, in metres'),
    ('bolt_width', 1.0, 0.1, 5.0, 'Thickness multiplier for every energy tube'),
    ('effect_scale', 1.0, 0.05, 20.0, 'Uniform scale of the whole effect around the impact point'),
    ('impact_radius', 1.6, 0.1, 20.0, 'Reach of the ground discharge, shockwave and impact flash, in metres'),
    ('jag', 0.10, 0.0, 0.4, 'Zig-zag strength of the primary channel'),
    ('branch_count', 10, 0, 64, 'Number of secondary branches'),
    ('branch_length', 1.0, 0.0, 3.0, 'Length multiplier for secondary branches'),
    ('branch_intensity', 1.0, 0.0, 4.0, 'Brightness multiplier for branches and micro-branches'),
    ('micro_branches', 2.5, 0.0, 8.0, 'Micro-branches per secondary branch'),
    ('arc_density', 1.0, 0.0, 4.0, 'Density of micro arcs along the channel and at the sky origin'),
    ('emission', 1.0, 0.0, 10.0, 'Global emission multiplier'),
    ('speed', 1.0, 0.1, 5.0, 'Playback speed of the whole effect'),
    ('duration', 0.9, 0.1, 5.0, 'Length of the dissipation phase in seconds at speed 1'),
    ('start_frame', 13, -100000, 100000, 'Frame where the effect starts'),
    ('loop_period', 3.0, 0.0, 60.0, 'Restart the effect every N seconds (0 plays once)'),
    ('loop_seed_step', 1, 0, 100, 'Seed added on every loop so each strike looks different'),
    ('spark_count', 1.0, 0.0, 5.0, 'Spark count multiplier for all three tiers'),
    ('spark_speed', 1.0, 0.0, 4.0, 'Spark launch speed multiplier'),
    ('shockwave_strength', 1.0, 0.0, 4.0, 'Shockwave brightness and reach'),
    ('shockwave_enable', True, None, None, 'Show the shockwave'),
    ('ground_discharge_enable', True, None, None, 'Show ground lightning and upward discharges'),
    ('dynamic_lights_enable', True, None, None, 'Use the animated Blender lights'),
    ('light_intensity', 1.0, 0.0, 10.0, 'Multiplier for the animated lights'),
    ('profile_resolution', 6, 3, 16, 'Sides of every energy tube'),
    ('glow_shells', 2, 0, 2, 'Soft glow layers around each tube (0 to 2)'),
]


CAM = dict(lens=22.0, az=33.0, dist=11.5, h=3.2, impact_y=0.67)


def coll(name, parent):
    c = D.collections.new(name)
    parent.children.link(c)
    return c


# ---------------------------------------------------------------------------------------------- materials
def heat_group():
    ng = D.node_groups.new('LS Heat Color', 'ShaderNodeTree')
    with Tree(ng) as T:
        T.socket('Heat', 'float', default=1.0)
        T.socket('Color', 'color', io='OUTPUT')
        names = ['Residue', 'Accent', 'Outer', 'Inner', 'Core']
        keys = ['residue_color', 'accent_color', 'outer_color', 'inner_color', 'core_color']
        rgbs = []
        for nm, k in zip(names, keys):
            n = node('ShaderNodeRGB', label=nm)
            n.name = nm
            n.outputs[0].default_value = (*PALETTE[k], 1.0)
            rgbs.append(out(n))
        h = clamp(T.gi('Heat'))
        stops = (0.0, 0.16, 0.40, 0.70, 1.0)  # residue, violet accent, electric blue, cyan, white-cyan core
        c = rgbs[0]
        for i in range(1, 5):
            f = clamp((h - stops[i - 1]) / (stops[i] - stops[i - 1]))
            m = node('ShaderNodeMix', data_type='RGBA', ins={'Factor': f, 'A': c, 'B': rgbs[i]})
            c = out(m, 'Result')
        T.output('Color', c)
        dsl.layout(ng)
    return ng


def geo_attr(name):
    return out(node('ShaderNodeAttribute', attribute_name=name, attribute_type='GEOMETRY'), 'Factor')


CORE_K = float(os.environ.get('LS_CORE_K', '6.0'))


def mat_core(hg):
    m = D.materials.new('LS_Core')
    m.use_nodes = True
    m.node_tree.nodes.clear()
    m.surface_render_method = 'DITHERED'
    with Tree(m.node_tree):
        # thin white centre line, cyan towards the silhouette of the core
        lw = node('ShaderNodeLayerWeight', ins={'Blend': 0.5})
        fac = out(lw, 'Facing')
        col = out(dsl.group(hg, {'Heat': geo_attr('ls_heat') - fac * 0.45}))
        e = geo_attr('ls_e')
        em = node('ShaderNodeEmission', ins={'Color': col, 'Strength': e * CORE_K * (1.0 - fac * 0.35)})
        tr = node('ShaderNodeBsdfTransparent')
        mx = node('ShaderNodeMixShader')
        connect(mx.inputs[0], smoothstep(0.0, 0.25, e))
        connect(mx.inputs[1], out(tr))
        connect(mx.inputs[2], out(em))
        o = node('ShaderNodeOutputMaterial', ins={'Surface': out(mx)})
        dsl.layout(m.node_tree)
    return m


GLOW_MODE = os.environ.get('LS_GLOW_MODE', 'BLENDED')


def mat_glow(hg):
    """Soft energy around the core, drawn on camera-facing ribbons (no visible tube facets)."""
    m = D.materials.new('LS_Glow')
    m.use_nodes = True
    m.node_tree.nodes.clear()
    m.surface_render_method = GLOW_MODE
    m.use_backface_culling = False
    m.use_transparency_overlap = True
    with Tree(m.node_tree):
        L = geo_attr('ls_layer')
        w1 = clamp(1.0 - absf(L - 1.0))
        w2 = clamp(1.0 - absf(L - 2.0))
        w3 = clamp(1.0 - absf(L - 3.0))
        v = geo_attr('ls_v')
        sa = geo_attr('ls_s')
        tm = geo_attr('ls_t')
        shift = (noise(dsl.vec(sa * 1.7, L * 3.1, tm * 1.3), 1.0, 1.0) - 0.5) * 0.45 * (w1 + w2)
        d = absf(v * 2.0 - 1.0 - shift)
        d1 = d / 0.42
        d2 = d / 0.55
        d3 = d / 0.5
        p1 = dsl.expf(d1 * d1 * -1.0)
        p2 = dsl.expf(d2 * d2 * -1.0)
        p3 = dsl.expf(d3 * d3 * -1.0)
        b1 = 0.55 + noise(dsl.vec(sa * 5.0, tm * 5.0, 1.0), 1.0, 2.0) * 0.45
        b2 = 0.55 + noise(dsl.vec(sa * 1.3, tm * 1.5, 2.0), 1.0, 1.0) * 0.45
        b3 = 0.6 + noise(dsl.vec(sa * 2.0, tm * 1.0, 3.0), 1.0, 1.0) * 0.4
        win = 1.0 - smoothstep(0.5, 0.98, d)  # every layer fades to exactly zero before the ribbon edge
        a = (p1 * b1 * w1 * 1.0 + p2 * b2 * w2 * 0.17 + p3 * b3 * w3 * 0.16) * win
        heat = geo_attr('ls_heat') - w1 * 0.06 - w2 * 0.24 - w3 * 0.30
        col = out(dsl.group(hg, {'Heat': heat}))
        if GLOW_MODE == 'BLENDED':
            em = node('ShaderNodeEmission', ins={'Color': col, 'Strength': geo_attr('ls_e') * a * 1.3})
            tr = node('ShaderNodeBsdfTransparent')
            add = node('ShaderNodeAddShader')
            connect(add.inputs[0], out(tr))
            connect(add.inputs[1], out(em))
            sh = out(add)
        else:
            em = node('ShaderNodeEmission', ins={'Color': col, 'Strength': geo_attr('ls_e') * 1.3})
            tr = node('ShaderNodeBsdfTransparent')
            mx = node('ShaderNodeMixShader')
            connect(mx.inputs[0], clamp(a))
            connect(mx.inputs[1], out(tr))
            connect(mx.inputs[2], out(em))
            sh = out(mx)
        node('ShaderNodeOutputMaterial', ins={'Surface': sh})
        dsl.layout(m.node_tree)
    return m


def mat_shock(hg):
    """Shockwave band on the floor: sharp leading edge, torn by noise that grows as the wave expands."""
    m = D.materials.new('LS_ShockBand')
    m.use_nodes = True
    m.node_tree.nodes.clear()
    m.surface_render_method = 'BLENDED'
    m.use_backface_culling = False
    with Tree(m.node_tree):
        v = geo_attr('ls_v')
        sa = geo_attr('ls_s') * (2 * math.pi)
        tm = geo_attr('ls_t')
        p = geo_attr('ls_p')
        cx = dsl.cosf(sa)
        sy = dsl.sinf(sa)
        edge = dsl.math_('POWER', smoothstep(0.0, 0.86, v), 2.5) * (1.0 - smoothstep(0.86, 1.0, v))
        th = 0.42 + p * 0.25
        tear = smoothstep(th, th + 0.1, noise(dsl.vec(cx * 3.0, sy * 3.0, v * 0.8 + tm * 2.0), 1.5, 4.0))
        streak = 0.55 + noise(dsl.vec(cx * 16.0, sy * 16.0, tm * 3.0), 1.0, 1.0) * 0.45
        col = out(dsl.group(hg, {'Heat': 0.42 + edge * 0.3}))
        em = node('ShaderNodeEmission', ins={'Color': col, 'Strength': geo_attr('ls_e') * edge * tear * streak * 2.2})
        tr = node('ShaderNodeBsdfTransparent')
        add = node('ShaderNodeAddShader')
        connect(add.inputs[0], out(tr))
        connect(add.inputs[1], out(em))
        node('ShaderNodeOutputMaterial', ins={'Surface': out(add)})
        dsl.layout(m.node_tree)
    return m


def mat_flash(hg):
    m = D.materials.new('LS_ImpactFlash')
    m.use_nodes = True
    m.node_tree.nodes.clear()
    m.surface_render_method = 'BLENDED'
    with Tree(m.node_tree):
        uv = out(node('ShaderNodeAttribute', attribute_name='ls_uv', attribute_type='GEOMETRY'), 'Vector')
        tm = geo_attr('ls_time')
        ux, uy, _ = sep(uv)
        rr = dsl.vmath('LENGTH', uv)
        # jagged star outline instead of a round plate
        nx = ux / dsl.maxf(rr, 0.001)
        ny = uy / dsl.maxf(rr, 0.001)
        spoke = noise(dsl.vec(nx * 2.5, ny * 2.5, tm * 3.0), 1.0, 3.0, 0.6)
        r = clamp(rr / (0.25 + smoothstep(0.35, 0.75, spoke) * 0.75))
        vor = node('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', voronoi_dimensions='4D',
                   ins={'Vector': uv, 'W': tm * 4.0, 'Scale': 5.0})
        crack = 1.0 - smoothstep(0.0, 0.06, out(vor, 'Distance'))
        fall = math_('POWER', 1.0 - r, 3.0)
        core = math_('POWER', 1.0 - r, 8.0)
        col = out(dsl.group(hg, {'Heat': 0.62 + (1.0 - r) * 0.38}))
        st = geo_attr('ls_e') * (fall * (crack * 1.0 + 0.05) + core * 0.6) * 1.0
        em = node('ShaderNodeEmission', ins={'Color': col, 'Strength': st})
        tr = node('ShaderNodeBsdfTransparent')
        add = node('ShaderNodeAddShader')
        connect(add.inputs[0], out(tr))
        connect(add.inputs[1], out(em))
        node('ShaderNodeOutputMaterial', ins={'Surface': out(add)})
        dsl.layout(m.node_tree)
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


ROUGH = float(os.environ.get('LS_ROUGH', '0.05'))


def mat_floor():
    m = D.materials.new('Floor_Charcoal')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    with Tree(nt):
        co = out(node('ShaderNodeTexCoord'), 'Object')
        n = noise(co, 0.35, 4.0, 0.55)
        n2 = noise(co, 6.0, 2.0, 0.5)
        base = mix(0.0042, 0.0075, n)
        connect(find_in(b, 'Base Color'), dsl.vec(base, base * 1.03, base * 1.12))
        connect(find_in(b, 'Roughness'), ROUGH + n * 0.04 + n2 * 0.015)
        connect(find_in(b, 'Specular IOR Level'), 0.5)
        dsl.layout(nt)
    return m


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


def time_driver(ctl):
    raw = '(frame-st)*sp/(fps/fb)'
    loop = f'({raw}-(P>0)*floor(({raw})/max(P,0.001))*P)'
    expr = f'min({loop},1.6)+max({loop}-1.6,0)*0.9/max(dur,0.05)'
    fc = ctl.driver_add('["ls_time"]')
    d = fc.driver
    d.type = 'SCRIPTED'
    for n, p in (('st', '["start_frame"]'), ('sp', '["speed"]'), ('P', '["loop_period"]'), ('dur', '["duration"]')):
        var(d, n, ctl, p)
    for n, p in (('fps', 'render.fps'), ('fb', 'render.fps_base')):
        v = d.variables.new()
        v.name = n
        v.type = 'CONTEXT_PROP'
        v.targets[0].context_property = 'ACTIVE_SCENE'
        v.targets[0].data_path = p
    d.expression = expr
    assert d.is_simple_expression, expr
    fc = ctl.driver_add('["ls_seed"]')
    d = fc.driver
    d.type = 'SCRIPTED'
    for n, p in (('st', '["start_frame"]'), ('sp', '["speed"]'), ('P', '["loop_period"]'),
                 ('sd', '["seed"]'), ('step', '["loop_seed_step"]')):
        var(d, n, ctl, p)
    for n, p in (('fps', 'render.fps'), ('fb', 'render.fps_base')):
        v = d.variables.new()
        v.name = n
        v.type = 'CONTEXT_PROP'
        v.targets[0].context_property = 'ACTIVE_SCENE'
        v.targets[0].data_path = p
    d.expression = f'sd+(P>0)*floor(({raw})/max(P,0.001))*step'
    assert d.is_simple_expression


def socket_id(ng, name):
    for it in ng.interface.items_tree:
        if getattr(it, 'in_out', None) == 'INPUT' and it.name == name:
            return it.identifier
    raise KeyError(name)


MOD_MAP = {  # GN input name -> controller property (or expression with c[...] variables)
    'Time': 'ls_time', 'Seed': 'ls_seed', 'Emission': 'emission', 'Width': 'bolt_width',
    'Profile Resolution': 'profile_resolution', 'Glow Shells': 'glow_shells', 'Height': 'bolt_height',
    'Jag': 'jag', 'Branch Count': 'branch_count', 'Branch Length': 'branch_length',
    'Branch Intensity': 'branch_intensity', 'Micro Branches': 'micro_branches', 'Arc Density': 'arc_density',
    'Impact Radius': 'impact_radius', 'Strength': 'shockwave_strength', 'Spark Count': 'spark_count',
    'Spark Speed': 'spark_speed',
}


def effect_object(name, ng, col, ctl, enabled_prop=None):
    me = D.meshes.new(name)
    ob = D.objects.new(name, me)
    col.objects.link(ob)
    ob.parent = ctl
    ob.visible_shadow = False
    ob.hide_probe_sphere = True  # the coarse sphere probe would turn sparks into soft floor blobs
    ob.hide_probe_volume = True
    md = ob.modifiers.new('LS ' + name.replace('LS_', ''), 'NODES')
    md.node_group = ng
    for it in ng.interface.items_tree:
        if getattr(it, 'in_out', None) != 'INPUT' or it.socket_type == 'NodeSocketGeometry':
            continue
        prop = MOD_MAP.get(it.name)
        if it.name == 'Enabled':
            prop = enabled_prop
        if prop is None:
            continue
        fc = getattr(md.properties.inputs, it.identifier).driver_add('value')
        d = fc.driver
        d.type = 'AVERAGE'
        var(d, 'v', ctl, f'["{prop}"]')
    return ob


ENV = fx.ENV


def terms(e):
    out_, depth, cur_ = [], 0, ''
    for ch in e:
        depth += ch == '('
        depth -= ch == ')'
        if ch == '+' and depth == 0:
            out_.append(cur_)
            cur_ = ''
        else:
            cur_ += ch
    return out_ + [cur_]


def chunks(ts, limit=230):
    res, cur_ = [], ''
    for t in ts:
        if cur_ and len(cur_) + len(t) + 1 > limit:
            res.append(cur_)
            cur_ = ''
        cur_ = t if not cur_ else cur_ + '+' + t
    return res + [cur_]


def light(name, col, ctl, loc, radius, base_energy, env_terms, color_key, shadow=True, z_expr=None, xyz=None):
    ld = D.lights.new(name, 'POINT')
    ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ld.use_soft_falloff = True
    ld.specular_factor = 0.0  # the floor reflects the effect itself, not light-shaped blobs
    ob = D.objects.new(name, ld)
    col.objects.link(ob)
    ob.parent = ctl
    ob.location = loc
    parts = chunks(env_terms)
    names = []
    for i, p in enumerate(parts):
        k = f'ls_env{i}'
        ob[k] = 0.0
        ob.id_properties_ui(k).update(description='Read-only: envelope part computed by a driver')
        drive(ob, f'["{k}"]', p, [('t', ctl, '["ls_time"]')])
        names.append((f'a{i}', ob, f'["{k}"]'))
    vars_ = [('E', ctl, '["emission"]'), ('L', ctl, '["dynamic_lights_enable"]'),
             ('I', ctl, '["light_intensity"]'), ('S', ctl, '["effect_scale"]')] + names
    extra = ''
    if 'Ground' in name:
        vars_.append(('G', ctl, '["ground_discharge_enable"]'))
        extra = '*G'
    total = '+'.join(n for n, _, _ in names)
    drive(ld, 'energy', f'{base_energy}*L*I*E*S*S{extra}*max({total},0)', vars_)
    for i in range(3):
        drive(ld, 'color', 'c', [('c', ctl, f'["{color_key}"][{i}]')], index=i)
    pv = [('t', ctl, '["ls_time"]'), ('H', ctl, '["bolt_height"]'), ('sd', ctl, '["ls_seed"]'),
          ('IR', ctl, '["impact_radius"]')]
    if z_expr:
        drive(ob, 'location', z_expr, pv, index=2)
    if xyz:
        for i, ex in enumerate(xyz):
            if ex is not None:
                drive(ob, 'location', ex, pv, index=i)
    return ob


def arm_xyz(a, k=13):
    phi = f'({a * 2 * math.pi / k:.4f}+0.5*sin({a * 2.3:.2f}+sd*1.7)+sd*0.37)'
    R = f'IR*(1.6+0.2*sin({a * 3.1:.2f}+sd*0.9))'
    fr = f'pow(clamp((t-0.603-(1+sin({a * 5.7:.2f}+sd))*0.012)/0.12,0,1),0.75)'
    return (f'cos{phi}*{R}*0.55*{fr}', f'sin{phi}*{R}*0.55*{fr}', None)


def bolt_xyz(u):
    return (f'sin(sd*1.37+0.5)*0.1*H*{1 - u:.2f}', f'sin(sd*2.11+1.3)*0.1*H*{1 - u:.2f}', f'H*{1 - u:.2f}')


# ---------------------------------------------------------------------------------------------- scene
def build():
    for o in list(D.objects):
        D.objects.remove(o)
    for c in list(D.collections):
        D.collections.remove(c)
    for m in list(D.materials):
        D.materials.remove(m)
    S.name = 'LightningStrike'
    S.render.fps = 60
    S.frame_start = 1
    S.frame_end = 360

    root = S.collection
    LS = coll('LIGHTNING_STRIKE', root)
    C = {n: coll(n, LS) for n in ('CONTROLLER', 'PRIMARY_LIGHTNING', 'SECONDARY_BRANCHES', 'MICRO_ARCS',
                                  'IMPACT_CORE', 'GROUND_DISCHARGE', 'SHOCKWAVE', 'SPARKS', 'RESIDUAL_ENERGY',
                                  'OPTIONAL_LIGHTS')}
    SH = coll('SHOWCASE', root)
    SC = {n: coll(n, SH) for n in ('FLOOR', 'GRID', 'CAMERA', 'STUDIO_LIGHTS', 'REFLECTION_SETUP', 'TEST_OBJECTS')}

    # controller
    ctl = D.objects.new('LS_Controller', None)
    ctl.empty_display_type = 'SPHERE'
    ctl.empty_display_size = 0.35
    C['CONTROLLER'].objects.link(ctl)
    for name, dv, lo, hi, desc in PARAMS:
        ctl[name] = dv
        ui = ctl.id_properties_ui(name)
        if isinstance(dv, bool):
            ui.update(description=desc)
        elif isinstance(dv, int):
            ui.update(min=lo, max=hi, soft_min=lo, soft_max=hi, description=desc)
        else:
            ui.update(min=lo, max=hi, soft_min=lo, soft_max=min(hi, lo + (hi - lo)), description=desc)
    for k, v in PALETTE.items():
        ctl[k] = list(v)
        ctl.id_properties_ui(k).update(subtype='COLOR', min=0.0, max=1.0, soft_min=0.0, soft_max=1.0,
                                       description='Effect palette colour (linear)')
    ctl['ls_time'] = 0.0
    ctl.id_properties_ui('ls_time').update(description='Read-only: effect time computed by a driver')
    ctl['ls_seed'] = 7
    ctl.id_properties_ui('ls_seed').update(description='Read-only: seed for the current loop, computed by a driver')
    time_driver(ctl)
    for i in range(3):
        drive(ctl, 'scale', 's', [('s', ctl, '["effect_scale"]')], index=i)

    # materials and node groups
    hg = heat_group()
    for i, k in enumerate(['residue_color', 'accent_color', 'outer_color', 'inner_color', 'core_color']):
        nm = ['Residue', 'Accent', 'Outer', 'Inner', 'Core'][i]
        sock = hg.nodes[nm].outputs[0]
        for ch in range(3):
            fc = sock.driver_add('default_value', ch)
            d = fc.driver
            d.type = 'AVERAGE'
            var(d, 'v', ctl, f'["{k}"][{ch}]')
    fx.MATS.update(core=mat_core(hg), glow=mat_glow(hg), flash=mat_flash(hg), shock=mat_shock(hg))
    G = fx.build_all()
    for ng in G.values():
        ng.is_modifier = True

    effect_object('LS_PrimaryLightning', G['primary'], C['PRIMARY_LIGHTNING'], ctl)
    effect_object('LS_SecondaryBranches', G['branches'], C['SECONDARY_BRANCHES'], ctl)
    effect_object('LS_MicroArcs', G['arcs'], C['MICRO_ARCS'], ctl)
    effect_object('LS_SkyCrackle', G['sky'], C['MICRO_ARCS'], ctl)
    effect_object('LS_ImpactCore', G['impact'], C['IMPACT_CORE'], ctl)
    effect_object('LS_GroundDischarge', G['ground'], C['GROUND_DISCHARGE'], ctl, 'ground_discharge_enable')
    effect_object('LS_Shockwave', G['shock'], C['SHOCKWAVE'], ctl, 'shockwave_enable')
    effect_object('LS_Sparks', G['sparks'], C['SPARKS'], ctl)
    effect_object('LS_ResidualEnergy', G['residual'], C['RESIDUAL_ENERGY'], ctl)

    L = C['OPTIONAL_LIGHTS']
    light('LS_Light_Sky', L, ctl, (0, 0, 7.3), 0.8, 380, terms(ENV['sky']) + ['0.4*' + x for x in terms(ENV['main'])],
          'outer_color', False, z_expr='H+0.3')
    light('LS_Light_Bolt_Upper', L, ctl, (0, 0, 5.0), 0.35, 600,
          ['0.8*smoothstep(0.44,0.50,t)*(1-smoothstep(0.60,0.75,t))'] + ['0.5*' + x for x in terms(ENV['main'])],
          'inner_color', True, xyz=bolt_xyz(0.3))
    light('LS_Light_Bolt_Lower', L, ctl, (0, 0, 1.8), 0.3, 650,
          ['0.6*' + x for x in terms(ENV['focus'])] + ['0.8*' + x for x in terms(ENV['main'])],
          'inner_color', True, xyz=bolt_xyz(0.75))
    light('LS_Light_Impact', L, ctl, (0, 0, 1.2), 0.5, 1100, terms(ENV['impact']) + ['0.3*' + x for x in terms(ENV['focus'])],
          'inner_color', True)
    for i, a in enumerate((0, 4, 8)):
        light('LS_Light_Ground_' + 'ABC'[i], L, ctl, (0, 0, 1.0), 0.8, 170, terms(ENV['ground']), 'inner_color', True,
              xyz=arm_xyz(a))
    light('LS_Light_Residue', L, ctl, (0, 0, 0.7), 0.6, 18, terms(ENV['residue']), 'accent_color', False)

    # ------------------------------------------------------------------ showcase
    fl = D.objects.new('Floor', D.meshes.new('Floor'))
    SC['FLOOR'].objects.link(fl)
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30)
    bm.to_mesh(fl.data)
    bm.free()
    fl.data.materials.append(mat_floor())

    gm = D.meshes.new('Grid_Lines')
    verts, faces = [], []
    w = 0.008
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
    SC['GRID'].objects.link(go)
    gm.materials.append(principled('Grid_Line', (0.022, 0.025, 0.032), 0.26))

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
    # aim so the impact point sits at CAM['impact_y'] of the frame height, measured from the top
    half = math.atan(cam.data.sensor_height / 2 / cam.data.lens)
    below = math.atan(cam.location.z / dist)
    off = math.atan((CAM['impact_y'] - 0.5) * 2 * math.tan(half))
    pitch = below - off
    tgt = Vector((0.0, 0.0, cam.location.z - dist * math.tan(pitch)))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()

    for nm, loc, rot, size, en, col in (('Studio_Top', (0, 0, 9), (0, 0, 0), 10, 35, lin('6E86C8')),
                                         ('Studio_Rim', (-3, 9, 3.5), (math.radians(70), 0, math.radians(200)), 8, 25,
                                          lin('5A6FB8'))):
        ld = D.lights.new(nm, 'AREA')
        ld.size = size
        ld.energy = en
        ld.color = col
        ob = D.objects.new(nm, ld)
        ob.location = loc
        ob.rotation_euler = rot
        SC['STUDIO_LIGHTS'].objects.link(ob)

    # Reflections come from EEVEE screen-space ray tracing (see render settings). A sphere probe
    # supplies the fallback for rays that leave the screen. A planar probe was tested and removed:
    # it hid the thin emissive bolt from the floor reflection.
    pr = D.lightprobes.new('Reflection_Sphere', 'SPHERE')
    po = D.objects.new('Reflection_Sphere_Probe', pr)
    pr.influence_distance = 12.0
    po.location = (0, 0, 2.0)
    SC['REFLECTION_SETUP'].objects.link(po)

    stone = principled('Test_Stone', (0.035, 0.037, 0.042), 0.42)
    gloss = principled('Test_Satin', (0.05, 0.052, 0.058), 0.28, 0.6, 0.4)
    for nm, loc, dims, mat in (('Test_Block_A', (2.6, 2.4, 0.45), (1.0, 1.0, 0.9), stone),
                               ('Test_Block_B', (-3.0, 1.2, 0.3), (1.3, 0.8, 0.6), stone),
                               ('Test_Pillar', (-1.6, 4.2, 1.2), (0.6, 0.6, 2.4), stone)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        o = bpy.context.active_object
        o.name = nm
        o.data.name = nm
        o.scale = dims
        bev = o.modifiers.new('Bevel', 'BEVEL')
        bev.width = 0.04
        bev.segments = 2
        o.data.materials.append(mat)
        for c in o.users_collection:
            c.objects.unlink(o)
        SC['TEST_OBJECTS'].objects.link(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(2.3, -1.4, 0.45), segments=48, ring_count=24)
    o = bpy.context.active_object
    o.name = o.data.name = 'Test_Sphere'
    bpy.ops.object.shade_smooth()
    o.data.materials.append(gloss)
    for c in o.users_collection:
        c.objects.unlink(o)
    SC['TEST_OBJECTS'].objects.link(o)

    for o in SC['TEST_OBJECTS'].objects:
        o.hide_render = True
    SC['TEST_OBJECTS'].hide_render = True
    bpy.context.view_layer.layer_collection.children['SHOWCASE'].children['TEST_OBJECTS'].exclude = True

    # world
    wd = D.worlds.new('Night') if not S.world else S.world
    S.world = wd
    wd.use_nodes = True
    bg = wd.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (*lin('0A0E1A'), 1)
    bg.inputs['Strength'].default_value = 0.35

    # render
    S.render.engine = 'BLENDER_EEVEE'
    e = S.eevee
    e.taa_render_samples = 64
    e.taa_samples = 16
    e.use_raytracing = True
    e.ray_tracing_method = 'SCREEN'
    e.ray_tracing_options.resolution_scale = '1'
    e.ray_tracing_options.trace_max_roughness = 0.6
    e.ray_tracing_options.screen_trace_quality = 1.0
    e.ray_tracing_options.screen_trace_thickness = float(os.environ.get('LS_THICK', '0.4'))
    e.use_shadows = True
    e.shadow_ray_count = 2
    e.shadow_step_count = 8
    e.use_fast_gi = False
    e.shadow_pool_size = '1024'
    S.render.resolution_x = 1080
    S.render.resolution_y = 1920
    S.render.resolution_percentage = 100
    # Khronos PBR Neutral keeps the cyan / electric-blue layers saturated instead of bleaching them to white
    S.view_settings.view_transform = os.environ.get('LS_VIEW', 'Khronos PBR Neutral')
    S.view_settings.look = 'None'
    S.view_settings.exposure = float(os.environ.get('LS_EXPO', '-0.3'))
    S.render.use_motion_blur = False
    # no render metadata: it would write the .blend path and dates into every image
    for k in dir(S.render):
        if k.startswith('use_stamp'):
            try:
                setattr(S.render, k, False)
            except (AttributeError, TypeError):
                pass

    # compositor: restrained fog glow
    ct = D.node_groups.new('LS Compositor', 'CompositorNodeTree')
    ct.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    with Tree(ct):
        rl = node('CompositorNodeRLayers')
        gl = node('CompositorNodeGlare')
        for k, v in (('Type', 'Fog Glow'), ('Quality', 'High')):
            s = find_in(gl, k)
            try:
                s.default_value = v
            except Exception:
                s.default_value = v.upper().replace(' ', '_')
        for k, v in (('Threshold', 1.2), ('Strength', 0.35), ('Size', 0.55), ('Saturation', 1.0)):
            find_in(gl, k).default_value = v
        connect(find_in(gl, 'Image'), out(rl, 'Image'))
        go_ = node('NodeGroupOutput')
        connect(go_.inputs[0], out(gl, 'Image'))
        dsl.layout(ct)
    S.compositing_node_group = ct
    S.render.use_compositing = True

    # presets text block
    txt = D.texts.new('LS_Presets.py')
    txt.from_string(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'presets.py')).read())
    S.frame_set(49)
    return ctl


if __name__ == '__main__':
    build()
    if OUT:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True)
        print('SAVED', OUT)
