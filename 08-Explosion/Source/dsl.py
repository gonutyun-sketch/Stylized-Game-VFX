# SPDX-License-Identifier: GPL-3.0-or-later
# Explosion - small helper layer that writes Blender node trees from Python.
import ast
import math
import bpy

_T = []  # stack of active trees


def cur():
    return _T[-1]


class Tree:
    """Wraps a node tree. Use `with Tree(ng):` so expressions build into it."""

    def __init__(self, ng):
        self.ng = ng
        self.nodes = ng.nodes
        self.links = ng.links
        self._gi = None
        self._go = None

    def __enter__(self):
        _T.append(self)
        return self

    def __exit__(self, *a):
        _T.pop()

    # ---- interface -------------------------------------------------------------------
    def socket(self, name, kind, io='INPUT', default=None, lo=None, hi=None, desc=''):
        types = {'geo': 'NodeSocketGeometry', 'float': 'NodeSocketFloat', 'int': 'NodeSocketInt',
                 'bool': 'NodeSocketBool', 'vec': 'NodeSocketVector', 'mat': 'NodeSocketMaterial',
                 'color': 'NodeSocketColor', 'shader': 'NodeSocketShader', 'object': 'NodeSocketObject'}
        s = self.ng.interface.new_socket(name, in_out=io, socket_type=types[kind])
        if desc:
            s.description = desc
        if default is not None and hasattr(s, 'default_value'):
            s.default_value = default
        if lo is not None and hasattr(s, 'min_value'):
            s.min_value = lo
        if hi is not None and hasattr(s, 'max_value'):
            s.max_value = hi
        return s

    def gi(self, name):
        if self._gi is None:
            self._gi = self.nodes.new('NodeGroupInput')
        return V(self._gi.outputs[name])

    def output(self, name, value):
        if self._go is None:
            self._go = self.nodes.new('NodeGroupOutput')
            self._go.is_active_output = True
        connect(self._go.inputs[name], value)


def find_in(n, key):
    if isinstance(key, int):
        return n.inputs[key]
    for s in n.inputs:
        if (s.name == key or s.identifier == key) and not s.is_unavailable:
            return s
    for s in n.inputs:
        if s.name == key or s.identifier == key:
            return s
    raise KeyError(f'{n.bl_idname} has no input {key}: {[s.name for s in n.inputs]}')


def find_out(n, key=0):
    if isinstance(key, int):
        avail = [s for s in n.outputs if not s.is_unavailable]
        return avail[key]
    for s in n.outputs:
        if s.name == key and not s.is_unavailable:
            return s
    raise KeyError(f'{n.bl_idname} has no output {key}: {[s.name for s in n.outputs]}')


def connect(sock, value):
    t = cur()
    if isinstance(value, V):
        t.links.new(value.s, sock)
    elif isinstance(value, bpy.types.NodeSocket):
        t.links.new(value, sock)
    elif isinstance(value, bpy.types.Node):
        t.links.new(find_out(value, 0), sock)
    elif value is None:
        return
    else:
        if sock.type == 'INT':
            value = int(value)
        elif sock.type == 'VECTOR' and isinstance(value, (int, float)):
            value = (value, value, value)
        elif sock.type == 'RGBA' and len(value) == 3:
            value = (*value, 1.0)
        sock.default_value = value


def node(kind, ins=None, label=None, **props):
    t = cur()
    n = t.nodes.new(kind)
    for k, v in props.items():
        setattr(n, k, v)
    if ins:
        for k, v in ins.items():
            connect(find_in(n, k), v)
    if label:
        n.label = label
    return n


def out(n, key=0):
    return V(find_out(n, key))


def group(ng, ins=None, label=None):
    n = node('GeometryNodeGroup' if cur().ng.bl_idname == 'GeometryNodeTree' else 'ShaderNodeGroup', node_tree=ng)
    if ins:
        for k, v in ins.items():
            connect(find_in(n, k), v)
    if label:
        n.label = label
    return n


def _isvec(x):
    if isinstance(x, V):
        return x.s.type in ('VECTOR', 'RGBA')
    return isinstance(x, (tuple, list))


def _shader_tree():
    return cur().ng.bl_idname == 'ShaderNodeTree'


def math_(op, *args, clamp=False):
    n = node('ShaderNodeMath', operation=op, use_clamp=clamp)
    for i, a in enumerate(args):
        connect(n.inputs[i], a)
    return V(n.outputs[0])


def vmath(op, *args, scale=None):
    n = node('ShaderNodeVectorMath', operation=op)
    for i, a in enumerate(args):
        connect(n.inputs[i], a)
    if scale is not None:
        connect(find_in(n, 'Scale'), scale)
    return V(find_out(n, 'Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector'))


def vec(x, y=None, z=None):
    if y is None:
        y = z = x
    n = node('ShaderNodeCombineXYZ')
    for i, a in enumerate((x, y, z)):
        connect(n.inputs[i], a)
    return V(n.outputs[0])


def sep(v):
    n = node('ShaderNodeSeparateXYZ')
    connect(n.inputs[0], v)
    return V(n.outputs[0]), V(n.outputs[1]), V(n.outputs[2])


def _bin(a, b, op):
    if _isvec(a) or _isvec(b):
        if op == 'MULTIPLY' and not _isvec(b):
            return vmath('SCALE', a, scale=b)
        if op == 'MULTIPLY' and not _isvec(a):
            return vmath('SCALE', b, scale=a)
        if op == 'DIVIDE' and not _isvec(b):
            return vmath('SCALE', a, scale=math_('DIVIDE', 1.0, b))
        if not _isvec(a):
            a = vec(a)
        if not _isvec(b):
            b = vec(b)
        return vmath(op, a, b)
    return math_(op, a, b)


class V:
    __slots__ = ('s',)

    def __init__(self, s):
        self.s = s

    def __add__(a, b): return _bin(a, b, 'ADD')
    def __radd__(a, b): return _bin(b, a, 'ADD')
    def __sub__(a, b): return _bin(a, b, 'SUBTRACT')
    def __rsub__(a, b): return _bin(b, a, 'SUBTRACT')
    def __mul__(a, b): return _bin(a, b, 'MULTIPLY')
    def __rmul__(a, b): return _bin(b, a, 'MULTIPLY')
    def __truediv__(a, b): return _bin(a, b, 'DIVIDE')
    def __rtruediv__(a, b): return _bin(b, a, 'DIVIDE')
    def __pow__(a, b): return math_('POWER', a, b)
    def __rpow__(a, b): return math_('POWER', b, a)
    def __neg__(a): return a * -1.0
    def __mod__(a, b): return math_('FLOORED_MODULO', a, b)


# ---- scalar helpers ---------------------------------------------------------------------
def floor(x): return math_('FLOOR', x)
def fract(x): return math_('FRACT', x)
def absf(x): return math_('ABSOLUTE', x)
def sinf(x): return math_('SINE', x)
def cosf(x): return math_('COSINE', x)
def expf(x): return math_('EXPONENT', x)
def sqrtf(x): return math_('SQRT', x)
def maxf(a, b): return math_('MAXIMUM', a, b)
def minf(a, b): return math_('MINIMUM', a, b)
def clamp(x, a=0.0, b=1.0): return math_('MINIMUM', math_('MAXIMUM', x, a), b)
def lt(a, b): return math_('LESS_THAN', a, b)
def gt(a, b): return math_('GREATER_THAN', a, b)
def mix(a, b, f): return a + (b - a) * f


def mapr(x, a, b, c=0.0, d=1.0, interp='LINEAR', clamp_=True):
    n = node('ShaderNodeMapRange', interpolation_type=interp, clamp=clamp_)
    for k, v in (('Value', x), ('From Min', a), ('From Max', b), ('To Min', c), ('To Max', d)):
        connect(find_in(n, k), v)
    return V(find_out(n, 'Result'))


def smoothstep(a, b, x):
    return mapr(x, a, b, 0.0, 1.0, 'SMOOTHSTEP')


def rnd(lo, hi, id_, seed, kind='FLOAT'):
    n = node('FunctionNodeRandomValue', data_type=kind)
    if kind == 'BOOLEAN':
        connect(find_in(n, 'Probability'), lo)
    else:
        connect(find_in(n, 'Min'), lo)
        connect(find_in(n, 'Max'), hi)
    connect(find_in(n, 'ID'), id_)
    connect(find_in(n, 'Seed'), seed)
    return V(find_out(n, 'Value'))


def noise(vec_, scale=1.0, detail=0.0, rough=0.5, w=None, color=False, distortion=0.0):
    n = node('ShaderNodeTexNoise', noise_dimensions='4D' if w is not None else '3D')
    connect(find_in(n, 'Vector'), vec_)
    connect(find_in(n, 'Scale'), scale)
    connect(find_in(n, 'Detail'), detail)
    connect(find_in(n, 'Roughness'), rough)
    connect(find_in(n, 'Distortion'), distortion)
    if w is not None:
        connect(find_in(n, 'W'), w)
    return V(find_out(n, 'Color' if color else 'Factor'))


# ---- geometry field inputs --------------------------------------------------------------
def position(): return out(node('GeometryNodeInputPosition'))
def index(): return out(node('GeometryNodeInputIndex'))
def spline_factor(): return out(node('GeometryNodeSplineParameter'), 'Factor')
def spline_len(): return out(node('GeometryNodeSplineLength'), 'Length')
def tangent(): return vmath('NORMALIZE', out(node('GeometryNodeInputTangent')))
def curve_index(): return out(node('GeometryNodeCurveOfPoint'), 'Curve Index')
def attr(name, kind='FLOAT'): return out(node('GeometryNodeInputNamedAttribute', data_type=kind, ins={'Name': name}), 'Attribute')


def store(geo, name, value, kind='FLOAT', domain='POINT'):
    return out(node('GeometryNodeStoreNamedAttribute', data_type=kind, domain=domain,
                    ins={'Geometry': geo, 'Name': name, 'Value': value}), 'Geometry')


def join(*geos):
    n = node('GeometryNodeJoinGeometry')
    for g in reversed(geos):
        connect(n.inputs[0], g)
    return V(n.outputs[0])


def switch(cond, a_false, b_true, kind='GEOMETRY'):
    n = node('GeometryNodeSwitch', input_type=kind)
    connect(find_in(n, 'Switch'), cond)
    connect(find_in(n, 'False'), a_false)
    connect(find_in(n, 'True'), b_true)
    return V(find_out(n, 'Output'))


# ---- envelope expressions: one string feeds both GN math and simple-expression drivers --
_FUN = {
    'smoothstep': lambda a, b, x: smoothstep(a, b, x),
    'exp': expf, 'max': maxf, 'min': minf, 'abs': absf, 'sin': sinf, 'cos': cosf,
    'clamp': lambda x, a, b: clamp(x, a, b), 'pow': lambda a, b: math_('POWER', a, b),
    'floor': floor,
}


def expr(src, names):
    """Compile an arithmetic expression string into nodes. names maps identifiers to values."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant):
            return float(n.value)
        if isinstance(n, ast.Name):
            return names[n.id]
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            v = ev(n.operand)
            return -v if isinstance(v, float) else v * -1.0
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            if isinstance(a, float) and isinstance(b, float):
                return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b, ast.Div: a / b if b else 0.0}[type(n.op)]
            op = {ast.Add: 'ADD', ast.Sub: 'SUBTRACT', ast.Mult: 'MULTIPLY', ast.Div: 'DIVIDE'}[type(n.op)]
            if isinstance(a, float) and not isinstance(b, float):
                return _bin(a, b, op)
            return _bin(a, b, op)
        if isinstance(n, ast.Call):
            return _FUN[n.func.id](*[ev(x) for x in n.args])
        raise ValueError(ast.dump(n))
    return ev(ast.parse(src, mode='eval'))


# ---- layout --------------------------------------------------------------------------------
def layout(ng, dx=220, dy=170):
    nodes = list(ng.nodes)
    deps = {n: [] for n in nodes}
    for l in ng.links:
        deps[l.to_node].append(l.from_node)
    depth = {}

    def d(n, seen=()):
        if n in depth:
            return depth[n]
        if n in seen:
            return 0
        v = 0 if not deps[n] else 1 + max(d(m, seen + (n,)) for m in deps[n])
        depth[n] = v
        return v
    for n in nodes:
        d(n)
    out_nodes = [n for n in nodes if n.bl_idname == 'NodeGroupOutput']
    mx = max(depth.values()) if depth else 0
    for n in out_nodes:
        depth[n] = mx + 1
    cols = {}
    for n in nodes:
        cols.setdefault(depth[n], []).append(n)
    for c, ns in cols.items():
        h = len(ns) * dy
        for i, n in enumerate(ns):
            n.location = (c * dx, h / 2 - i * dy)
