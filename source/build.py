"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

It needs these repositories in folders beside this one: canvas, hemp and rope.
Change the bags in money_bag.py. To change how they lie, change drape.py and run that first. Don't edit the .blend files by hand.
"""
import bmesh, bpy, json, os, sys
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import money_bag as model
NAME = 'Money bag'; BESIDE = os.path.dirname(os.path.dirname(HERE)); POINTS = json.load(open(os.path.join(HERE, 'drape.json')))


def load(path, kind, names, link):
    path = os.path.join(BESIDE, path + '.blend')
    if not os.path.exists(path): sys.exit(f'Missing {os.path.basename(path)}. Get it with asset_tool.py fetch, from the asset-format repository.')
    with bpy.data.libraries.load(path, link=link) as (src, dst):
        lost = set(names) - set(getattr(src, kind))
        if lost: sys.exit(f'{os.path.basename(path)} has no {sorted(lost)}')
        setattr(dst, kind, list(names))
    return dict(zip(names, getattr(dst, kind)))


def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; return s


def materials(level): return load('canvas/Canvas' + (' - 1K' if level == 'Background' else ''), 'materials', ['Canvas', 'Linen thread'], True) | load('hemp/Hemp', 'materials', ['Hemp'], True)   # linked, so the pictures are only stored once


def assemble(s, level, names):
    m = materials(level); bag = model.build(); rope = load('rope/Rope', 'node_groups', ['Rope'], False)['Rope']; rope.asset_clear(); cols = []
    for name in names:
        how = model.SHAPES[name]; pts = POINTS[how['shape']]; col = bpy.data.collections.new(name); s.collection.children.link(col); mid = bpy.data.objects.new(name, None); mid.empty_display_type = 'PLAIN_AXES'; mid.empty_display_size = .1; col.objects.link(mid)
        rest = model.cage(f'{name}, resting shape', pts); col.objects.link(rest); rest.parent = mid; rest.hide_render = True; rest.hide_set(True); tree = BVHTree.FromPolygons(pts, [tuple(p.vertices) for p in rest.data.polygons])
        o = bpy.data.objects.new(f'{name}, bag', bpy.data.meshes.new(name)); col.objects.link(o); o.parent = mid; md = o.modifiers.new(NAME, 'NODES'); md.node_group = bag; model.setin(md, Resting_shape=rest, Seed=how['seed'], Cloth=m['Canvas'], Thread=m['Linen thread'], Detail=level)
        cu = model.curve(f'{name} cord', model.tied(tree, pts) if how['shape'] == 'tied' else model.loose(how['turn'], how['at'])); c = bpy.data.objects.new(f'{name}, cord', cu); col.objects.link(c); c.parent = mid; md = c.modifiers.new('Rope', 'NODES'); md.node_group = rope; model.setin(md, Thickness=model.CORD, Frayed_ends=.6, Seed=3, Fibre=m['Hemp'], Detail=level); cols.append(col)
    bpy.context.view_layer.update(); return cols


def bake(o):   # swaps an object for the mesh its modifiers make
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.name = o.name
    bm = bmesh.new(); bm.from_mesh(me); gaps = sum(len(e.link_faces) != 2 for e in bm.edges); vol = bm.calc_volume(signed=True); bm.free()
    if gaps or vol <= 0 or not len(me.polygons): sys.exit(f'{o.name} is not a closed surface: {gaps} gaps')
    if any(not me.materials[f.material_index] for f in me.polygons): sys.exit(f'{o.name} has faces with no material')
    keep = [m for m in me.materials if m]; to = [keep.index(m) if m else 0 for m in me.materials]; idx = [to[f.material_index] for f in me.polygons]; me.materials.clear(); [me.materials.append(m) for m in keep]; me.polygons.foreach_set('material_index', idx)   # drops empty slots
    n = bpy.data.objects.new(o.name, me); o.users_collection[0].objects.link(n); n.parent = o.parent; name = o.name; bpy.data.objects.remove(o); n.name = name; return n


def save(name): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), compress=True, relative_remap=True)


def tidy():
    for x in [x for x in bpy.data.materials if not x.library]: bpy.data.materials.remove(x)


s = fresh(); cols = assemble(s, 'Standard', model.SHAPES); [c.asset_mark() for c in cols]; tidy(); save(NAME)   # keeps every modifier
for level, names, file in [('Hero', [n], f'{n} - Hero') for n in model.SHAPES] + [(v, list(model.SHAPES), f'{NAME} - {v}') for v in ('Standard', 'Background')]:   # the ready-made ones
    s = fresh(); cols = assemble(s, level, names)
    for c in cols: [bake(o) for o in list(c.objects) if o.modifiers]
    for o in [o for o in bpy.data.objects if o.name.endswith('resting shape')]: bpy.data.objects.remove(o)
    for x in [x for x in bpy.data.node_groups if not x.library]: bpy.data.node_groups.remove(x)
    tidy(); bpy.data.orphans_purge(do_recursive=True)
    for c in cols: c.asset_mark(); print('BAG', level, c.name, [(o.name.split(', ')[1], len(o.data.polygons)) for o in c.objects if o.type == 'MESH'])
    save(file)
