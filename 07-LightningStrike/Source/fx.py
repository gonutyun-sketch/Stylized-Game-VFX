# SPDX-License-Identifier: GPL-3.0-or-later
# Lightning Strike V2 - Geometry Nodes groups for every part of the effect.
import math
import bpy
from dsl import (Tree, V, node, out, group, connect, find_in, math_, vmath, vec, sep, floor, fract, absf,
                 sinf, cosf, expf, maxf, minf, clamp, lt, gt, mix, mapr, smoothstep, rnd, noise, position,
                 index, spline_factor, spline_len, tangent, curve_index, attr, store, join, switch, expr, layout)

TAU = 2 * math.pi
K_ARMS = 13  # ground discharge arms; arms 0, 3 and 6 are the long "major" arms that carry the ground lights

# Normalised effect time t (seconds at Speed 1; the dissipation tail is rescaled by Duration).
# Every envelope is written once and used both by Geometry Nodes and by the light drivers.
ENV = {
    'front': "pow(clamp((t-0.40)/0.19,0,1),1.5)",
    'streamer': "0.13*smoothstep(0.47,0.585,t)",
    'focus': "smoothstep(0.50,0.595,t)*(1-smoothstep(0.60,0.62,t))",
    'main': ("0.40*smoothstep(0.40,0.43,t)*(1-smoothstep(0.62,0.80,t))"
             "+1.7*smoothstep(0.588,0.602,t)*exp(-max(t-0.63,0)*4.5)"
             "+0.35*smoothstep(0.69,0.71,t)*exp(-max(t-0.72,0)*9.0)"
             "+1.0*smoothstep(1.215,1.245,t)*exp(-max(t-1.27,0)*5.5)"
             "+0.15*smoothstep(1.30,1.45,t)*(1-smoothstep(1.70,2.40,t))"),
    'impact': ("2.0*smoothstep(0.590,0.602,t)*exp(-max(t-0.612,0)*7.0)"
               "+0.7*smoothstep(1.22,1.25,t)*exp(-max(t-1.27,0)*7.0)"),
    'precharge': ("smoothstep(0.08,0.45,t)*(1-smoothstep(0.59,0.61,t))"
                  "+0.8*smoothstep(0.52,0.595,t)*(1-smoothstep(0.60,0.615,t))"),
    'ground': ("1.5*smoothstep(0.603,0.65,t)*exp(-max(t-0.68,0)*2.4)*(1-smoothstep(1.08,1.30,t))"
               "+0.55*smoothstep(1.23,1.27,t)*exp(-max(t-1.30,0)*5.0)"),
    'upward': ("smoothstep(0.66,0.72,t)*(1-smoothstep(1.10,1.30,t))"
               "+0.5*smoothstep(1.24,1.28,t)*(1-smoothstep(1.40,1.55,t))"),
    'shock': "smoothstep(0.622,0.64,t)*(1-smoothstep(0.80,0.98,t))",
    'arcs': ("(0.35*smoothstep(0.42,0.50,t)+0.9*smoothstep(0.59,0.62,t)*(1-smoothstep(1.00,1.60,t))"
             "+0.6*smoothstep(1.22,1.26,t)*(1-smoothstep(1.40,1.90,t)))*(1-smoothstep(1.60,2.20,t))"),
    'sky': ("smoothstep(0.02,0.35,t)*(1-smoothstep(0.62,1.00,t))"
            "+0.4*smoothstep(1.20,1.25,t)*(1-smoothstep(1.30,1.60,t))"),
    'residue': "smoothstep(1.00,1.45,t)*(1-smoothstep(1.85,2.45,t))",
}

MATS = {}   # filled by build.py: core, glow, flash, shock
GROUPS = {}


def env(name, t):
    return expr(ENV[name], {'t': t})


def new_group(name):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.is_modifier = False
    GROUPS[name] = ng
    return ng


def finish(T):
    layout(T.ng)


# ---- deterministic, float-safe pseudo random shared with the light drivers --------------------------
def arm_phi(a, sd):
    return a * (TAU / K_ARMS) + sinf(a * 2.3 + sd * 1.7) * 0.5 + sd * 0.37


def arm_major(a):
    return lt(absf(a - floor(a / 4.0 + 0.5) * 4.0), 0.5) * lt(a, 8.5)


def arm_len(a, sd, IR):
    major = arm_major(a)
    return IR * mix(0.85 + sinf(a * 1.9 + sd * 2.3) * 0.3, 1.6 + sinf(a * 3.1 + sd * 0.9) * 0.2, major)


def arm_delay(a, sd):
    return (1.0 + sinf(a * 5.7 + sd)) * 0.012


def arm_dur(a, sd):
    return mix(0.07 + (1.0 + sinf(a * 4.1 + sd)) * 0.03, 0.12, arm_major(a))


def arm_front(a, sd, t):
    return math_('POWER', clamp((t - 0.603 - arm_delay(a, sd)) / arm_dur(a, sd)), 0.75)


# ---------------------------------------------------------------------------------------------
def build_jag():
    ng = new_group('LS Jag')
    with Tree(ng) as T:
        T.socket('Curve', 'geo')
        T.socket('Seed', 'int', default=0)
        T.socket('Amplitude', 'float', default=0.1, desc='Lateral offset as a fraction of curve length')
        T.socket('Pin End', 'float', default=1.0, lo=0, hi=1, desc='1 pins both ends, 0 frees the tip')
        T.socket('Vertical', 'float', default=1.0, lo=0, hi=1, desc='Weight of the second lateral axis')
        T.socket('Time', 'float', default=0.0)
        T.socket('Crawl', 'float', default=0.0, desc='Slow time-continuous wander in metres')
        T.socket('Curve', 'geo', io='OUTPUT')
        u = spline_factor()
        L = spline_len()
        cid = curve_index()
        tn = tangent()
        tz = absf(sep(tn)[2])
        ref = mix(vec(0.0, 0.0, 1.0), vec(1.0, 0.0, 0.0), gt(tz, 0.9))
        b1 = vmath('NORMALIZE', vmath('CROSS_PRODUCT', tn, ref))
        b2 = vmath('CROSS_PRODUCT', tn, b1)
        seed = T.gi('Seed')
        off = None
        # four non-harmonic octaves with shifted cell borders, random per-cell strength and kink position:
        # big irregular bends, medium sharp turns, small jitter; no two cells bend alike
        for k, (n, a) in enumerate(((3.3, 1.0), (8.7, 0.45), (21.0, 0.2), (55.0, 0.07))):
            sd = seed * 7.0 + float(k * 131 + 3)
            c = u * n + rnd(0.0, 1.0, cid * 31.0 + k, sd + 50.0)
            i0 = floor(c)
            f = c - i0
            id0 = cid * 1009.0 + i0
            f = math_('POWER', f, rnd(0.5, 2.2, id0, sd + 9.0))
            r0 = rnd((-1, -1, -1), (1, 1, 1), id0, sd, 'FLOAT_VECTOR') * rnd(0.2, 1.4, id0, sd + 17.0)
            r1 = rnd((-1, -1, -1), (1, 1, 1), id0 + 1.0, sd, 'FLOAT_VECTOR') * rnd(0.2, 1.4, id0 + 1.0, sd + 17.0)
            o = (r0 + (r1 - r0) * f) * a
            off = o if off is None else off + o
        ox, oy, oz = sep(off)
        d = b1 * ox + b2 * (oy * T.gi('Vertical')) + tn * (oz * 0.3)
        both = math_('POWER', clamp(u * (1.0 - u) * 4.0), 0.45)
        start = math_('POWER', u, 0.65)
        e = mix(start, both, T.gi('Pin End'))
        crawl = (noise(position() * 1.3, 1.0, 0.0, w=T.gi('Time') * 1.7, color=True) - vec(0.5)) * (T.gi('Crawl') * e)
        disp = d * (T.gi('Amplitude') * L * e * 0.8) + crawl
        g = out(node('GeometryNodeSetPosition', ins={'Geometry': T.gi('Curve'), 'Offset': disp}))
        T.output('Curve', g)
        finish(T)
    return ng


def ribbon(crv, normal, width, layer, mat):
    c = out(node('GeometryNodeSetCurveNormal', ins={'Curve': crv, 'Mode': 'Free', 'Normal': normal}))
    pl = node('GeometryNodeCurvePrimitiveLine', ins={'Start': (-1.0, 0.0, 0.0), 'End': (1.0, 0.0, 0.0)})
    prof = store(out(pl), 'ls_v', spline_factor())
    m = out(node('GeometryNodeCurveToMesh', ins={'Curve': c, 'Profile Curve': prof, 'Scale': width}))
    m = store(m, 'ls_layer', float(layer))
    return out(node('GeometryNodeSetMaterial', ins={'Geometry': m, 'Material': MATS[mat]}))


def build_energy():
    """Hot core tube + camera-facing soft ribbons (+ optional flat floor glow)."""
    ng = new_group('LS Energy')
    with Tree(ng) as T:
        T.socket('Curve', 'geo')
        T.socket('Width', 'float', default=1.0, lo=0)
        T.socket('Resolution', 'int', default=6, lo=3, hi=16)
        T.socket('Glow Layers', 'int', default=2, lo=0, hi=2, desc='Camera-facing glow ribbons around the core')
        T.socket('Glow Size', 'float', default=1.0, lo=0)
        T.socket('Floor Glow', 'float', default=0.0, lo=0, desc='Width of light spilled on the floor (ground currents)')
        T.socket('Time', 'float', default=0.0)
        T.socket('Mesh', 'geo', io='OUTPUT')
        crv = T.gi('Curve')
        crv = store(crv, 'ls_s', spline_factor() * spline_len() + curve_index() * 7.31)
        crv = out(node('GeometryNodeSetCurveRadius', ins={'Curve': crv, 'Radius': 1.0}))
        prof = out(node('GeometryNodeCurvePrimitiveCircle', ins={'Resolution': T.gi('Resolution'), 'Radius': 1.0}), 'Curve')
        r = attr('ls_r') * T.gi('Width')
        core = out(node('GeometryNodeCurveToMesh', ins={'Curve': crv, 'Profile Curve': prof, 'Scale': r}))
        core = store(core, 'ls_layer', 0.0)
        core = out(node('GeometryNodeSetMaterial', ins={'Geometry': core, 'Material': MATS['core']}))
        cam = out(node('GeometryNodeObjectInfo', transform_space='RELATIVE',
                       ins={'Object': out(node('GeometryNodeInputActiveCamera'))}), 'Location')
        view = vmath('NORMALIZE', cam - position())
        side = vmath('NORMALIZE', vmath('CROSS_PRODUCT', tangent(), view))
        gs = T.gi('Glow Size')
        r1 = ribbon(crv, side, minf(r * 3.2, 0.07) * gs, 1, 'glow')
        r2 = ribbon(crv, side, minf(r * 7.0, 0.16) * gs, 2, 'glow')
        flat = vmath('NORMALIZE', vmath('CROSS_PRODUCT', tangent(), vec(0.0, 0.0, 1.0)))
        x, y, z = sep(position())
        fcrv = out(node('GeometryNodeSetPosition', ins={'Geometry': crv, 'Position': vec(x, y, 0.004)}))
        r3 = ribbon(fcrv, flat, r * T.gi('Floor Glow') * 12.0, 3, 'glow')
        g = join(core,
                 switch(gt(T.gi('Glow Layers'), 0.5), None, r1),
                 switch(gt(T.gi('Glow Layers'), 1.5), None, r2),
                 switch(gt(T.gi('Floor Glow'), 0.001), None, r3))
        g = store(g, 'ls_t', T.gi('Time'))
        g = out(node('GeometryNodeSetShadeSmooth', ins={'Geometry': g, 'Shade Smooth': True}))
        T.output('Mesh', g)
        finish(T)
    return ng


def build_path():
    ng = new_group('LS Bolt Path')
    with Tree(ng) as T:
        T.socket('Seed', 'int', default=0)
        T.socket('Height', 'float', default=7.0, lo=0.1)
        T.socket('Jag', 'float', default=0.10, lo=0)
        T.socket('Lean', 'float', default=0.10, lo=0)
        T.socket('Time', 'float', default=0.0)
        T.socket('Crawl', 'float', default=0.03)
        T.socket('Resolution', 'int', default=128, lo=16)
        T.socket('Curve', 'geo', io='OUTPUT')
        H = T.gi('Height')
        seed = T.gi('Seed')
        # single values (Random Value would turn the endpoints into a field); same formula in the light drivers
        lx = sinf(seed * 1.37 + 0.5)
        ly = sinf(seed * 2.11 + 1.3)
        top = vec(lx * T.gi('Lean') * H, ly * T.gi('Lean') * H, H)
        line = node('GeometryNodeCurvePrimitiveLine', ins={'Start': top, 'End': (0.0, 0.0, 0.0)})
        res = out(node('GeometryNodeResampleCurve', ins={'Curve': out(line), 'Count': T.gi('Resolution')}))
        res = store(res, 'ls_u', spline_factor())
        j = group(GROUPS['LS Jag'], {'Curve': res, 'Seed': seed, 'Amplitude': T.gi('Jag'), 'Pin End': 1.0,
                                     'Vertical': 1.0, 'Time': T.gi('Time'), 'Crawl': T.gi('Crawl')})
        T.output('Curve', out(j))
        finish(T)
    return ng


def common_inputs(T, extra=()):
    T.socket('Time', 'float', default=0.6, desc='Effect time in seconds (driven by the controller)')
    T.socket('Seed', 'int', default=0)
    T.socket('Emission', 'float', default=1.0, lo=0)
    T.socket('Width', 'float', default=1.0, lo=0)
    T.socket('Profile Resolution', 'int', default=6, lo=3, hi=16)
    T.socket('Glow Shells', 'int', default=2, lo=0, hi=2)
    for e in extra:
        T.socket(*e[:2], **e[2])
    T.socket('Geometry', 'geo', io='OUTPUT')


def path_of(T):
    return out(group(GROUPS['LS Bolt Path'], {'Seed': T.gi('Seed'), 'Height': T.gi('Height'), 'Jag': T.gi('Jag'),
                                               'Time': T.gi('Time')}, label='Bolt Path'))


def energy(T, crv, layers=None, res=None, glow=1.0, floor_glow=0.0):
    return out(group(GROUPS['LS Energy'], {'Curve': crv, 'Width': 1.0,
                                            'Resolution': res if res is not None else T.gi('Profile Resolution'),
                                            'Glow Layers': layers if layers is not None else T.gi('Glow Shells'),
                                            'Glow Size': glow, 'Floor Glow': floor_glow, 'Time': T.gi('Time')},
                     label='Energy'))


def finish_fx(T, crv, e, heat, r):
    crv = store(crv, 'ls_e', e)
    crv = store(crv, 'ls_heat', heat)
    crv = store(crv, 'ls_r', r * smoothstep(0.0, 0.12, e))
    return crv


# ---- branch parameters, recomputed from an index field wherever they are needed ----------------
class BP:
    def __init__(self, j, seed, H, blen, count):
        s = seed * 3.0
        # stratified along the channel so branches appear at the top, middle and bottom
        self.u = 0.07 + (j + rnd(0.1, 0.9, j, s + 11.0)) / maxf(count, 1.0) * 0.83
        self.phi = j * 2.39996 + rnd(-0.7, 0.7, j, s + 12.0)
        self.theta = rnd(0.40, 1.20, j, s + 13.0)
        self.L = H * rnd(0.09, 0.30, j, s + 14.0) * blen * (1.05 - self.u * 0.35)
        self.k = rnd(3.0, 11.0, j, s + 15.0)
        self.re = lt(rnd(0.0, 1.0, j, s + 16.0), 0.5)
        self.w = rnd(0.30, 0.75, j, s + 17.0) * (1.0 - self.u * 0.3)
        self.t_on = 0.40 + 0.19 * math_('POWER', self.u, 1.0 / 1.5) + rnd(0.0, 0.02, j, s + 18.0)
        self.grow = 0.03 + self.L / H * 0.05

    def dir(self):
        st = sinf(self.theta)
        return vec(st * cosf(self.phi), st * sinf(self.phi), cosf(self.theta) * -1.0)


def branch_energy(t, t_on, k, re):
    a = 0.45 * smoothstep(t_on, t_on + 0.015, t) * (1.0 - smoothstep(0.59, 0.61, t))
    b = 1.5 * smoothstep(0.588, 0.606, t) * expf(maxf(t - 0.625, 0.0) * k * -1.0)
    c = re * 0.9 * smoothstep(1.215, 1.245, t) * expf(maxf(t - 1.27, 0.0) * k * -0.8)
    return a + b + c


def breakup(T, ub, cid, E0, peak):
    """Segments drop out as a current weakens, so branches disconnect instead of fading uniformly."""
    th = clamp(1.0 - E0 / peak) * 0.9 - 0.15
    n = noise(vec(ub * 5.0, cid * 1.7, T.gi('Seed') * 0.3), 1.0, 1.0)
    return smoothstep(th - 0.05, th + 0.05, n)


def roots(T, path, count, seed, H, blen):
    pts = out(node('GeometryNodePoints', ins={'Count': count}))
    bp = BP(index(), seed, H, blen, count)
    smp = node('GeometryNodeSampleCurve', mode='FACTOR', use_all_curves=True, ins={'Curves': path, 'Factor': bp.u})
    return out(node('GeometryNodeSetPosition', ins={'Geometry': pts, 'Position': out(smp, 'Position')}))


def line_template(n):
    ln = node('GeometryNodeCurvePrimitiveLine', ins={'Start': (0.0, 0.0, 0.0), 'End': (0.0, 0.0, 1.0)})
    return out(node('GeometryNodeResampleCurve', ins={'Curve': out(ln), 'Count': n}))


def instance_lines(pts, direction, length, n):
    rot = out(node('FunctionNodeAlignRotationToVector', axis='Z', ins={'Vector': direction}))
    inst = node('GeometryNodeInstanceOnPoints', ins={'Points': pts, 'Instance': line_template(n),
                                                       'Rotation': rot, 'Scale': vec(length)})
    return out(node('GeometryNodeRealizeInstances', ins={'Geometry': out(inst)}))


def jag(crv, seed, amp, pin, vert, t, crawl):
    return out(group(GROUPS['LS Jag'], {'Curve': crv, 'Seed': seed, 'Amplitude': amp, 'Pin End': pin,
                                         'Vertical': vert, 'Time': t, 'Crawl': crawl}, label='Jag'))


def points_curves(count, per, fn):
    """count curves with `per` points each; fn(a, k, uk) returns the position of every point."""
    pts = out(node('GeometryNodePoints', ins={'Count': count * per}))
    i = index()
    a = floor(i / float(per))
    k = i - a * float(per)
    uk = k / float(per - 1)
    p = fn(a, k, uk)
    pts = out(node('GeometryNodeSetPosition', ins={'Geometry': pts, 'Position': p}))
    return out(node('GeometryNodePointsToCurves', ins={'Points': pts, 'Curve Group ID': a, 'Weight': k}))


def width_profile(T, u, salt):
    """Irregular thickness: wide energy knots, sharp pinches and slow swelling along the current."""
    sd = T.gi('Seed') * 0.13 + salt
    slow = noise(vec(u * 4.0, sd, 1.0), 1.0, 2.0)
    knots = noise(vec(u * 13.0, sd, 5.0), 1.0, 1.0)
    pinch = noise(vec(u * 23.0, sd, 9.0), 1.0, 0.0)
    w = mapr(slow, 0.3, 0.7, 0.45, 1.25)
    w = w * (1.0 + smoothstep(0.62, 0.78, knots) * 1.1)
    w = w * (1.0 - smoothstep(0.58, 0.72, pinch) * 0.65)
    return w


# ---------------------------------------------------------------------------------------------
def build_primary():
    ng = new_group('LS Primary Lightning')
    with Tree(ng) as T:
        common_inputs(T, (('Height', 'float', dict(default=7.0, lo=0.1)),
                          ('Jag', 'float', dict(default=0.10, lo=0)),
                          ('Branch Count', 'int', dict(default=10, lo=0, hi=64)),
                          ('Branch Length', 'float', dict(default=1.0, lo=0))))
        t = T.gi('Time')
        path = path_of(T)
        u = attr('ls_u')
        f = env('front', t)
        s = env('streamer', t)
        lead = 1.0 - smoothstep(f - 0.03, f + 0.004, u)
        strm = smoothstep(1.0 - s - 0.004, 1.0 - s + 0.03, u) * gt(s, 0.003)
        vis = maxf(lead, strm)
        E = env('main', t)
        dz = (u - f) / 0.025
        tip = expf(dz * dz * -1.0) * (1.0 - smoothstep(0.58, 0.61, t)) * gt(f, 0.001)
        foc = env('focus', t) * smoothstep(0.82, 1.0, u) * 0.6   # energy gathers at the bottom just before contact
        rts = roots(T, path, T.gi('Branch Count'), T.gi('Seed'), T.gi('Height'), T.gi('Branch Length'))
        dist = out(node('GeometryNodeProximity', target_element='POINTS', ins={'Target': rts}), 'Distance')
        dd = dist / 0.25
        bnode = expf(dd * dd * -1.0)
        br = smoothstep(1.55, 2.30, t)
        nz = noise(vec(u * 7.0, T.gi('Seed') * 0.37, 0.0), 1.0, 2.0)
        keep = smoothstep(br - 0.04, br + 0.04, nz * 1.3 - 0.15)
        wp = width_profile(T, u, 0.0)
        dens = 0.75 + (wp - 0.45) * 0.35
        e = (E * vis * dens + tip * 1.2 + foc * 0.8) * (1.0 + bnode * 0.9) * keep * T.gi('Emission')
        heat = clamp(0.40 + E * 0.25 + tip * 0.25 + foc * 0.2)
        taper = (smoothstep(0.0, 0.12, u) * 0.8 + 0.2) * (1.0 - smoothstep(0.92, 1.0, u) * 0.3)
        r = (0.017 * T.gi('Width') * taper * wp * (1.0 + bnode * 0.5) * (0.55 + clamp(E / 1.7) * 0.45 + tip * 0.3)
             * maxf(vis, tip))
        crv = finish_fx(T, path, e, heat, r)
        T.output('Geometry', energy(T, crv))
        finish(T)
    return ng


def spawn_children(T, parent, M, par_count, salt, len_fn, ang_spread, npts):
    """Child currents sampled on parent curves. Returns (curves, fn giving parent index and factor)."""
    seed = T.gi('Seed')
    mp = out(node('GeometryNodePoints', ins={'Count': M}))
    m = index()
    par = floor(rnd(0.0, par_count - 0.001, m, seed * 5.0 + salt))
    v = rnd(0.12, 0.8, m, seed * 5.0 + salt + 1.0)
    smp = node('GeometryNodeSampleCurve', mode='FACTOR', use_all_curves=False,
               ins={'Curves': parent, 'Factor': v, 'Curve Index': par})
    mp = out(node('GeometryNodeSetPosition', ins={'Geometry': mp, 'Position': out(smp, 'Position')}))
    d = vmath('NORMALIZE', out(smp, 'Tangent') + rnd((-1, -1, -1), (1, 1, 1), m, seed * 5.0 + salt + 2.0, 'FLOAT_VECTOR') * ang_spread)
    crv = instance_lines(mp, d, len_fn(par, m), npts)

    def par_of(i):
        return floor(rnd(0.0, par_count - 0.001, i, seed * 5.0 + salt)), rnd(0.12, 0.8, i, seed * 5.0 + salt + 1.0)
    return crv, par_of


def build_branches():
    ng = new_group('LS Secondary Branches')
    with Tree(ng) as T:
        common_inputs(T, (('Height', 'float', dict(default=7.0, lo=0.1)),
                          ('Jag', 'float', dict(default=0.10, lo=0)),
                          ('Branch Count', 'int', dict(default=10, lo=0, hi=64)),
                          ('Branch Length', 'float', dict(default=1.0, lo=0)),
                          ('Branch Intensity', 'float', dict(default=1.0, lo=0)),
                          ('Micro Branches', 'float', dict(default=2.5, lo=0, desc='Secondary branches per primary branch'))))
        t, seed, H, blen, cnt = T.gi('Time'), T.gi('Seed'), T.gi('Height'), T.gi('Branch Length'), T.gi('Branch Count')
        I = T.gi('Emission') * T.gi('Branch Intensity')
        path = path_of(T)
        pts = roots(T, path, cnt, seed, H, blen)
        bp = BP(index(), seed, H, blen, cnt)
        br = instance_lines(pts, bp.dir(), bp.L, 28)
        br = jag(br, seed + 101.0, 0.16, 0.0, 1.0, t, 0.01)
        # ---- primary branches
        cid = curve_index()
        b2 = BP(cid, seed, H, blen, cnt)
        ub = spline_factor()
        g = clamp((t - b2.t_on) / b2.grow)
        vis = 1.0 - smoothstep(g - 0.06, g + 0.001, ub)
        E = branch_energy(t, b2.t_on, b2.k, b2.re)
        brk = breakup(T, ub, cid, E, 1.5)
        wp = width_profile(T, ub, cid * 1.3 + 2.0)
        e = E * vis * brk * (1.0 - ub * 0.5) * I
        r = 0.017 * T.gi('Width') * b2.w * wp * math_('POWER', 1.0 - ub * 0.93, 0.9) * (0.6 + clamp(E / 1.5) * 0.4)
        primary = finish_fx(T, br, e, clamp(0.36 + E * 0.28), r)

        # ---- secondary branches split off the primary branches
        M = floor(cnt * T.gi('Micro Branches'))
        sb, par_of = spawn_children(T, br, M, cnt, 1.0,
                                    lambda par, m: BP(par, seed, H, blen, cnt).L * rnd(0.15, 0.45, m, seed * 5.0 + 4.0),
                                    1.0, 16)
        sb = jag(sb, seed + 202.0, 0.2, 0.0, 1.0, t, 0.006)
        mi = curve_index()
        p2, v2 = par_of(mi)
        pp = BP(p2, seed, H, blen, cnt)
        ton = pp.t_on + pp.grow * v2 + rnd(0.0, 0.03, mi, seed * 5.0 + 6.0)
        um = spline_factor()
        gm = clamp((t - ton) / rnd(0.02, 0.05, mi, seed * 5.0 + 7.0))
        vm = 1.0 - smoothstep(gm - 0.08, gm + 0.001, um)
        km = pp.k * rnd(1.2, 2.4, mi, seed * 5.0 + 8.0)
        Em = branch_energy(t, ton, km, pp.re * lt(rnd(0.0, 1.0, mi, seed * 5.0 + 9.0), 0.7)) * rnd(0.5, 0.85, mi, seed * 5.0 + 10.0)
        bm = breakup(T, um, mi + 50.0, Em, 1.2)
        em = Em * vm * bm * (1.0 - um * 0.55) * I
        rm = 0.017 * T.gi('Width') * pp.w * rnd(0.3, 0.55, mi, seed * 5.0 + 11.0) * (1.0 - um * 0.9) * (0.6 + clamp(Em / 1.2) * 0.4)
        secondary = finish_fx(T, sb, em, clamp(0.32 + Em * 0.3), rm)

        # ---- micro-branches on some of the secondary branches
        M3 = floor(M * 0.6)
        tb, par3_of = spawn_children(T, sb, M3, maxf(M, 1.0), 20.0,
                                     lambda par, m: H * rnd(0.025, 0.07, m, seed * 5.0 + 24.0), 1.3, 10)
        tb = jag(tb, seed + 303.0, 0.25, 0.0, 1.0, t, 0.004)
        ti = curve_index()
        p3, v3 = par3_of(ti)
        q2, qv = par_of(p3)
        qq = BP(q2, seed, H, blen, cnt)
        ton3 = qq.t_on + qq.grow * qv + 0.02 + rnd(0.0, 0.05, ti, seed * 5.0 + 25.0)
        ut = spline_factor()
        gt3 = clamp((t - ton3) / 0.02)
        vt = 1.0 - smoothstep(gt3 - 0.1, gt3 + 0.001, ut)
        Et = branch_energy(t, ton3, qq.k * 2.5, 0.0) * 0.5
        et = Et * vt * (1.0 - ut * 0.6) * I
        micro = finish_fx(T, tb, et, clamp(0.26 + Et * 0.3), 0.017 * T.gi('Width') * 0.16 * (1.0 - ut * 0.85))
        T.output('Geometry', energy(T, join(primary, secondary, micro)))
        finish(T)
    return ng


def build_micro_arcs():
    ng = new_group('LS Micro Arcs')
    with Tree(ng) as T:
        common_inputs(T, (('Height', 'float', dict(default=7.0, lo=0.1)),
                          ('Jag', 'float', dict(default=0.10, lo=0)),
                          ('Arc Density', 'float', dict(default=1.0, lo=0)),
                          ('Branch Count', 'int', dict(default=10, lo=0, hi=64))))
        t, seed, H, cnt = T.gi('Time'), T.gi('Seed'), T.gi('Height'), T.gi('Branch Count')
        path = path_of(T)
        N = floor(T.gi('Arc Density') * 24.0)
        PER = 10

        def anchor(sid):
            # arcs live where the current is strongest: branch junctions and the energy knots
            j = floor(rnd(0.0, maxf(cnt, 1.0) - 0.001, sid, seed * 9.0 + 12.0))
            at_root = lt(rnd(0.0, 1.0, sid, seed * 9.0 + 13.0), 0.7)
            ur = BP(j, seed, H, 1.0, cnt).u + rnd(-0.02, 0.02, sid, seed * 9.0 + 14.0)
            return mix(rnd(0.05, 0.92, sid, seed * 9.0 + 3.0), ur, at_root)

        def cyc_of(a):
            rate = rnd(8.0, 15.0, a, seed * 9.0 + 1.0)
            cyc = t * rate + rnd(0.0, 1.0, a, seed * 9.0 + 2.0)
            return cyc, floor(cyc), fract(cyc)

        def fn(a, k, uk):
            cyc, c, tau = cyc_of(a)
            sid = a * 173.0 + c
            f0 = anchor(sid) + tau * 0.03
            span = rnd(0.012, 0.045, sid, seed * 9.0 + 4.0)
            fa = clamp(f0 + span * uk)
            p_on = out(node('GeometryNodeSampleCurve', mode='FACTOR', use_all_curves=True,
                            ins={'Curves': path, 'Factor': fa}), 'Position')
            d = vmath('NORMALIZE', rnd((-1, -1, -0.3), (1, 1, 0.3), sid, seed * 9.0 + 5.0, 'FLOAT_VECTOR'))
            sn = sinf(uk * math.pi)
            bow = sn * rnd(0.05, 0.25, sid, seed * 9.0 + 6.0) * (0.8 + tau * 0.4)
            jit = rnd((-1, -1, -1), (1, 1, 1), sid * 16.0 + k, seed * 9.0 + 7.0, 'FLOAT_VECTOR') * (sn * 0.03)
            return p_on + d * bow + jit

        crv = points_curves(N, PER, fn)
        a = curve_index()
        cyc, c, tau = cyc_of(a)
        sid = a * 173.0 + c
        on = smoothstep(0.0, 0.12, tau) * (1.0 - smoothstep(0.40, 0.55, tau))
        uk = spline_factor()
        E = env('arcs', t) * on * rnd(0.5, 1.2, sid, seed * 9.0 + 8.0)
        r = 0.005 * T.gi('Width') * (0.45 + sinf(uk * math.pi) * 0.55)
        crv = finish_fx(T, crv, E * T.gi('Emission') * 1.4, clamp(0.5 + on * 0.3), r)
        T.output('Geometry', energy(T, crv, layers=minf(T.gi('Glow Shells'), 1.0)))
        finish(T)
    return ng


def build_sky():
    ng = new_group('LS Sky Crackle')
    with Tree(ng) as T:
        common_inputs(T, (('Height', 'float', dict(default=7.0, lo=0.1)),
                          ('Jag', 'float', dict(default=0.10, lo=0)),
                          ('Arc Density', 'float', dict(default=1.0, lo=0))))
        t, seed, H = T.gi('Time'), T.gi('Seed'), T.gi('Height')
        path = path_of(T)
        top = out(node('GeometryNodeSampleCurve', mode='FACTOR', use_all_curves=True,
                       ins={'Curves': path, 'Factor': 0.0}), 'Position')
        N = floor(T.gi('Arc Density') * 8.0)

        def cyc_of(a):
            rate = rnd(3.0, 6.0, a, seed * 11.0 + 1.0)
            cyc = t * rate + rnd(0.0, 1.0, a, seed * 11.0 + 2.0)
            return cyc, floor(cyc), fract(cyc)

        def fn(a, k, uk):
            cyc, c, tau = cyc_of(a)
            sid = a * 91.0 + c
            phi = rnd(0.0, TAU, sid, seed * 11.0 + 3.0)
            ln = H * rnd(0.07, 0.22, sid, seed * 11.0 + 4.0)
            d = vec(cosf(phi), sinf(phi), rnd(-0.35, 0.05, sid, seed * 11.0 + 5.0))
            return top + d * (ln * uk)

        crv = points_curves(N, 16, fn)
        a = curve_index()
        cyc, c, tau = cyc_of(a)
        sid = a * 91.0 + c
        crv = jag(crv, sid, 0.16, 0.0, 1.0, t, 0.0)
        ub = spline_factor()
        g = clamp(tau / 0.35)
        vis = 1.0 - smoothstep(g - 0.1, g + 0.001, ub)
        fade = 1.0 - smoothstep(0.55, 0.95, tau)
        E = env('sky', t) * vis * fade * (1.0 - ub * 0.6)
        r = 0.008 * T.gi('Width') * (1.0 - ub * 0.85) * width_profile(T, ub, a * 3.1)
        crv = finish_fx(T, crv, E * T.gi('Emission') * 1.2, clamp(0.42 + E * 0.25), r)
        T.output('Geometry', energy(T, crv, layers=minf(T.gi('Glow Shells'), 1.0)))
        finish(T)
    return ng


def spikes(T, n, per, seed_off, env_v, ln_lo, ln_hi, el_lo, el_hi, rate_lo, rate_hi, width):
    t, seed, IR = T.gi('Time'), T.gi('Seed'), T.gi('Impact Radius')
    so = float(seed_off)

    def cyc_of(a):
        rate = rnd(rate_lo, rate_hi, a, seed * 13.0 + so + 1.0)
        cyc = t * rate + rnd(0.0, 1.0, a, seed * 13.0 + so + 2.0)
        return floor(cyc), fract(cyc)

    def fn(a, k, uk):
        c, tau = cyc_of(a)
        sid = a * 59.0 + c
        phi = rnd(0.0, TAU, sid, seed * 13.0 + so + 3.0)
        el = rnd(el_lo, el_hi, sid, seed * 13.0 + so + 4.0)
        ln = IR * rnd(ln_lo, ln_hi, sid, seed * 13.0 + so + 5.0)
        d = vec(cosf(phi) * cosf(el), sinf(phi) * cosf(el), sinf(el))
        return vec(0.0, 0.0, 0.02) + d * (ln * uk)

    crv = points_curves(n, per, fn)
    a = curve_index()
    c, tau = cyc_of(a)
    sid = a * 59.0 + c
    crv = jag(crv, sid + so, 0.22, 0.0, 1.0, t, 0.0)
    ub = spline_factor()
    g = clamp(tau / 0.2)
    vis = (1.0 - smoothstep(g - 0.12, g + 0.001, ub)) * (1.0 - smoothstep(0.5, 0.85, tau))
    E = env_v * vis * (1.0 - ub * 0.5) * rnd(0.6, 1.2, sid, seed * 13.0 + so + 6.0)
    r = width * T.gi('Width') * (1.0 - ub * 0.85) * rnd(0.5, 1.3, sid, seed * 13.0 + so + 7.0)
    return finish_fx(T, crv, E * T.gi('Emission'), clamp(0.55 + E * 0.2), r)


def build_impact():
    ng = new_group('LS Impact Core')
    with Tree(ng) as T:
        common_inputs(T, (('Impact Radius', 'float', dict(default=1.6, lo=0.05)),))
        t, IR = T.gi('Time'), T.gi('Impact Radius')
        Ei = env('impact', t)
        # burst: sharp low shards that shoot along the ground, plus a few steep ones
        burst = spikes(T, 26, 12, 0, Ei * 1.6, 0.35, 1.05, 0.02, 0.35, 12.0, 20.0, 0.024)
        crown = spikes(T, 10, 10, 20, Ei * 1.2, 0.2, 0.55, 0.5, 1.2, 14.0, 22.0, 0.014)
        pre = spikes(T, 9, 10, 40, env('precharge', t) * 0.9, 0.05, 0.2, 0.9, 1.45, 6.0, 11.0, 0.006)
        geo = energy(T, join(burst, crown, pre), floor_glow=0.8)
        # cracked plasma splash lying on the ground (not a sphere)
        disc = out(node('GeometryNodeMeshCircle', fill_type='TRIANGLE_FAN', ins={'Vertices': 64, 'Radius': 1.0}))
        disc = store(disc, 'ls_uv', position(), kind='FLOAT_VECTOR')
        grow = 0.5 + clamp((t - 0.59) / 0.2) * 0.7
        disc = out(node('GeometryNodeTransform', ins={'Geometry': disc, 'Translation': (0.0, 0.0, 0.006),
                                                      'Scale': vec(IR * 0.42 * grow, IR * 0.42 * grow, 1.0)}))
        disc = store(disc, 'ls_e', (Ei + env('ground', t) * 0.2) * T.gi('Emission'))
        disc = store(disc, 'ls_time', t)
        disc = out(node('GeometryNodeSetMaterial', ins={'Geometry': disc, 'Material': MATS['flash']}))
        T.output('Geometry', join(geo, disc))
        finish(T)
    return ng


def ground_arms(T, seed_off=303.0):
    t, seed, IR = T.gi('Time'), T.gi('Seed'), T.gi('Impact Radius')

    def fn(a, k, uk):
        phi = arm_phi(a, seed)
        R = arm_len(a, seed, IR)
        return vec(cosf(phi) * R * uk, sinf(phi) * R * uk, 0.010)

    crv = points_curves(K_ARMS, 28, fn)
    return jag(crv, seed + seed_off, 0.12, 0.0, 0.06, t, 0.008)


def clamp_ground(crv, z=0.008):
    x, y, zz = sep(position())
    return out(node('GeometryNodeSetPosition', ins={'Geometry': crv, 'Position': vec(x, y, maxf(zz, z))}))


def build_ground():
    ng = new_group('LS Ground Discharge')
    with Tree(ng) as T:
        common_inputs(T, (('Impact Radius', 'float', dict(default=1.6, lo=0.05)),
                          ('Enabled', 'bool', dict(default=True))))
        t, seed, IR = T.gi('Time'), T.gi('Seed'), T.gi('Impact Radius')
        arms = clamp_ground(ground_arms(T))
        a = curve_index()
        ub = spline_factor()
        g = arm_front(a, seed, t)
        vis = 1.0 - smoothstep(g - 0.05, g + 0.001, ub)
        flick = 0.7 + noise(vec(t * 9.0, a * 1.7, 0.0), 1.0, 0.0) * 0.3
        Eg = env('ground', t)
        major = arm_major(a)
        # the leading edge of each arm is the brightest while it travels outward
        dg = (ub - g) / 0.08
        lead = expf(dg * dg * -1.0) * (1.0 - smoothstep(0.75, 1.0, g))
        e = Eg * vis * flick * (1.0 - ub * 0.55) * (0.75 + major * 0.35) * (1.0 + lead * 0.8) * T.gi('Emission')
        r = 0.012 * T.gi('Width') * mix(0.75, 1.6, major) * (1.0 - ub * 0.8) * width_profile(T, ub, a * 2.7)
        arms_f = finish_fx(T, arms, e, clamp(0.38 + Eg * 0.28 + lead * 0.15), r)

        # secondary ground branches
        M = 56
        mp = out(node('GeometryNodePoints', ins={'Count': M}))
        m = index()
        par = floor(rnd(0.0, K_ARMS - 0.001, m, seed * 19.0 + 1.0))
        v = rnd(0.15, 0.9, m, seed * 19.0 + 2.0)
        smp = node('GeometryNodeSampleCurve', mode='FACTOR', use_all_curves=False,
                   ins={'Curves': arms, 'Factor': v, 'Curve Index': par})
        mp = out(node('GeometryNodeSetPosition', ins={'Geometry': mp, 'Position': out(smp, 'Position')}))
        tx, ty, _ = sep(out(smp, 'Tangent'))
        ang = rnd(0.35, 1.1, m, seed * 19.0 + 3.0) * (gt(rnd(0.0, 1.0, m, seed * 19.0 + 4.0), 0.5) * 2.0 - 1.0)
        dx = tx * cosf(ang) - ty * sinf(ang)
        dy = tx * sinf(ang) + ty * cosf(ang)
        sb = instance_lines(mp, vec(dx, dy, 0.0), IR * rnd(0.10, 0.50, m, seed * 19.0 + 5.0), 14)
        sb = clamp_ground(jag(sb, seed + 404.0, 0.22, 0.0, 0.08, t, 0.006))
        mi = curve_index()
        pa2 = floor(rnd(0.0, K_ARMS - 0.001, mi, seed * 19.0 + 1.0))
        v2 = rnd(0.15, 0.9, mi, seed * 19.0 + 2.0)
        g2 = arm_front(pa2, seed, t)
        us = spline_factor()
        gs = clamp((g2 - v2) / rnd(0.15, 0.4, mi, seed * 19.0 + 6.0))
        vs = (1.0 - smoothstep(gs - 0.08, gs + 0.001, us)) * gt(g2, v2)
        life = 1.0 - smoothstep(0.85, 1.25, t - rnd(0.0, 0.3, mi, seed * 19.0 + 7.0))
        es = Eg * vs * life * rnd(0.4, 0.9, mi, seed * 19.0 + 8.0) * (1.0 - us * 0.6) * T.gi('Emission')
        side = finish_fx(T, sb, es, clamp(0.32 + Eg * 0.28),
                         0.007 * T.gi('Width') * (1.0 - us * 0.85) * rnd(0.5, 1.2, mi, seed * 19.0 + 9.0))

        # short upward discharges rising from the ground currents
        def cyc_of(a_):
            rate = rnd(6.0, 11.0, a_, seed * 23.0 + 1.0)
            cyc = t * rate + rnd(0.0, 1.0, a_, seed * 23.0 + 2.0)
            return floor(cyc), fract(cyc)

        def fn(a_, k, uk):
            c, tau = cyc_of(a_)
            sid = a_ * 67.0 + c
            pa = floor(rnd(0.0, K_ARMS - 0.001, sid, seed * 23.0 + 3.0))
            pv = rnd(0.2, 0.95, sid, seed * 23.0 + 4.0) * arm_front(pa, seed, t)
            base = out(node('GeometryNodeSampleCurve', mode='FACTOR', use_all_curves=False,
                            ins={'Curves': arms, 'Factor': pv, 'Curve Index': pa}), 'Position')
            bx, by, _ = sep(base)
            d = vmath('NORMALIZE', vec(bx * 0.8, by * 0.8, IR) + rnd((-0.6, -0.6, 0.0), (0.6, 0.6, 0.0), sid, seed * 23.0 + 7.0, 'FLOAT_VECTOR'))
            h = IR * rnd(0.05, 0.2, sid, seed * 23.0 + 5.0)
            jit = rnd((-1, -1, -1), (1, 1, 1), sid * 16.0 + k, seed * 23.0 + 6.0, 'FLOAT_VECTOR') * (sinf(uk * math.pi) * h * 0.3)
            return base + d * (h * uk) + jit

        up = points_curves(14, 7, fn)
        ai = curve_index()
        c, tau = cyc_of(ai)
        uu = spline_factor()
        gu = clamp(tau / 0.25)
        vu = (1.0 - smoothstep(gu - 0.12, gu + 0.001, uu)) * (1.0 - smoothstep(0.45, 0.7, tau))
        eu = env('upward', t) * vu * (1.0 - uu * 0.5) * T.gi('Emission') * 1.1
        upw = finish_fx(T, up, eu, clamp(0.45 + eu * 0.2), 0.006 * T.gi('Width') * (1.0 - uu * 0.8))

        geo = join(energy(T, join(arms_f, side), floor_glow=1.0), energy(T, upw))
        T.output('Geometry', switch(T.gi('Enabled'), None, geo))
        finish(T)
    return ng


def build_shock():
    ng = new_group('LS Shockwave')
    with Tree(ng) as T:
        common_inputs(T, (('Impact Radius', 'float', dict(default=1.6, lo=0.05)),
                          ('Strength', 'float', dict(default=1.0, lo=0)),
                          ('Enabled', 'bool', dict(default=True))))
        t, seed, IR, S = T.gi('Time'), T.gi('Seed'), T.gi('Impact Radius'), T.gi('Strength')
        t0, dur = 0.622, 0.30
        p = clamp((t - t0) / dur)
        ease = 1.0 - math_('POWER', 1.0 - p, 2.6)
        Rmax = IR * 1.6 * math_('POWER', S, 0.5)
        R = Rmax * ease + 0.15
        Es = env('shock', t) * S * T.gi('Emission') * gt(p, 0.0)

        # 1) torn energy band hugging the floor: the LS_ShockBand material does the tearing
        def ring_fn(a, k, uk):
            phi = k * (TAU / 160.0)
            cp, sp = cosf(phi), sinf(phi)
            n = noise(vec(cp * 2.0, sp * 2.0, seed * 0.1), 1.0, 2.0, w=t * 1.5)
            n2 = noise(vec(cp * 9.0, sp * 9.0, seed * 0.1 + 3.0), 1.0, 0.0, w=t * 3.0)
            rr = R * (0.86 + n * 0.22 + n2 * 0.06)
            return vec(cp * rr, sp * rr, 0.006)

        ring = points_curves(1, 161, ring_fn)
        ring = store(ring, 'ls_s', spline_factor())
        ang = spline_factor() * TAU
        dens = smoothstep(0.32, 0.62, noise(vec(cosf(ang) * 1.3, sinf(ang) * 1.3, seed * 0.21 + 5.0), 1.0, 1.0, w=t * 0.8))
        ring = store(ring, 'ls_e', Es * (0.15 + dens * 0.85))
        ring = store(ring, 'ls_p', p)
        rx, ry, _ = sep(position())
        radial = vmath('NORMALIZE', vec(rx, ry, 0.0))
        c = out(node('GeometryNodeSetCurveNormal', ins={'Curve': ring, 'Mode': 'Free', 'Normal': radial}))
        pl = node('GeometryNodeCurvePrimitiveLine', ins={'Start': (-1.0, 0.0, 0.0), 'End': (1.0, 0.0, 0.0)})
        prof = store(out(pl), 'ls_v', spline_factor())
        bw = IR * 0.10 * (1.0 - p * 0.5) + 0.015
        band = out(node('GeometryNodeCurveToMesh', ins={'Curve': c, 'Profile Curve': prof, 'Scale': bw}))
        band = store(band, 'ls_t', t)
        band = out(node('GeometryNodeSetMaterial', ins={'Geometry': band, 'Material': MATS['shock']}))

        # 2) jagged currents riding the wave front, each with its own start and lifetime
        NA = 16

        def front_fn(a, k, uk):
            phi0 = a * (TAU / NA) + rnd(-0.25, 0.25, a, seed * 41.0 + 1.0)
            span = rnd(0.18, 0.42, a, seed * 41.0 + 2.0)
            phi = phi0 + span * (uk - 0.5)
            rr = R * (0.97 + rnd(-0.03, 0.03, a, seed * 41.0 + 3.0))
            return vec(cosf(phi) * rr, sinf(phi) * rr, 0.012)

        fr = points_curves(NA, 14, front_fn)
        fr = clamp_ground(jag(fr, seed + 505.0, 0.18, 1.0, 0.25, t, 0.0), 0.01)
        ai = curve_index()
        p_on = rnd(0.0, 0.25, ai, seed * 41.0 + 4.0)
        p_len = rnd(0.25, 0.6, ai, seed * 41.0 + 5.0)
        life = smoothstep(p_on, p_on + 0.05, p) * (1.0 - smoothstep(p_on + p_len - 0.1, p_on + p_len, p))
        fl = 0.6 + noise(vec(t * 14.0, ai * 2.1, 3.0), 1.0, 0.0) * 0.8
        fang = (ai + 0.5) * (TAU / NA)
        fd = smoothstep(0.32, 0.62, noise(vec(cosf(fang) * 1.3, sinf(fang) * 1.3, seed * 0.21 + 5.0), 1.0, 1.0, w=t * 0.8))
        ef = Es * life * fl * 1.3 * (0.2 + fd * 0.8)
        front = finish_fx(T, fr, ef, clamp(0.45 + ef * 0.2),
                          0.007 * T.gi('Width') * (0.5 + sinf(spline_factor() * math.pi) * 0.5))

        # 3) short residual currents left behind where the wave passed
        NB = 14

        def rest_fn(a, k, uk):
            phi0 = rnd(0.0, TAU, a, seed * 43.0 + 1.0)
            span = rnd(0.12, 0.3, a, seed * 43.0 + 2.0)
            rr = Rmax * rnd(0.35, 0.92, a, seed * 43.0 + 3.0) + 0.15
            phi = phi0 + span * (uk - 0.5)
            return vec(cosf(phi) * rr, sinf(phi) * rr, 0.01)

        rs = points_curves(NB, 10, rest_fn)
        rs = clamp_ground(jag(rs, seed + 606.0, 0.22, 1.0, 0.2, t, 0.0), 0.01)
        bi = curve_index()
        rr0 = rnd(0.35, 0.92, bi, seed * 43.0 + 3.0)
        tp = t0 + dur * (1.0 - math_('POWER', clamp(1.0 - rr0), 1.0 / 2.6))  # when the front reaches this radius
        lf = rnd(0.08, 0.22, bi, seed * 43.0 + 4.0)
        lv = smoothstep(tp, tp + 0.02, t) * (1.0 - smoothstep(tp + lf * 0.6, tp + lf, t))
        er = S * T.gi('Emission') * lv * (0.6 + noise(vec(t * 16.0, bi * 1.9, 4.0), 1.0, 0.0) * 0.7) * 0.9
        rest = finish_fx(T, rs, er, clamp(0.4 + er * 0.2), 0.005 * T.gi('Width'))

        geo = join(band, energy(T, join(front, rest), layers=minf(T.gi('Glow Shells'), 1.0), floor_glow=0.5))
        T.output('Geometry', switch(T.gi('Enabled'), None, geo))
        finish(T)
    return ng


TIERS = (  # name, count, speed lo/hi, life lo/hi, radius, drag, brightness, source (0 impact, 1 arms, 2 mixed), elevation
    ('primary', 14, 6.0, 11.0, 0.40, 0.85, 0.010, 2.2, 1.5, 0, (0.35, 1.25)),
    ('secondary', 40, 2.0, 4.5, 0.20, 0.55, 0.0055, 2.8, 1.0, 1, (0.25, 1.2)),
    ('micro', 90, 1.0, 3.2, 0.10, 0.30, 0.003, 3.5, 0.8, 2, (0.15, 1.3)),
)


def build_sparks():
    ng = new_group('LS Sparks')
    with Tree(ng) as T:
        common_inputs(T, (('Spark Count', 'float', dict(default=1.0, lo=0)),
                          ('Spark Speed', 'float', dict(default=1.0, lo=0)),
                          ('Impact Radius', 'float', dict(default=1.6, lo=0.05))))
        t, seed, IR = T.gi('Time'), T.gi('Seed'), T.gi('Impact Radius')
        arms = ground_arms(T)
        allc = []
        NT = 7
        for ti, (name, n0, vlo, vhi, llo, lhi, rad, drag, bright, src, (elo, ehi)) in enumerate(TIERS):
            n = floor(T.gi('Spark Count') * float(n0))
            so = seed * 31.0 + ti * 7.0
            idb = float(ti * 10000)

            def params(s, n=n, so=so, idb=idb, src=src, elo=elo, ehi=ehi, vlo=vlo, vhi=vhi, llo=llo, lhi=lhi):
                sid = s + idb
                second = gt(s, n * 0.7)
                # sources: the impact point, or a point on a ground current once that current has arrived there
                pa = floor(rnd(0.0, K_ARMS - 0.001, sid, so + 6.0))
                pv = rnd(0.15, 0.95, sid, so + 7.0)
                if src == 0:
                    on_arm = 0.0
                else:
                    on_arm = lt(rnd(0.0, 1.0, sid, so + 8.0), 0.85 if src == 1 else 0.5)
                arm_t = 0.603 + arm_delay(pa, seed) + arm_dur(pa, seed) * math_('POWER', pv, 1.0 / 0.75)
                base_t = mix(0.605, arm_t, on_arm)
                birth = mix(base_t, 1.245, second) + rnd(0.0, 0.05, sid, so + 1.0)
                apos = out(node('GeometryNodeSampleCurve', mode='FACTOR', use_all_curves=False,
                                ins={'Curves': arms, 'Factor': pv, 'Curve Index': pa}), 'Position')
                p0 = (mix(vec(0.0, 0.0, 0.05), apos, on_arm)
                      + rnd((-0.06, -0.06, 0.02), (0.06, 0.06, 0.08), sid, so + 5.0, 'FLOAT_VECTOR'))
                phi = rnd(0.0, TAU, sid, so + 2.0)
                el = rnd(elo, ehi, sid, so + 9.0)
                ax, ay, _ = sep(p0)
                outward = vmath('NORMALIZE', vec(ax + cosf(phi) * 0.3, ay + sinf(phi) * 0.3, 0.0))
                hd = mix(vec(cosf(phi), sinf(phi), 0.0), outward, on_arm * 0.7)
                hx, hy, _ = sep(vmath('NORMALIZE', hd))
                d = vec(hx * cosf(el), hy * cosf(el), sinf(el))
                v = rnd(vlo, vhi, sid, so + 3.0) * T.gi('Spark Speed') * (1.0 - second * 0.3)
                life = rnd(llo, lhi, sid, so + 4.0)
                return birth, d, v, life, p0

            def fn(s, j, uj, params=params, drag=drag):
                birth, d, v, life, p0 = params(s)
                age0 = maxf(t - birth, 0.0)
                # trail samples stay distinct even right after birth (no degenerate tangents)
                tau = age0 - j * minf(0.011, age0 / float(NT))
                ek = expf(tau * -drag)
                a1 = (1.0 - ek) / drag
                fall = (tau / drag - a1 / drag) * 5.0
                p = p0 + d * (v * a1) - vec(0.0, 0.0, 1.0) * fall
                x, y, z = sep(p)
                return vec(x, y, absf(z) * mix(1.0, 0.3, lt(z, 0.0)))

            crv = points_curves(n, NT, fn)
            s = curve_index()
            birth, d, v, life, p0 = params(s)
            tau = t - birth
            alive = gt(tau, 0.0) * lt(tau, life)
            age = clamp(tau / life)
            uj = spline_factor()
            flick = 0.75 + noise(vec(t * 20.0, s * 0.37, float(ti)), 1.0, 0.0) * 0.5
            e = math_('POWER', 1.0 - age, 1.4) * alive * flick * 2.6 * bright * (1.0 - uj * 0.7) * T.gi('Emission')
            heat = clamp(0.4 + (1.0 - age) * 0.6)
            r = rad * T.gi('Width') * (1.0 - uj * 0.8)
            allc.append(finish_fx(T, crv, e, heat, r))
        T.output('Geometry', energy(T, join(*allc), layers=minf(T.gi('Glow Shells'), 1.0), res=4))
        finish(T)
    return ng


def build_residual():
    ng = new_group('LS Residual Energy')
    with Tree(ng) as T:
        common_inputs(T, (('Impact Radius', 'float', dict(default=1.6, lo=0.05)),))
        t, seed, IR = T.gi('Time'), T.gi('Seed'), T.gi('Impact Radius')
        arms = clamp_ground(ground_arms(T), 0.006)
        a = curve_index()
        ub = spline_factor()
        Er = env('residue', t)
        # broken currents that disconnect and briefly reconnect; they retreat from the rim inward
        n = noise(vec(ub * 7.0, a * 1.3, 2.0), 1.0, 1.0, w=t * 2.2)
        reach = 1.0 - smoothstep(1.45, 2.4, t) * 0.9
        dens = smoothstep(0.48, 0.56, n) * (1.0 - smoothstep(reach - 0.15, reach, ub))
        e = Er * dens * (1.0 - ub * 0.4) * (0.7 + arm_major(a) * 0.4) * 0.8 * T.gi('Emission')
        thin = 1.0 - smoothstep(1.5, 2.4, t) * 0.6
        scars = finish_fx(T, arms, e, clamp(0.22 + n * 0.3), 0.007 * T.gi('Width') * thin * (1.0 - ub * 0.7))

        # a few slow motes rising from the scorched ground
        def params(s):
            birth = rnd(1.15, 1.6, s, seed * 37.0 + 1.0)
            life = rnd(0.5, 0.85, s, seed * 37.0 + 2.0)
            ang = rnd(0.0, TAU, s, seed * 37.0 + 3.0)
            rr = IR * 0.7 * math_('SQRT', rnd(0.0, 1.0, s, seed * 37.0 + 4.0))
            vz = rnd(0.15, 0.5, s, seed * 37.0 + 5.0)
            return birth, life, ang, rr, vz

        def fn(s, j, uj):
            birth, life, ang, rr, vz = params(s)
            tau = maxf(t - birth - j * 0.05, 0.0)
            drift = noise(vec(s * 0.7, tau * 0.8, 1.0), 1.0, 0.0, color=True) - vec(0.5)
            return vec(cosf(ang) * rr, sinf(ang) * rr, 0.05 + vz * tau) + drift * (tau * 0.6)

        motes = points_curves(24, 3, fn)
        s = curve_index()
        birth, life, ang, rr, vz = params(s)
        age = (t - birth) / life
        alive = gt(age, 0.0) * lt(age, 1.0)
        em = sinf(clamp(age) * math.pi) * alive * 0.7 * T.gi('Emission')
        motes = finish_fx(T, motes, em, 0.3, 0.003 * T.gi('Width'))
        T.output('Geometry', join(energy(T, scars, layers=minf(T.gi('Glow Shells'), 1.0), floor_glow=0.8),
                                  energy(T, motes, layers=0)))
        finish(T)
    return ng


def build_all():
    build_jag()
    build_energy()
    build_path()
    return {
        'primary': build_primary(), 'branches': build_branches(), 'arcs': build_micro_arcs(),
        'sky': build_sky(), 'impact': build_impact(), 'ground': build_ground(), 'shock': build_shock(),
        'sparks': build_sparks(), 'residual': build_residual(),
    }
