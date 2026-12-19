# SPDX-License-Identifier: GPL-3.0-or-later
# Explosion - Geometry Nodes builders. Every element is analytic in time: any frame renders on its own,
# with no simulation cache.
import math
import bpy
from dsl import (Tree, node, out, connect, find_in, math_, vmath, vec, sep, clamp, mix, mapr, smoothstep,
                 noise, rnd, position, index, attr, store, join, switch, layout, expf, maxf, minf, absf,
                 sinf, cosf, sqrtf, gt, lt)

TAU = math.tau
IMPACT = 0.15          # seconds from effect start to the detonation
MATS = {}
GROUPS = {}

# ------------------------------------------------------------------------------------- puff presets
# Each preset drives one analytic emitter: points launched from the origin with exponential drag,
# a buoyant rise, an eased radius curve and a normalised age used by the shaders.
PUFFS = {
    #             count delay      speed       drag      elev        z0    spawn rise radius      grow expand life        shrink end
    'core':      (14, (0.0, 0.03), (1.5, 3.6), (8, 11),  (0.1, 0.9), 0.50, 0.25, 0.0, (0.30, 0.50), 0.025, 0.45, (0.20, 0.32), 0.25, 0.15),
    'fire':      (34, (0.0, 0.08), (4.5, 11.), (3.8, 5.5), (0.10, 0.98), 0.40, 0.25, 1.6, (0.22, 0.66), 0.05, 0.75, (0.65, 1.25), 0.45, 0.25),
    'fire2':     (16, (0.07, 0.45), (6.5, 12.), (4.5, 6.5), (0.25, 1.0), 1.0, 0.85, 2.6, (0.16, 0.32), 0.03, 0.35, (0.22, 0.42), 0.35, 0.2),
    'smoke':     (52, (0.10, 0.42), (2.8, 6.0), (3.4, 4.8), (0.25, 1.0), 0.8, 0.45, 1.35, (0.30, 0.60), 0.25, 0.95, (1.45, 1.95), 0.55, 0.9),
    'ground':    (56, (0.02, 0.10), (6.0, 10.), (3.2, 4.2), (0.0, 0.05), 0.15, 0.55, 0.10, (0.34, 0.60), 0.12, 1.10, (1.1, 1.7), 0.5, 0.9),
    'residual':  (14, (0.55, 1.10), (0.9, 2.2), (1.6, 2.4), (0.55, 1.0), 1.5, 0.45, 0.7, (0.30, 0.54), 0.40, 0.8, (1.45, 1.80), 0.55, 0.9),
}
TRAIL = {'fire': 3, 'fire2': 2}   # extra points per puff, trailing back along the launch direction
SALT = {'core': 11, 'fire': 23, 'fire2': 37, 'smoke': 41, 'ground': 53, 'residual': 67}


def new_group(name):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.is_modifier = False
    GROUPS[name] = ng
    return ng


def finish(T):
    layout(T.ng)


def nearest_sample(points, value, kind='FLOAT'):
    """Value of the nearest point of `points`, evaluated on the geometry being processed."""
    idx = out(node('GeometryNodeSampleNearest', domain='POINT', ins={'Geometry': points, 'Sample Position': position()}))
    return out(node('GeometryNodeSampleIndex', data_type=kind, domain='POINT',
                    ins={'Geometry': points, 'Value': value, 'Index': idx}), 'Value')


def build_puffs(key):
    """Points for one emitter preset. Inputs: Time (s after impact), Seed, Amount (count multiplier),
    Size (radius multiplier), Life (lifetime multiplier)."""
    cnt, dl, sp, dr, el, z0, spawn, rise, rad, grow, expand, life, shrink, end = PUFFS[key]
    ng = new_group('EXP Puffs ' + key)
    with Tree(ng) as T:
        T.socket('Points', 'geo', 'OUTPUT')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Amount', 'float', default=1.0)
        T.socket('Size', 'float', default=1.0)
        T.socket('Life', 'float', default=1.0)
        t = T.gi('Time')
        sd = T.gi('Seed') + SALT[key]
        tr_n = TRAIL.get(key, 0) + 1
        n_ = math_('MAXIMUM', math_('ROUND', T.gi('Amount') * cnt), 0.0) * tr_n
        i = math_('FLOOR', index() / tr_n)          # puff id shared by the head and its tail
        sub_ = index() - i * tr_n                  # 0 = head, 1.. = tail points

        def r(lo, hi, k):
            return rnd(lo, hi, i, sd * 7 + k)
        delay = r(dl[0], dl[1], 1)
        ta = maxf(t - delay, 0.0)
        alive = gt(t, delay)
        phi = r(0.0, TAU, 2) + i * 2.39996
        e = r(el[0], el[1], 3)
        ch = sqrtf(maxf(1.0 - e * e, 0.0))
        dirv = vec(cosf(phi) * ch, sinf(phi) * ch, e)
        v0 = r(sp[0], sp[1], 4)
        k = r(dr[0], dr[1], 5)
        dist = v0 / k * (1.0 - expf(ta * k * -1.0))
        lift = math_('POWER', ta, 1.55) * rise * r(0.6, 1.4, 6)
        hdir = vec(cosf(phi), sinf(phi), 0.0)
        pos = dirv * dist + hdir * (spawn * r(0.3, 1.0, 7)) + vec(0.0, 0.0, z0 * r(0.7, 1.3, 8) + lift)
        # tail: spaced back towards where the puff came from, shrinking, so lobes read as torn
        # streaks of flame rather than round beads
        back = dirv * (dist * 0.16 * r(0.7, 1.3, 12)) + vec(0.0, 0.0, lift * 0.12)
        pos = pos - back * sub_
        lf = r(life[0], life[1], 9) * T.gi('Life')
        a = ta / lf
        R = r(rad[0], rad[1], 10) * T.gi('Size')
        rr = R * (1.0 - expf(ta / -grow)) * (1.0 + a * expand) * (1.0 - smoothstep(shrink, 1.0, a) * (1.0 - end))
        rr = rr * (1.0 - sub_ * 0.2)
        pts = out(node('GeometryNodePoints', ins={'Count': n_, 'Position': pos, 'Radius': rr}), 'Points')
        pts = store(pts, 'age', a)
        pts = store(pts, 'rad', R)
        pts = store(pts, 'vel', dirv * (v0 * expf(ta * k * -1.0)), kind='FLOAT_VECTOR')
        pts = store(pts, 'seed', r(0.0, 1.0, 11))
        dead = math_('MAXIMUM', 1.0 - alive, math_('MAXIMUM', gt(a, 0.999), lt(rr, 0.012)))
        pts = out(node('GeometryNodeDeleteGeometry', domain='POINT', ins={'Geometry': pts, 'Selection': dead}))
        T.output('Points', pts)
        finish(T)
    return ng


def build_blob():
    """Merges puffs into one organic surface: SDF spheres, fillet, mesh, attribute transfer and a
    domain-warped multi-scale displacement that drifts with time."""
    ng = new_group('EXP Blob Mesh')
    with Tree(ng) as T:
        T.socket('Mesh', 'geo', 'OUTPUT')
        T.socket('Points', 'geo')
        T.socket('Time', 'float')
        T.socket('Voxel Size', 'float', default=0.035)
        T.socket('Fillet', 'int', default=3)
        T.socket('Closing', 'float', default=0.12)
        T.socket('Band', 'int', default=6)
        T.socket('Tongues', 'float', default=0.0)
        T.socket('Billow', 'float', default=0.0)
        T.socket('Displace', 'float', default=0.22)
        T.socket('Noise Scale', 'float', default=1.6)
        T.socket('Flow', 'vec', default=(0.0, 0.0, 0.5))
        T.socket('Seed', 'int')
        pts = T.gi('Points')
        rad = out(node('GeometryNodeInputRadius'))
        vs = T.gi('Voxel Size')
        close = T.gi('Closing')
        # morphological closing: grow every puff, re-measure the distance field of the merged shape,
        # then shrink back. Creases between puffs fill in, so the surface reads as one mass, not beads.
        g = out(node('GeometryNodePointsToSDFGrid', ins={'Points': pts, 'Radius': rad + close, 'Voxel Size': vs}))
        m0 = out(node('GeometryNodeGridToMesh', ins={'Grid': g, 'Threshold': 0.0, 'Adaptivity': 0.0}))
        g = out(node('GeometryNodeMeshToSDFGrid', ins={'Mesh': m0, 'Voxel Size': vs, 'Band Width': T.gi('Band')}), 'SDF Grid')
        g = out(node('GeometryNodeSDFGridOffset', ins={'Grid': g, 'Distance': close}))
        g = out(node('GeometryNodeSDFGridMean', ins={'Grid': g, 'Width': 1, 'Iterations': T.gi('Fillet')}))
        m = out(node('GeometryNodeGridToMesh', ins={'Grid': g, 'Threshold': 0.0, 'Adaptivity': 0.0}))
        t = T.gi('Time')
        sdo = T.gi('Seed') * 1.37
        # transfer puff attributes from the nearest point, then blur them over the surface
        for name in ('age', 'rad', 'seed'):
            v = nearest_sample(pts, attr(name))
            v = out(node('GeometryNodeBlurAttribute', data_type='FLOAT', ins={'Value': v, 'Iterations': 4}))
            m = store(m, name, v)
        vv = nearest_sample(pts, attr('vel', 'FLOAT_VECTOR'), 'FLOAT_VECTOR')
        m = store(m, 'vel', vv, kind='FLOAT_VECTOR')
        p = position()
        q = p * T.gi('Noise Scale') - T.gi('Flow') * t + vec(sdo, sdo * 0.7, sdo * 0.3)
        warp = noise(q * 0.5, 1.0, 2.0, 0.5, w=t * 0.3, color=True) - vec(0.5)
        q2 = q + warp * 1.4

        def billow(qq, sc, w, salt):
            vo = node('ShaderNodeTexVoronoi', voronoi_dimensions='4D', feature='SMOOTH_F1',
                      ins={'Vector': qq, 'W': w + salt, 'Scale': sc, 'Smoothness': 0.7, 'Randomness': 1.0})
            return clamp(1.0 - out(vo, 'Distance') * 1.3) ** 1.3
        # one broad warped form, a few soft large lobes and a little fine breakup: no bead-like bumps
        n_big = noise(q2 * 0.8, 1.0, 3.0, 0.5, w=t * 0.4) - 0.5
        lobes = billow(q2, 0.9, t * 0.35, 0.0)
        n_fine = noise(q2 * 4.2, 1.0, 2.0, 0.5, w=t * 1.1 + 3.0) - 0.5
        soft = n_big * 1.1 + lobes * 0.45 + n_fine * 0.06 - 0.2
        b1 = billow(q2, 1.7, t * 0.5, 3.0)
        b2 = billow(q2, 4.0, t * 0.9, 5.0)
        bil = n_big * 0.5 + b1 * 0.7 + b2 * 0.3 + n_fine * 0.12 - 0.38
        lump = mix(soft, bil, T.gi('Billow'))
        nrm = out(node('GeometryNodeInputNormal'))
        amp = T.gi('Displace') * attr('rad')
        _, _, nz = sep(nrm)
        # flame tongues: upward-facing surface is pulled up by a vertically stretched, rising noise
        tq = vec(1.0, 1.0, 0.35) * q - vec(0.0, 0.0, 1.0) * (t * 1.6)
        tongue = clamp(noise(tq * 1.6, 1.0, 2.0, 0.5, w=t * 0.6 + 9.0) - 0.48) * clamp(nz) * T.gi('Tongues')
        swirl = noise(q * 0.7 + vec(9.0, 2.0, 5.0), 1.0, 1.0, 0.5, w=t * 0.45, color=True) - vec(0.5)
        off = nrm * (lump * amp) + swirl * (amp * 1.1) + vec(0.0, 0.0, 1.0) * (tongue * amp * 3.0)
        m = out(node('GeometryNodeSetPosition', ins={'Geometry': m, 'Offset': off}))
        m = store(m, 'lump', lump + tongue * 0.6)
        # cavity: how far the smoothed surface lies outside this point (creases > 0, lobes < 0)
        pb = out(node('GeometryNodeBlurAttribute', data_type='FLOAT_VECTOR', ins={'Value': position(), 'Iterations': 10}))
        nrm2 = out(node('GeometryNodeInputNormal'))
        cav = vmath('DOT_PRODUCT', pb - position(), nrm2) / maxf(attr('rad'), 0.05)
        m = store(m, 'cav', cav * 20.0)
        m = store(m, 'erode', noise(q2 * 0.75 + vec(4.1, 1.3, 2.2), 1.0, 3.0, 0.55, w=t * 0.45 + 7.0))
        m = out(node('GeometryNodeSetShadeSmooth', ins={'Mesh': m}))
        T.output('Mesh', m)
        finish(T)
    return ng


def build_layer(name, keys, mat_key, voxel, fillet, disp, nscale, flow, z_squash=1.0, enabled=True,
                time_offset=0.0, proximity_from=None, volume=False, gradient=0.2, closing=0.12, tongues=0.0, billow=0.0):
    """One renderable element: puff points from `keys`, blob mesh and material. With proximity_from,
    stores `fire_glow`: how strongly the nearest hot puff lights this surface."""
    ng = new_group('EXP ' + name)
    with Tree(ng) as T:
        T.socket('Geometry', 'geo', 'OUTPUT')
        T.socket('Geometry', 'geo')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Amount', 'float', default=1.0)
        T.socket('Size', 'float', default=1.0)
        T.socket('Life', 'float', default=1.0)
        T.socket('Enabled', 'bool', default=True)
        t = T.gi('Time') - (IMPACT + time_offset)
        pts = []
        for k in keys:
            pts.append(out(node('GeometryNodeGroup', node_tree=GROUPS['EXP Puffs ' + k],
                                ins={'Time': t, 'Seed': T.gi('Seed'), 'Amount': T.gi('Amount'),
                                     'Size': T.gi('Size'), 'Life': T.gi('Life')})))
        p = pts[0] if len(pts) == 1 else join(*pts)
        m = out(node('GeometryNodeGroup', node_tree=GROUPS['EXP Blob Mesh'],
                     ins={'Points': p, 'Time': t, 'Voxel Size': voxel, 'Fillet': fillet, 'Displace': disp,
                          'Noise Scale': nscale, 'Flow': flow, 'Seed': T.gi('Seed'),
                          'Closing': closing, 'Band': int(math.ceil(closing / voxel)) + 4, 'Tongues': tongues,
                          'Billow': billow}))
        if z_squash != 1.0:
            m = out(node('GeometryNodeTransform', ins={'Geometry': m, 'Scale': (1.0, 1.0, z_squash)}))
        heat = None
        if proximity_from:
            hot = []
            for k in proximity_from:
                hot.append(out(node('GeometryNodeGroup', node_tree=GROUPS['EXP Puffs ' + k],
                                    ins={'Time': t, 'Seed': T.gi('Seed'), 'Amount': T.gi('Amount'),
                                         'Size': T.gi('Size'), 'Life': T.gi('Life')})))
            hp = hot[0] if len(hot) == 1 else join(*hot)
            d = vmath('DISTANCE', position(), nearest_sample(hp, position(), 'FLOAT_VECTOR'))
            hr = nearest_sample(hp, out(node('GeometryNodeInputRadius')))
            ha = nearest_sample(hp, attr('age'))
            heat = clamp(1.0 - ha * 1.15) * expf(maxf(d - hr, 0.0) * -2.6) * gt(hr, 0.001)
        if volume:
            # soft-edged density from the billowed surface; age and fire glow become extra grids
            dens = out(node('GeometryNodeMeshToDensityGrid', ins={'Mesh': m, 'Density': 1.0,
                                                                    'Voxel Size': voxel, 'Gradient Width': gradient}))
            ftg = node('GeometryNodeFieldToGrid', data_type='FLOAT')
            names = ['age'] + (['fire_glow'] if heat is not None else [])
            for nm in names:
                ftg.grid_items.new('FLOAT', nm)
            connect(find_in(ftg, 'Topology'), dens)
            connect(find_in(ftg, 'age'), nearest_sample(p, attr('age')))
            if heat is not None:
                connect(find_in(ftg, 'fire_glow'), heat)
            vol = out(node('GeometryNodeStoreNamedGrid', data_type='FLOAT',
                           ins={'Volume': join(), 'Name': 'density', 'Grid': dens}))
            for nm in names:
                vol = out(node('GeometryNodeStoreNamedGrid', data_type='FLOAT',
                               ins={'Volume': vol, 'Name': nm, 'Grid': out(ftg, nm)}))
            m = vol
        elif heat is not None:
            heat = out(node('GeometryNodeBlurAttribute', data_type='FLOAT', ins={'Value': heat, 'Iterations': 4}))
            m = store(m, 'fire_glow', heat)
        m = out(node('GeometryNodeSetMaterial', ins={'Geometry': m, 'Material': MATS[mat_key]}))
        m = switch(T.gi('Enabled'), join(), m)
        T.output('Geometry', m)
        finish(T)
    return ng


def build_all():
    for k in PUFFS:
        build_puffs(k)
    build_blob()
    G = {}
    G['core'] = build_layer('Core', ['core'], 'fire_vol', 0.035, 2, 0.6, 1.0, (0, 0, 0.4), closing=0.15,
                            volume=True, gradient=0.3)
    G['fire'] = build_layer('Primary Fire', ['fire'], 'fire_vol', 0.04, 2, 1.05, 0.7, (0, 0, 0.9), closing=0.22,
                            tongues=0.7, volume=True, gradient=0.4)
    G['fire2'] = build_layer('Secondary Fire', ['fire2'], 'fire_vol', 0.04, 2, 0.8, 0.95, (0, 0, 1.4), closing=0.1,
                             tongues=0.6, volume=True, gradient=0.35)
    G['smoke'] = build_layer('Main Smoke', ['smoke'], 'smoke', 0.045, 2, 0.55, 1.15, (0, 0, 0.45),
                             proximity_from=['fire', 'core'], volume=True, gradient=0.35, closing=0.1, billow=1.0)
    G['ground'] = build_layer('Ground Smoke', ['ground'], 'smoke_ground', 0.05, 2, 0.55, 1.6, (0, 0, 0.15),
                              z_squash=0.7, proximity_from=['fire'], volume=True, gradient=0.35, closing=0.08, billow=1.0)
    G['residual'] = build_layer('Residual Smoke', ['residual'], 'smoke', 0.055, 2, 0.5, 1.1, (0, 0, 0.4),
                                volume=True, gradient=0.5, closing=0.1, billow=1.0)
    return G


# ------------------------------------------------------------------------------------- distortion meshes
# These meshes are never seen by the camera. They render in their own view layers and write a
# screen-space displacement (AOV "dist") that the compositor applies to the beauty pass.
def shock_env(t, falloff):
    """Strength of the refraction front: snaps on at the detonation, decays, and reaches zero smoothly."""
    tr = t - IMPACT
    return smoothstep(0.0, 0.03, tr) * expf(maxf(tr, 0.0) * falloff * -2.4) * (1.0 - smoothstep(0.42, 0.72, tr))


def shock_radius(t, scale):
    tr = maxf(t - IMPACT, 0.0)
    return (1.0 - expf(tr * -6.5)) * 6.0 * scale + 0.15


def build_shock_dome():
    ng = new_group('EXP Shockwave Distortion')
    with Tree(ng) as T:
        T.socket('Geometry', 'geo', 'OUTPUT')
        T.socket('Geometry', 'geo')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Scale', 'float', default=1.0)
        T.socket('Noise', 'float', default=1.0)
        T.socket('Falloff', 'float', default=1.0)
        T.socket('Enabled', 'bool', default=True)
        t = T.gi('Time')
        env = shock_env(t, T.gi('Falloff'))
        R = shock_radius(t, T.gi('Scale'))
        m = out(node('GeometryNodeMeshUVSphere', ins={'Segments': 128, 'Rings': 64, 'Radius': 1.0}), 'Mesh')
        px, py, pz = sep(position())
        m = out(node('GeometryNodeDeleteGeometry', domain='POINT', ins={'Geometry': m, 'Selection': lt(pz, -0.05)}))
        p = position()
        sd = T.gi('Seed') * 0.71
        wob = noise(p * 1.3 + vec(sd, 0.0, 0.0), 1.0, 2.0, 0.5, w=t * 2.0) - 0.5
        px, py, pz = sep(p)
        q = vec(px, py, maxf(pz, 0.0) * 0.82) * (R * (1.0 + wob * 0.16 * T.gi('Noise')))
        m = out(node('GeometryNodeSetPosition', ins={'Geometry': m, 'Position': q}))
        m = store(m, 'env', env)
        m = out(node('GeometryNodeSetShadeSmooth', ins={'Mesh': m}))
        m = out(node('GeometryNodeSetMaterial', ins={'Geometry': m, 'Material': MATS['dist_shock']}))
        on = math_('MULTIPLY', T.gi('Enabled'), gt(env, 0.0005))
        T.output('Geometry', switch(on, join(), m))
        finish(T)
    return ng


def build_ground_ripple():
    ng = new_group('EXP Shockwave Ground Ripple')
    with Tree(ng) as T:
        T.socket('Geometry', 'geo', 'OUTPUT')
        T.socket('Geometry', 'geo')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Scale', 'float', default=1.0)
        T.socket('Width', 'float', default=1.0)
        T.socket('Falloff', 'float', default=1.0)
        T.socket('Enabled', 'bool', default=True)
        t = T.gi('Time')
        env = shock_env(t, T.gi('Falloff'))
        R = shock_radius(t, T.gi('Scale'))
        g = node('GeometryNodeMeshGrid', ins={'Size X': 1.0, 'Size Y': 1.0, 'Vertices X': 256, 'Vertices Y': 14})
        uv = out(g, 'UV Map')
        u, v, _ = sep(uv)
        ang = u * math.tau
        across = (v - 0.5) * 2.0
        half = (0.35 + R * 0.09) * T.gi('Width')
        rad = R * 0.98 + across * half
        pos = vec(cosf(ang) * rad, sinf(ang) * rad, 0.012)
        m = out(node('GeometryNodeSetPosition', ins={'Geometry': out(g, 'Mesh'), 'Position': pos}))
        m = store(m, 'env', env)
        m = store(m, 'across', across)
        m = store(m, 'ang', ang)
        m = out(node('GeometryNodeMergeByDistance', ins={'Geometry': m, 'Distance': 0.0005}))
        m = out(node('GeometryNodeSetMaterial', ins={'Geometry': m, 'Material': MATS['dist_ripple']}))
        on = math_('MULTIPLY', T.gi('Enabled'), gt(env, 0.0005))
        T.output('Geometry', switch(on, join(), m))
        finish(T)
    return ng


def heat_env(t, duration):
    return smoothstep(IMPACT + 0.02, IMPACT + 0.18, t) * (1.0 - smoothstep(0.55, 0.55 + 1.6 * duration, t))


def build_heat():
    """Coarse inflated shell around the fire puffs plus a rising plume. The compositor removes the part
    that covers the fire itself, so only the air around and above the flames shimmers. The shell is
    rebuilt from the puff points at a coarse voxel size, so it costs almost nothing."""
    ng = new_group('EXP Heat Distortion')
    with Tree(ng) as T:
        T.socket('Geometry', 'geo', 'OUTPUT')
        T.socket('Geometry', 'geo')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Size', 'float', default=1.0)
        T.socket('Life', 'float', default=1.0)
        T.socket('Spread', 'float', default=0.75)
        T.socket('Duration', 'float', default=1.0)
        T.socket('Enabled', 'bool', default=True)
        t = T.gi('Time')
        env = heat_env(t, T.gi('Duration'))
        pts = out(node('GeometryNodeGroup', node_tree=GROUPS['EXP Puffs fire'],
                       ins={'Time': t - IMPACT, 'Seed': T.gi('Seed'), 'Size': T.gi('Size'), 'Life': T.gi('Life')}))
        rad = out(node('GeometryNodeInputRadius'))
        g = out(node('GeometryNodePointsToSDFGrid', ins={'Points': pts, 'Radius': rad + T.gi('Spread'), 'Voxel Size': 0.09}))
        shell = out(node('GeometryNodeGridToMesh', ins={'Grid': g, 'Threshold': 0.0, 'Adaptivity': 0.0}))
        shell = store(shell, 'plume', 0.0)
        cone = out(node('GeometryNodeMeshCone', ins={'Vertices': 64, 'Side Segments': 12, 'Radius Top': 0.7,
                                                       'Radius Bottom': 1.9, 'Depth': 3.4}), 'Mesh')
        cone = out(node('GeometryNodeTransform', ins={'Geometry': cone, 'Translation': (0.0, 0.0, 2.4)}))
        cx, cy, cz = sep(position())
        cone = store(cone, 'plume', 1.0)
        cone = store(cone, 'hv', clamp((cz - 0.7) / 3.4))
        m = join(shell, cone)
        m = store(m, 'env', env)
        m = out(node('GeometryNodeSetShadeSmooth', ins={'Mesh': m}))
        m = out(node('GeometryNodeSetMaterial', ins={'Geometry': m, 'Material': MATS['dist_heat']}))
        on = math_('MULTIPLY', T.gi('Enabled'), gt(env, 0.0005))
        T.output('Geometry', switch(on, join(), m))
        finish(T)
    return ng


def build_distortion():
    return {'shock': build_shock_dome(), 'ripple': build_ground_ripple(), 'heat': build_heat()}


# ------------------------------------------------------------------------------------- ground shockwave
def build_ground_shock():
    """Visible blast ring hugging the floor: a sharp leading ring and a fainter trailing ring, both
    broken into irregular arcs that thin out as they travel."""
    ng = new_group('EXP Ground Shockwave')
    with Tree(ng) as T:
        T.socket('Geometry', 'geo', 'OUTPUT')
        T.socket('Geometry', 'geo')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Scale', 'float', default=1.0)
        T.socket('Intensity', 'float', default=1.0)
        T.socket('Enabled', 'bool', default=True)
        t = T.gi('Time')
        tr = maxf(t - IMPACT, 0.0)
        env = smoothstep(0.0, 0.02, t - IMPACT) * (1.0 - smoothstep(0.10, 0.62, tr)) * T.gi('Intensity')
        R = (1.0 - expf(tr * -4.8)) * 4.3 * T.gi('Scale') + 0.25
        rings = []
        for ring, (rf, wd, verts, seg) in enumerate(((1.0, 0.05, 384, 4.2), (0.84, 0.16, 256, 3.0))):
            g = node('GeometryNodeMeshGrid', ins={'Size X': 1.0, 'Size Y': 1.0, 'Vertices X': verts, 'Vertices Y': 6})
            u, v, _ = sep(out(g, 'UV Map'))
            ang = u * TAU
            across = (v - 0.5) * 2.0
            half = (wd + R * 0.02 * (1 + ring)) * T.gi('Scale') ** 0.5
            rad = R * rf + across * half * (1.0 + (noise(vec(cosf(ang) * 4.0, sinf(ang) * 4.0, t * 3.0 + ring), 1.0, 1.0, 0.5) - 0.5))
            pos = vec(cosf(ang) * rad, sinf(ang) * rad, 0.014 + ring * 0.002)
            m = out(node('GeometryNodeSetPosition', ins={'Geometry': out(g, 'Mesh'), 'Position': pos}))
            m = store(m, 'across', across)
            m = store(m, 'ring', float(ring))
            sd = T.gi('Seed') * 0.37 + ring * 3.0
            brk = noise(vec(cosf(ang) * seg, sinf(ang) * seg, sd + tr * 2.0), 1.0, 2.0, 0.55)
            m = store(m, 'brk', brk)
            # arcs separate as the ring expands: the gap threshold rises with time
            cut = lt(brk, 0.38 + smoothstep(0.0, 0.4, tr) * 0.2)
            m = out(node('GeometryNodeDeleteGeometry', domain='POINT', ins={'Geometry': m, 'Selection': cut}))
            rings.append(m)
        m = join(*rings)
        m = store(m, 'env', env)
        m = out(node('GeometryNodeSetMaterial', ins={'Geometry': m, 'Material': MATS['ground_shock']}))
        on = math_('MULTIPLY', T.gi('Enabled'), gt(env, 0.001))
        T.output('Geometry', switch(on, join(), m))
        finish(T)
    return ng


# ------------------------------------------------------------------------------------- particles
def ballistic(t0, dirv, v0, k, g):
    """Position offset and velocity after t0 seconds with linear drag k and gravity g."""
    e = expf(t0 * k * -1.0)
    dist = (1.0 - e) / k
    fall = (t0 / k - (1.0 - e) / (k * k)) * g
    pos = dirv * (v0 * dist) - vec(0.0, 0.0, 1.0) * fall
    vel = dirv * (v0 * e) - vec(0.0, 0.0, 1.0) * ((1.0 - e) / k * g)
    return pos, vel


EMBER_TIERS = (
    # name     count delay        speed         drag        grav  elev         life        len    width  rise  bright      shape
    ('streak',   38, (0.0, 0.05), (10.0, 18.0), (1.6, 2.4), 6.0, (0.05, 0.95), (0.40, 0.95), 0.034, 0.020, 0.0, (0.8, 1.5), 'streak'),
    ('spark',    80, (0.02, 0.22), (4.0, 10.0), (1.8, 3.0), 4.5, (0.0, 1.0),  (0.55, 1.4),  0.020, 0.014, 0.0, (0.5, 1.2), 'streak'),
    ('glint',   110, (0.0, 0.35), (1.5, 6.0),  (2.5, 4.0), 1.5, (-0.2, 1.0), (0.18, 0.5),  0.004, 0.007, 0.4, (0.3, 0.9), 'dot'),
    ('flake',    14, (0.03, 0.2), (3.0, 7.0),  (2.0, 3.0), 2.2, (0.2, 1.0),  (0.9, 1.6),   0.0,   0.05,  0.3, (0.25, 0.5), 'flake'),
    ('residual', 40, (0.45, 1.6), (0.3, 1.4),  (1.0, 1.6), -0.6, (0.4, 1.0), (0.9, 1.8),   0.006, 0.010, 1.0, (0.4, 1.0), 'dot'),
)


def ember_shape(kind):
    ico = out(node('GeometryNodeMeshIcoSphere', ins={'Radius': 1.0, 'Subdivisions': 2 if kind != 'flake' else 1}), 'Mesh')
    if kind == 'flake':
        # flat, irregular chip that tumbles
        ico = out(node('GeometryNodeSetPosition', ins={'Geometry': ico,
                  'Offset': (noise(position() * 1.7, 1.0, 1.0, 0.5, color=True) - vec(0.5)) * 0.7}))
        ico = out(node('GeometryNodeTransform', ins={'Geometry': ico, 'Scale': (1.0, 0.7, 0.18)}))
    _, _, z = sep(position())
    ico = store(ico, 'lz', z if kind == 'streak' else z * 0.0 + 1.0)
    if kind != 'flake':
        ico = out(node('GeometryNodeSetShadeSmooth', ins={'Mesh': ico}))
    return out(node('GeometryNodeSetMaterial', ins={'Geometry': ico, 'Material': MATS['ember']}))


def build_embers():
    ng = new_group('EXP Embers')
    with Tree(ng) as T:
        T.socket('Geometry', 'geo', 'OUTPUT')
        T.socket('Geometry', 'geo')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Amount', 'float', default=1.0)
        T.socket('Life', 'float', default=1.0)
        T.socket('Enabled', 'bool', default=True)
        t = T.gi('Time') - IMPACT
        shapes = {k: ember_shape(k) for k in ('streak', 'dot', 'flake')}
        parts = []
        for ti, (nm, cnt, dl, sp, dr, grav, el, life, ln, wd, rise, br, kind) in enumerate(EMBER_TIERS):
            i = index()
            sd = T.gi('Seed') * 13 + ti * 101

            def r(lo, hi, k):
                return rnd(lo, hi, i, sd + k)
            n_ = math_('ROUND', T.gi('Amount') * cnt)
            delay = r(dl[0], dl[1], 1)
            ta = maxf(t - delay, 0.0)
            phi = r(0.0, TAU, 2)
            e = r(el[0], el[1], 3)
            ch = sqrtf(maxf(1.0 - e * e, 0.0))
            dirv = vec(cosf(phi) * ch, sinf(phi) * ch, e)
            # speed skewed towards slow: few very fast sparks, many slower ones
            u = r(0.0, 1.0, 4)
            v0 = sp[0] + (sp[1] - sp[0]) * u * u
            k = r(dr[0], dr[1], 5)
            off, vel = ballistic(ta, dirv, v0, k, grav)
            start = vec(cosf(phi) * r(0.1, 0.7, 6), sinf(phi) * r(0.1, 0.7, 6), r(0.3, 1.2, 7) + rise * r(0.5, 1.6, 8))
            wob = (noise(vec(i * 0.37, sd * 0.1, ta * 1.5), 1.0, 1.0, 0.5, color=True) - vec(0.5)) * (rise * 0.7)
            p = start + off + wob
            px, py, pz = sep(p)
            p = vec(px, py, maxf(pz, 0.02))
            lf = r(life[0], life[1], 9) * T.gi('Life')
            a = ta / lf
            pts = out(node('GeometryNodePoints', ins={'Count': n_, 'Position': p}), 'Points')
            pts = store(pts, 'age', a)
            pts = store(pts, 'tier', float(ti))
            pts = store(pts, 'flick', r(0.0, 1.0, 10))
            pts = store(pts, 'bright', r(br[0], br[1], 12))
            pts = store(pts, 'hue', r(-0.14, 0.10, 13))
            speed = vmath('LENGTH', vel)
            W = wd * r(0.45, 1.6, 11) * (1.0 - smoothstep(0.55, 1.0, a) * 0.85)
            if kind == 'streak':
                # length follows speed with a per-particle trail factor, so lengths differ widely
                L = maxf(speed * ln * r(0.35, 1.8, 14), W * 1.3)
                rot = out(node('FunctionNodeAlignRotationToVector', axis='Z', ins={'Vector': vel}))
                scale = vec(W, W, L)
            elif kind == 'flake':
                spin = vec(r(-1, 1, 15), r(-1, 1, 16), r(-1, 1, 17)) * (ta * r(4.0, 11.0, 18))
                rot = out(node('FunctionNodeEulerToRotation', ins={'Euler': spin + vec(r(0, 6, 19), r(0, 6, 20), 0.0)}))
                scale = vec(W, W, W)
            else:
                rot = out(node('FunctionNodeEulerToRotation', ins={'Euler': vec(0.0, 0.0, 0.0)}))
                scale = vec(W, W, W)
            dead = math_('MAXIMUM', lt(t, delay), gt(a, 1.0))
            pts = out(node('GeometryNodeDeleteGeometry', domain='POINT', ins={'Geometry': pts, 'Selection': dead}))
            inst = out(node('GeometryNodeInstanceOnPoints', ins={'Points': pts, 'Instance': shapes[kind], 'Rotation': rot,
                                                                   'Scale': scale}))
            parts.append(inst)
        T.output('Geometry', switch(T.gi('Enabled'), join(), join(*parts)))
        finish(T)
    return ng


def build_fragments():
    """Short-lived golden shards thrown out by the detonation: abstract energy, not debris."""
    ng = new_group('EXP Energy Fragments')
    with Tree(ng) as T:
        T.socket('Geometry', 'geo', 'OUTPUT')
        T.socket('Geometry', 'geo')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Amount', 'float', default=1.0)
        T.socket('Enabled', 'bool', default=True)
        t = T.gi('Time') - IMPACT
        shard = out(node('GeometryNodeMeshCone', fill_type='TRIANGLE_FAN',
                         ins={'Vertices': 3, 'Side Segments': 1, 'Radius Top': 0.0, 'Radius Bottom': 1.0, 'Depth': 2.0}), 'Mesh')
        shard = out(node('GeometryNodeSetMaterial', ins={'Geometry': shard, 'Material': MATS['fragment']}))
        i = index()
        sd = T.gi('Seed') * 17 + 5

        def r(lo, hi, k):
            return rnd(lo, hi, i, sd + k)
        n_ = math_('ROUND', T.gi('Amount') * 18)
        delay = r(0.0, 0.04, 1)
        ta = maxf(t - delay, 0.0)
        phi = r(0.0, TAU, 2)
        e = r(0.05, 0.85, 3)
        ch = sqrtf(maxf(1.0 - e * e, 0.0))
        dirv = vec(cosf(phi) * ch, sinf(phi) * ch, e)
        off, vel = ballistic(ta, dirv, r(10.0, 16.0, 4), r(3.5, 5.0, 5), 3.0)
        p = vec(0.0, 0.0, 0.6) + off
        lf = r(0.30, 0.55, 6)
        a = ta / lf
        pts = out(node('GeometryNodePoints', ins={'Count': n_, 'Position': p}), 'Points')
        pts = store(pts, 'age', a)
        pts = store(pts, 'flick', r(0.0, 1.0, 7))
        spin = vec(r(-1, 1, 8), r(-1, 1, 9), r(-1, 1, 10)) * (ta * r(8.0, 20.0, 11))
        base = out(node('FunctionNodeAlignRotationToVector', axis='Z', ins={'Vector': vel}))
        rot = out(node('FunctionNodeRotateRotation', rotation_space='LOCAL',
                       ins={'Rotation': base, 'Rotate By': out(node('FunctionNodeEulerToRotation', ins={'Euler': spin}))}))
        sz = r(0.05, 0.13, 12) * (1.0 - smoothstep(0.4, 1.0, a))
        dead = math_('MAXIMUM', lt(t, delay), gt(a, 1.0))
        pts = out(node('GeometryNodeDeleteGeometry', domain='POINT', ins={'Geometry': pts, 'Selection': dead}))
        inst = out(node('GeometryNodeInstanceOnPoints', ins={'Points': pts, 'Instance': shard, 'Rotation': rot,
                                                               'Scale': vec(sz * 0.45, sz * 0.45, sz * 1.6)}))
        T.output('Geometry', switch(T.gi('Enabled'), join(), inst))
        finish(T)
    return ng


def build_anticipation():
    """0.00-0.15 s: thin streaks drawn into the centre and a small flickering seed of light."""
    ng = new_group('EXP Energy Anticipation')
    with Tree(ng) as T:
        T.socket('Geometry', 'geo', 'OUTPUT')
        T.socket('Geometry', 'geo')
        T.socket('Time', 'float')
        T.socket('Seed', 'int')
        T.socket('Enabled', 'bool', default=True)
        t = T.gi('Time')
        shape = ember_shape('streak')
        i = index()
        sd = T.gi('Seed') * 7 + 900

        def r(lo, hi, k):
            return rnd(lo, hi, i, sd + k)
        start = r(0.0, 0.06, 1)
        u = clamp((t - start) / (IMPACT - start))
        rr = (1.0 - u * u) * r(0.9, 1.9, 2)
        phi = r(0.0, TAU, 3)
        e = r(-0.1, 0.8, 4)
        ch = sqrtf(maxf(1.0 - e * e, 0.0))
        dirv = vec(cosf(phi) * ch, sinf(phi) * ch, e)
        ctr = vec(0.0, 0.0, 0.5)
        p = ctr + dirv * rr
        pts = out(node('GeometryNodePoints', ins={'Count': 26, 'Position': p}), 'Points')
        pts = store(pts, 'age', 1.0 - u * 0.6)
        pts = store(pts, 'tier', 0.0)
        pts = store(pts, 'flick', r(0.0, 1.0, 5))
        pts = store(pts, 'bright', r(0.5, 1.3, 6))
        pts = store(pts, 'hue', 0.05)
        dead = math_('MAXIMUM', lt(t, start), gt(u, 0.98))
        pts = out(node('GeometryNodeDeleteGeometry', domain='POINT', ins={'Geometry': pts, 'Selection': dead}))
        rot = out(node('FunctionNodeAlignRotationToVector', axis='Z', ins={'Vector': dirv * -1.0}))
        L = 0.08 + u * 0.35
        inst = out(node('GeometryNodeInstanceOnPoints', ins={'Points': pts, 'Instance': shape, 'Rotation': rot,
                                                               'Scale': vec(0.012, 0.012, L)}))
        seed_r = (0.04 + smoothstep(0.0, IMPACT, t) * 0.16) * (1.0 + sinf(t * 140.0) * 0.12)
        orb = out(node('GeometryNodeMeshIcoSphere', ins={'Radius': 1.0, 'Subdivisions': 3}), 'Mesh')
        orb = out(node('GeometryNodeTransform', ins={'Geometry': orb, 'Translation': (0.0, 0.0, 0.5), 'Scale': vec(seed_r)}))
        orb = store(orb, 'age', 0.0)
        orb = out(node('GeometryNodeSetMaterial', ins={'Geometry': orb, 'Material': MATS['seed']}))
        orb = out(node('GeometryNodeSetShadeSmooth', ins={'Mesh': orb}))
        g = join(inst, orb)
        on = math_('MULTIPLY', T.gi('Enabled'), lt(t, IMPACT + 0.02))
        T.output('Geometry', switch(on, join(), g))
        finish(T)
    return ng


def build_secondary():
    return {'gshock': build_ground_shock(), 'embers': build_embers(), 'frags': build_fragments(),
            'antic': build_anticipation()}
