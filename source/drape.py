"""Fills a flat, sewn bag with a lump of coins, ties it or lets it fall, and writes its resting shape into drape.json.

    blender -b --factory-startup --python-exit-code 1 -P source/drape.py -- tied
Use tied, open or slumped, one at a time. Tied takes about 3 minutes, and the others up to 12. It gives the same folds every time on the same computer and Blender version.
"""
import bpy, json, math, os, random, sys, time
import numpy as np
from mathutils import Vector, Matrix, noise
KIND = sys.argv[-1]; OUT = os.environ.get('OUT', os.path.dirname(os.path.abspath(__file__)))
if KIND not in ('tied', 'open', 'slumped'): sys.exit('Say which shape: tied, open or slumped')

t0 = time.time()
W, H = .180, .270; NX, NY = 84, 126; NA = NX * 2   # the flat bag, and its squares
K = 10.   # simulated ten times bigger, which suits the solver
NECK = .200; PLEATS = 15; TIED = KIND == 'tied'   # the tied bag needs a smoother heap. The other two collapse or crease wrongly with it
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; C = s.collection; random.seed(7)
# a lump of coins: a soft heap with coins pressed against its outside
PROFILE = dict(tied=[(0, .034), (.010, .047), (.030, .0525), (.055, .050), (.080, .040), (.098, .024), (.106, 0)], open=[(0, .036), (.010, .049), (.028, .0530), (.050, .0525), (.066, .046), (.076, .028), (.080, 0)], slumped=[(0, .030), (.008, .046), (.018, .050), (.030, .045), (.040, .030), (.046, 0)])[KIND]
def rad(z): return float(np.interp(z, [p[0] for p in PROFILE], [p[1] for p in PROFILE]))
top = PROFILE[-1][0]; LONG = 1.25 if KIND == 'slumped' else 1.0
def lump():
    v, f = [], []; n, m = 40, 24
    def add(P, M=Matrix()):
        k = len(v); v.extend([M @ Vector(p) for p in P]); return k
    base = [(rad(top * j / m) * math.cos(a) * .93, rad(top * j / m) * math.sin(a) * .93 * LONG, top * j / m) for j in range(m + 1) for a in [math.tau * i / n for i in range(n)]]; add(base)
    f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; f.append(tuple(range(n))[::-1])
    for i in range(150):   # coins lying roughly along the surface
        z = top * random.uniform(.04, .97); a = random.uniform(0, math.tau); r = rad(z) * .93; p = Vector((r * math.cos(a), r * math.sin(a) * LONG, z)); e = .002; slope = (rad(z + e) - rad(z - e)) / (2 * e); nrm = Vector((math.cos(a), math.sin(a), -slope)).normalized(); nrm = (nrm + Vector([random.gauss(0, .24 if TIED else .30) for _ in range(3)])).normalized(); q = nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4(); R = random.choice((.0195, .0195, .0165)); h = .0026
        P = [(R * math.cos(math.tau * k / 20), R * math.sin(math.tau * k / 20), zz) for zz in (-h / 2, h / 2) for k in range(20)]; b = add(P, Matrix.Translation(p - nrm * ((.0032 if z > .03 else .0045) if TIED else .0015)) @ q); f += [(b + k, b + (k + 1) % 20, b + 20 + (k + 1) % 20, b + 20 + k) for k in range(20)] + [tuple(b + k for k in range(19, -1, -1)), tuple(b + 20 + k for k in range(20))]
    v = [(p[0], p[1], min(max(p[2], .0004), 9)) for p in v]; me = bpy.data.meshes.new('lump'); me.from_pydata(v, [], f); o = bpy.data.objects.new('lump', me); C.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0016; m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 3; m.factor = .5; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, 7000 / 90000) if TIED else 1; bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me2; return o
L = lump(); L.data.transform(Matrix.Translation((0, 0, .0030))); L.data.transform(Matrix.Scale(K, 4))
# the bag: a tube of cloth, closed at the bottom by one shared row
def oval(half, u):   # a flat loop with the same length all round, from a line (half = W/2) to a circle
    a = u * math.tau; rc = W / math.pi; k = min(max((W / 2 - half) / (W / 2 - rc), 0), 1); x = -math.cos(a) * rc; y = math.sin(a) * rc
    fx = -W / 2 + W * (u * 2 if u < .5 else 2 - u * 2); return x * k + fx * (1 - k), y * k
idx = {}; start = []; flat = []; neckrow = round(NECK / H * NY)
for j in range(NY + 1):
    for i in range(NA):
        if j == 0 and i > NX: idx[j, i] = idx[0, NA - i]; continue
        idx[j, i] = len(start); u = i / NA; v = H * j / NY; x = -W / 2 + W * (u * 2 if u < .5 else 2 - u * 2); flat.append((x, v, 0))
        n = lambda f, k: noise.noise((math.cos(u * math.tau) * f + k, math.sin(u * math.tau) * f, v * f * 9))
        if KIND == 'slumped':   # lying down, with the coins in the bottom
            t = min(v / .055, 1) ** .6; w2 = max(1 - max(v - .13, 0) / .16, .22); a, b = oval(W / 2 + (W / math.pi * 1.10 - W / 2) * t * w2, u); start.append((a * .985, v * .97 - .065, .026 + b * (.62 if b > 0 else .34) + .003 * n(2, 3) * t)); continue
        under = min(v / .062, 1); a, b = oval(W / 2 + (W / math.pi - W / 2) * under ** .55, u)
        if v < .055: z = .0014 + .0008 * n(2, 1); 
        else: z = .0014 + (v - .055) * .985
        grow = 1.0
        if KIND == 'open' and v > .150: q = (v - .150) / .12; grow = 1 + .16 * q; z -= .030 * q * q
        start.append((a * grow + .0015 * n(3, 5), b * grow + .0015 * n(3, 9), z))
faces = [(idx[j, i], idx[j, (i + 1) % NA], idx[j + 1, (i + 1) % NA], idx[j + 1, i]) for j in range(NY) for i in range(NA)]
me = bpy.data.meshes.new('bag'); me.from_pydata([[c * K for c in p] for p in start], [], faces); o = bpy.data.objects.new('bag', me); C.objects.link(o); o.shape_key_add(name='Basis'); rest = o.shape_key_add(name='flat', from_mix=False)
for i, p in enumerate(flat): rest.data[i].co = Vector(p) * K
rest.value = 0; END = dict(tied=int(os.environ.get('END', 115)), open=130, slumped=130)[KIND]
m = o.modifiers.new('cloth', 'CLOTH'); q = m.settings; q.quality = 8 if TIED else 10; q.mass = .28; q.tension_stiffness = q.compression_stiffness = 60; q.shear_stiffness = 12; q.bending_model = 'LINEAR'; q.bending_stiffness = 1.6; q.tension_damping = q.compression_damping = 10; q.shear_damping = 6; q.bending_damping = 1.; q.air_damping = 2.5; q.rest_shape_key = rest
if KIND == 'tied':
    g = o.vertex_groups.new(name='neck'); q.vertex_group_mass = 'neck'; q.pin_stiffness = 1.; tie = o.shape_key_add(name='tie', from_mix=False); up = top + .017
    for j in range(neckrow - 1, NY + 1):   # the frill above the neck: pleats that open out and lean, held only softly
        h = max(j - neckrow - 1, 0) * H / NY; f = h / (H - NECK)
        for i in range(NA):
            u = i / NA; n = lambda k, w=1.5: noise.noise((math.cos(u * math.tau) * w + k, math.sin(u * math.tau) * w, h * 14)); tri = abs((u * PLEATS + .35 * n(4) * f) % 1 * 2 - 1); tri = tri ** .85 * (1 - f) + (.5 - .5 * math.cos(math.pi * tri)) * f
            r = (.0032 + .0088 * tri) * (1 - f) + (.021 + .013 * tri + .012 * n(2)) * f ** .8 + .006 * f * (1 - f); a = math.pi - u * math.tau + .22 * math.sin(3 * u * math.tau) + .3 * f * n(7)
            tie.data[idx[j, i]].co = Vector((r * math.cos(a) + .012 * f * f, r * math.sin(a) - .006 * f, up + (j - neckrow) * H / NY * (1 - .10 * f) + .008 * f * n(9))) * K; g.add([idx[j, i]], 1. if j < neckrow + 2 else max(.55 * (1 - f), .13), 'REPLACE')
    tie.value = 0; tie.keyframe_insert('value', frame=5); tie.value = 1; tie.keyframe_insert('value', frame=60)
bpy.ops.mesh.primitive_plane_add(size=20); ground = bpy.context.object
for c, fr in ((ground, 30), (L, 8)): c.modifiers.new('c', 'COLLISION'); c.collision.thickness_outer = .006; c.collision.thickness_inner = .15; c.collision.cloth_friction = fr
k = m.collision_settings; k.collision_quality = 4 if TIED else 5; k.distance_min = .006; k.use_self_collision = True; k.self_distance_min = .008; k.self_friction = 6; s.frame_end = END; m.point_cache.frame_end = END; last = None
for f in range(1, END + 1):
    s.frame_set(f)
    if f >= END - 1: now = [v.co.copy() for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]; move = max((a - b).length for a, b in zip(now, last)) / K if last else 0; last = now
P = np.array([[c / K for c in v] for v in now]); print('SIM', KIND, 'moving mm', round(move * 1000, 2), 'size', (np.ptp(P, 0) * 1000).round(1), 'low', round(P[:, 2].min() * 1000, 2), 'secs', round(time.time() - t0))
P[:, 2] -= P[:, 2].min() - .0006; path = os.path.join(OUT, 'drape.json'); data = json.load(open(path)) if os.path.exists(path) else {}
data[KIND] = [[round(float(c), 6) for c in P[idx[j, i]]] for j in range(NY + 1) for i in range(NA)]; json.dump(data, open(path, 'w'), separators=(',', ':'))
