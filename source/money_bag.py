"""Builds the Money bag node group: a small sewn cloth bag. Imported by build.py."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


# Outlines are curves drawn as (distance from the middle, height), from the bottom to the top. A pot goes up the outside, over the rim and down the inside.

AROUND, UP, NECK = 168, 126, .200   # squares round the bag and up it, and how far up it is tied
WIDTH, HEIGHT = .180, .270   # of the empty bag, laid flat
SHAPES = {'Tied money bag': dict(shape='tied', seed=1), 'Open money bag': dict(shape='open', seed=1, turn=.35, at=(.03, -.105)), 'Slumped money bag': dict(shape='slumped', seed=1, turn=-.25, at=(-.01, -.128))}   # turn and at: where the loose cord lies


def cage(name, points):   # the resting shape from drape.json, as a plain grid
    me = bpy.data.meshes.new(name); me.from_pydata(points, [], [(j * AROUND + i, j * AROUND + (i + 1) % AROUND, (j + 1) * AROUND + (i + 1) % AROUND, (j + 1) * AROUND + i) for j in range(UP) for i in range(AROUND)]); me.shade_smooth(); return bpy.data.objects.new(name, me)


def build(first=None):
    g, I, S = group('Money bag')
    S(None, 'Resting shape', 'Object', tip='How the bag lies. Use one of the three shapes in this file'); S(None, 'Size', 'Float', 1., .2, 5, tip='1 is a bag 180 mm wide and 270 mm long when it is empty and flat')
    p = I.new_panel('Sewing'); S(p, 'Thickness', 'Float', .0007, .0002, .004, 'DISTANCE', 'Of the cloth'); S(p, 'Hem', 'Float', .014, .004, .05, 'DISTANCE', 'Width of the folded edge at the mouth'); S(p, 'Stitch', 'Float', .0042, .002, .02, 'DISTANCE', 'From one stitch to the next'); S(p, 'Weave', 'Float', 1., .3, 4, tip='1 is the canvas at its real size. Higher is finer')
    p = I.new_panel('Condition'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='Different creases and dirt for each number'); S(p, 'Creases', 'Float', .5, 0, 1, 'FACTOR', 'Small wrinkles, on top of the big folds'); S(p, 'Dirt', 'Float', .45, 0, 1, 'FACTOR', 'At the bottom, round the neck and along the folds')
    p = I.new_panel('Materials'); S(p, 'Cloth', 'Material'); S(p, 'Thread', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    if first: next(s for s in I.items_tree if s.item_type == 'SOCKET' and s.name == 'Resting shape').default_value = first
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); close = q.lt(lvl, 1.5); K, T, mess = gi['Size'], gi['Thickness'], gi['Creases']
    oi = q.N('GeometryNodeObjectInfo'); oi.transform_space = 'ORIGINAL'; q.L(gi['Resting shape'], oi.inputs['Object']); rest = oi.outputs['Geometry']
    def at(i, j, field=None):   # the place, or another value, at a point of the resting shape
        n = q.N('GeometryNodeSampleIndex', data_type='FLOAT_VECTOR', domain='POINT'); q.L(rest, n.inputs['Geometry']); q.L(field or q.here(), next(s for s in n.inputs if s.name == 'Value' and s.enabled)); q.L(add(mul(j, float(AROUND)), m('MODULO', i, float(AROUND))), n.inputs['Index']); return n.outputs[0]
    # the same grid again, or a coarser one, joined up the side and along the bottom
    step = pick(lvl, 1., 1., 7.); gr = q.N('GeometryNodeMeshGrid'); gr.inputs['Size X'].default_value = 1.; gr.inputs['Size Y'].default_value = 1.; q.L(add(div(float(AROUND), step), 1.), gr.inputs['Vertices X']); q.L(add(div(float(UP), step), 1.), gr.inputs['Vertices Y'])
    x, y, z = sep(q.here()); i, j = m('ROUND', mul(add(x, .5), float(AROUND))), m('ROUND', mul(add(y, .5), float(UP))); u, v = mul(i, WIDTH * 2 / AROUND), mul(j, HEIGHT / UP); geo = q.store(gr.outputs[0], 'UVMap', xyz(mul(u, K, gi['Weave']), mul(v, K, gi['Weave']), 0.), 'FLOAT2', 'CORNER')
    geo = q.store(geo, 'up', v); geo = q.store(geo, 'side_u', mn(u, sub(WIDTH * 2, u))); geo = q.store(geo, 'side', mn(mn(u, sub(WIDTH * 2, u)), ab(sub(u, WIDTH)))); geo = q.move(geo, at(i, j)); w = q.N('GeometryNodeMergeByDistance'); q.L(geo, w.inputs['Geometry']); w.inputs['Distance'].default_value = 2e-6; geo = w.outputs[0]
    sb = q.N('GeometryNodeSubdivisionSurface'); q.L(geo, sb.inputs[0]); q.L(mul(hero, 2.), sb.inputs['Level']); geo = sb.outputs[0]
    # how far each face of the cloth stands off its middle
    nr = q.N('GeometryNodeInputNormal').outputs[0]; pos = sep(q.here()); v, side = q.named('up'), q.named('side'); low = sub(HEIGHT, div(gi['Hem'], K)); hem = mul(ease(v, sub(low, .0006), add(low, .0006)), close); seam = mul(q.gauss(div(side, .0011)), close); foot = mul(q.gauss(div(v, .0011)), close)
    def soft(value, n): f = q.N('GeometryNodeBlurAttribute', data_type='FLOAT_VECTOR'); q.L(value, next(s for s in f.inputs if s.name == 'Value' and s.enabled)); q.put(n, f.inputs['Iterations']); return next(o for o in f.outputs if o.enabled)
    hollow = q.vm('DOT_PRODUCT', q.vm('SUBTRACT', soft(q.here(), pick(lvl, 30., 4., 1.)), q.here()), nr)
    wr = lambda a, f, o: sub(1., q.pw(ab(noise(a, f, 2., o)), .7)); crease = mul(add(mul(wr(pos, 60., 5.), .6), mul(wr(pos, 130., 9.), .4), -.55), mess, .0011, close); ripple = mul(noise((mul(u_ := side, 1.), mul(v, 1.), 0.), 330., 2., 13.), hem, .00018, close); shift = add(crease, ripple, mul(add(seam, foot), -.0007))
    geo, F = q.keep(geo, dict(shift=shift, half=mul(T, .5, add(1., mul(hem, 1.5))), hem=hem, seam=mx(seam, foot), hollow=cl(div(hollow, .0009)), ridge=cl(div(mul(hollow, -1.), .0011)), v=v))
    spots = add(.5, mul(noise(pos, 24., 4., 17.), .6)); neck = mul(q.gauss(div(sub(F['v'], NECK), .020)), .30); base = mul(sub(1., ease(pos[2], 0., .040)), .55); grime = cl(mul(gi['Dirt'], add(mul(cl(spots), add(base, neck, .22)), mul(F['hollow'], .40), mul(F['ridge'], .16), mul(F['seam'], .25), mul(ease(F['v'], sub(HEIGHT, .004), HEIGHT), .30))))
    geo = q.store(geo, 'grime', grime); geo = q.store(geo, 'tone', mul(add(F['hem'], F['seam']), .5)); geo = q.store(geo, 'cavity', mul(F['hollow'], .6)); geo = q.store(geo, 'wear', F['ridge'])
    nn = q.N('GeometryNodeCaptureAttribute', domain='POINT'); nn.capture_items.new('VECTOR', 'n'); q.L(geo, nn.inputs[0]); q.L(nr, nn.inputs['n']); geo, nr = nn.outputs[0], nn.outputs['n']
    inner = q.move(geo, q.vm('SCALE', q.vm('ADD', q.here(), q.vm('SCALE', nr, scale=sub(F['shift'], F['half']))), scale=K)); ex = q.N('GeometryNodeExtrudeMesh', mode='FACES'); q.L(inner, ex.inputs['Mesh']); q.L(q.vm('SCALE', nr, scale=mul(F['half'], 2., K)), ex.inputs['Offset']); ex.inputs['Offset Scale'].default_value = 1.; ex.inputs['Individual'].default_value = False
    outer = q.N('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='POINT'); q.L(ex.outputs[0], outer.inputs['Geometry']); outer.inputs['Name'].default_value = 'outer'; q.L(ex.outputs['Top'], outer.inputs['Selection']); outer.inputs['Value'].default_value = 1.
    lip = q.N('GeometryNodeStoreNamedAttribute', data_type='FLOAT2', domain='CORNER'); q.L(outer.outputs[0], lip.inputs['Geometry']); lip.inputs['Name'].default_value = 'UVMap'; q.L(ex.outputs['Side'], lip.inputs['Selection']); q.L(xyz(mul(q.named('side_u'), K, gi['Weave']), mul(add(mul(HEIGHT, K), mul(q.named('outer'), T, 2.5)), gi['Weave']), 0.), lip.inputs['Value'])   # so the weave isn't stretched along the raw edge
    fl = q.N('GeometryNodeFlipFaces'); q.L(inner, fl.inputs[0]); w = q.N('GeometryNodeMergeByDistance'); q.L(join(q, lip.outputs[0], fl.outputs[0]), w.inputs['Geometry']); w.inputs['Distance'].default_value = 1e-6; cloth = q.paint(w.outputs[0], 'Cloth')
    # stitches round the hem, right through the cloth
    count = m('ROUND', div(mul(K, WIDTH * 2), gi['Stitch'])); ln = q.N('GeometryNodeMeshLine', mode='OFFSET'); q.L(mul(count, close), ln.inputs['Count']); idx = q.N('GeometryNodeInputIndex').outputs[0]; a = mul(div(add(idx, .5), mx(count, 1.)), float(AROUND)); b = mul(div(add(low, .0022), HEIGHT), float(UP)); a0, b0 = m('FLOOR', a), m('FLOOR', b); fa, fb = m('FRACT', a), m('FRACT', b)
    def between(field=None): lerp = lambda p, r, f: q.vm('ADD', q.vm('SCALE', p, scale=sub(1., f)), q.vm('SCALE', r, scale=f)); return lerp(lerp(at(a0, b0, field), at(add(a0, 1.), b0, field), fa), lerp(at(a0, add(b0, 1.), field), at(add(a0, 1.), add(b0, 1.), field), fa), fb)
    way = q.vm('SUBTRACT', at(add(a0, 1.), b0), at(a0, b0)); out = between(q.N('GeometryNodeInputNormal').outputs[0]); r1 = q.N('FunctionNodeAlignRotationToVector', axis='X'); q.L(way, r1.inputs['Vector']); r2 = q.N('FunctionNodeAlignRotationToVector', axis='Z', pivot_axis='X'); q.L(r1.outputs[0], r2.inputs[0]); q.L(out, r2.inputs['Vector'])
    pts = q.move(ln.outputs[0], q.vm('SCALE', between(), scale=K)); px = sep(q.here()); c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); [q.L(pick(lvl, h, 2., 2.), c.inputs[n]) for n, h in ((1, 8.), (2, 5.), (3, 5.))]; rx = sub(1., mul(px[0], px[0], 3.4)); shape = q.move(c.outputs[0], xyz(px[0], mul(px[1], add(.45, mul(rx, .55)), m('SQRT', mx(sub(1., mul(px[2], px[2], 2.4)), .1))), mul(px[2], add(.62, mul(rx, .38)))))
    n = q.N('GeometryNodeInstanceOnPoints'); q.L(pts, n.inputs['Points']); q.L(shape, n.inputs['Instance']); q.L(r2.outputs[0], n.inputs['Rotation']); q.L(xyz(mul(gi['Stitch'], .60), .00060, add(mul(T, 2.5), .00050)), n.inputs['Scale']); r = q.N('GeometryNodeRealizeInstances'); q.L(n.outputs[0], r.inputs[0]); sewn = r.outputs[0]
    sewn = q.store(sewn, 'UVMap', xyz(px[0], px[1], 0.), 'FLOAT2', 'CORNER')
    for name in ('grime', 'tone', 'cavity', 'wear'): sewn = q.store(sewn, name, mul(gi['Dirt'], .35 if name == 'grime' else 0.))
    geo = join(q, cloth, swap(q, close, None, q.paint(sewn, 'Thread')))
    for name in ('up', 'side', 'side_u', 'outer'): d = q.N('GeometryNodeRemoveAttribute'); q.L(geo, d.inputs[0]); d.inputs['Name'].default_value = name; geo = d.outputs[0]
    q.finish(geo, q.gt(T, 0.), 1.2); menu.default_value = 'Hero'; return g


CORD = .0026   # thickness of the cord


def surface(tree, a, z, mid=(0., 0.), far=.3):   # how far out the cloth reaches at an angle, measured from the front
    d = Vector((math.sin(a), -math.cos(a), 0.)); hits = [tree.ray_cast(Vector((mid[0], mid[1], z + k)) + d * far, -d)[3] for k in (-.001, 0., .001)]; return max((far - h for h in hits if h is not None), default=.002)


def tied(tree, points):   # twice round the neck, a hitch at the front, and two ends hanging down the bag
    row = points[round(NECK / HEIGHT * UP) * AROUND:][:AROUND]; mid = (sum(p[0] for p in row) / AROUND, sum(p[1] for p in row) / AROUND); zn = sum(p[2] for p in row) / AROUND; r = CORD / 2; n = 48
    raw = [surface(tree, math.tau * i / n, zn, mid) for i in range(n)]; wide = [max(raw[(i + j) % n] for j in range(-2, 3)) for i in range(n)]; even = [sum(wide[(i + j) % n] for j in range(-3, 4)) / 7 - .0006 for i in range(n)]
    def R(a): f = a / math.tau * n % n; return even[int(f)] * (1 - f % 1) + even[(int(f) + 1) % n] * (f % 1)
    def P(a, z, out): return (mid[0] + math.sin(a) * out, mid[1] - math.cos(a) * out, zn + z)
    def hang(x, z): a = math.atan2(x, .055); return P(a, z, max(surface(tree, a + d, zn + z, mid) for d in (-.09, -.045, 0., .045, .09)) + r * 1.5)   # rests on the ridges, not down in the folds
    F = R(0.); X = lambda x, z, out: (mid[0] + x, mid[1] - out, zn + z)
    first = [hang(-.030, -.064), hang(-.029, -.054), hang(-.023, -.042), hang(-.0165, -.030), hang(-.0115, -.018), X(-.0075, -.0075, F + r * 2.4), X(-.0045, -.0010, F + r * 4.2), X(-.0025, .0045, F + r * 3.4), X(-.0012, .0058, F + r * 1.2), X(-.0002, .0034, F - r * .4), X(.0010, -.0030, F - r * .4), X(.0028, -.0050, F + r * .6)]
    wraps = [P(a, -.0016 + .0032 * (a - .30) / (math.tau * 2 - .60), R(a) + r) for a in [.30 + (math.tau * 2 - .60) * i / 60 for i in range(61)]]
    last = [X(-.0030, .0022, F + r * 2.6), X(.0010, .0030, F + r * 4.6), X(.0044, .0052, F + r * 3.4), X(.0058, .0050, F + r * .8), X(.0064, .0020, F - r * .2), X(.0072, -.0034, F + r * .2), X(.0090, -.0072, F + r * 2.2), hang(.0135, -.017), hang(.0200, -.028), hang(.0235, -.040), hang(.0310, -.052), hang(.0345, -.060)]
    return first + wraps + last


def loose(turn, at):   # lying on the table, still bent from being tied
    r = CORD / 2 + .0002; pts = [(-.080, .012, r), (-.062, .004, r), (-.044, .007, r), (-.028, .017, r), (-.010, .020, r), (.006, .011, r), (.008, -.005, r), (-.004, -.014, r), (-.017, -.007, r), (-.016, .008, r + .0002), (-.009, .0195, r + CORD * 1.05), (.004, .0290, r + .0004), (.022, .027, r), (.040, .016, r), (.058, .018, r), (.076, .028, r), (.092, .025, r)]
    c, s = math.cos(turn), math.sin(turn); return [(at[0] + x * c - y * s, at[1] + x * s + y * c, z) for x, y, z in pts]


def curve(name, pts):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.resolution_u = 10; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.order_u = 4; s.use_endpoint_u = True
    for p, v in zip(s.points, pts): p.co = (*v, 1.)
    return c
