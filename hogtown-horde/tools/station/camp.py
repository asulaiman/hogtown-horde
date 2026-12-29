# People sheltering in Union Station and their belongings, for models/station.json (loaded only when the player goes into Union).
# blender -b -P camp.py -- SRC RIDERS OUT.glb     SRC: the Sketchfab .glb files named in README.md; RIDERS: cyclist_courier.glb + cyclist_commuter.glb from tools/cyclist
import bpy, sys, math
from mathutils import Vector as V, Matrix as M
src, riders, out = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def load(f):
    old = set(sc.objects); bpy.ops.import_scene.gltf(filepath=f); return [o for o in sc.objects if o not in old]
def join(obs, name):
    ms = [o for o in obs if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.convert(target='MESH')
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for q in obs:
        try:
            if q != o: bpy.data.objects.remove(q)
        except ReferenceError: pass
    return o
def box(o): p = [v.co for v in o.data.vertices]; return V([min(q[i] for q in p) for i in range(3)]), V([max(q[i] for q in p) for i in range(3)])
def fit(o, size, axis=None): # scale to a length in metres, centre it, stand it on the floor
    lo, hi = box(o); d = hi - lo; k = size / (d[axis] if axis is not None else max(d)); o.data.transform(M.Translation(V((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))); o.data.transform(M.Scale(k, 4)); return o
def deci(o, tris):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    return o
def mat(name, col, rough=0.85):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; return m
def place(o, loc=(0, 0, 0), rot=(0, 0, 0)): o.data.transform(M.Translation(V(loc)) @ M.Rotation(rot[2], 4, 'Z') @ M.Rotation(rot[1], 4, 'Y') @ M.Rotation(rot[0], 4, 'X')); return o
def copy(o, name): c = o.copy(); c.data = o.data.copy(); c.name = name; sc.collection.objects.link(c); return c
def lump(name, r, m, seed, squash=(1, 1, 1)): # a stuffed bag: a sphere with folds
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.active_object; o.name = name
    from mathutils import noise
    for v in o.data.vertices:
        n = noise.noise(v.co * 1.7 + V((seed, 0, 0))) * 0.3 + noise.ridged_multi_fractal(v.co * 2.2 + V((0, seed, 0)), 1, 2, 3, 1, 2) * 0.05; v.co = v.co * (0.92 + n)
        if v.co.z < -0.7: v.co.z = -0.7 + (v.co.z + 0.7) * 0.2
        v.co = V((v.co.x * r * squash[0], v.co.y * r * squash[1], (v.co.z + 0.72) * r * squash[2]))
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

# ---- a person sitting on the floor, knees up, arms over the knees, head down
def sit(f, drop):
    obs = load(f); arm = next(o for o in obs if o.type == 'ARMATURE')
    for o in list(obs):
        if o.name.split('.')[0] in drop: bpy.data.objects.remove(o)
    body = next(o for o in sc.objects if o.type == 'MESH' and o.name.startswith('RiderBody'))
    arm.animation_data_clear()
    for b in arm.pose.bones: b.matrix_basis = M()
    up = bpy.context.view_layer.update; up(); P = arm.pose.bones; W = arm.matrix_world
    key = lambda n: next(b for b in P if b.name.replace('_', ' ').endswith(n)); at = lambda n: W @ key(n).head
    fwd = at('L Toe0') - at('L Foot'); fwd.z = 0; fwd.normalize(); left = at('L Thigh') - at('R Thigh'); left.z = 0; left.normalize(); Z = V((0, 0, 1))
    def aim(b, child, d, tw=0): # turn a bone about its own head until it points along d
        up(); pb = key(b); h = W @ pb.head; cur = (W @ key(child).head) - h; q = cur.rotation_difference(d.normalized()).to_matrix().to_4x4()
        pb.matrix = W.inverted() @ (M.Translation(h) @ M.Rotation(tw, 4, d.normalized()) @ q @ M.Translation(-h)) @ W @ pb.matrix; up()
    aim('Pelvis', 'Spine1', Z * 0.97 - fwd * 0.22); aim('Spine1', 'Neck', Z * 0.9 + fwd * 0.34); aim('Neck', 'Head', Z * 0.62 + fwd * 0.72)
    pb = key('Head'); h = W @ pb.head; pb.matrix = W.inverted() @ (M.Translation(h) @ M.Rotation(0.32, 4, left) @ M.Translation(-h)) @ W @ pb.matrix; up()
    for s, e in (('L', left), ('R', -left)):
        aim(s + ' Thigh', s + ' Calf', fwd * 0.74 + Z * 0.7 + e * 0.2); aim(s + ' Calf', s + ' Foot', fwd * 0.42 - Z * 0.95 + e * 0.02); aim(s + ' Foot', s + ' Toe0', fwd - Z * 0.16 + e * 0.15)
        aim(s + ' UpperArm', s + ' Forearm', fwd * 0.86 - Z * 0.42 + e * 0.3); aim(s + ' Forearm', s + ' Hand', fwd * 0.62 + Z * 0.02 - e * 0.5); aim(s + ' Hand', s + ' Finger2', fwd * 0.4 - Z * 0.75 - e * 0.3)
    print('fwd', tuple(round(c, 2) for c in fwd), 'head', tuple(round(c, 2) for c in at('Head')), 'pelvis', tuple(round(c, 2) for c in at('Pelvis')))
    bpy.context.view_layer.objects.active = body; body.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.view_layer.objects.active
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for m in list(o.modifiers): o.modifiers.remove(m)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.data.objects.remove(arm)
    for q in [q for q in sc.objects if q.name.startswith('Icosphere') or q.type == 'EMPTY']: bpy.data.objects.remove(q)
    lo, hi = box(o); o.data.transform(M.Translation(V((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))); a = math.atan2(fwd.x, -fwd.y); o.data.transform(M.Rotation(-a, 4, 'Z')); return o # facing -Y, which is +z (the player) in the game

card = mat('Card', (0.32, 0.2, 0.1), 0.95); wool = mat('Wool', (0.09, 0.12, 0.17), 1); olive = mat('Olive', (0.1, 0.11, 0.06), 1); trash = mat('BlackBag', (0.012, 0.012, 0.014), 0.35); blue = mat('BlueBag', (0.03, 0.09, 0.22), 0.5); hat = mat('Hat', (0.16, 0.035, 0.03), 1); yel = mat('Yellow', (0.8, 0.5, 0.02), 0.5); wood = mat('Pole', (0.45, 0.3, 0.14), 0.7); cotton = mat('Cotton', (0.55, 0.53, 0.47), 1)
def slab(name, x, y, w, d, m, a=0): # flattened cardboard, corners lifted a little
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=6, y_subdivisions=6, size=1); o = bpy.context.active_object; o.name = name
    for v in o.data.vertices: c = v.co; e = abs(c.x) * abs(c.y) * 4; v.co = V((c.x * w, c.y * d, 0.012 + 0.03 * e ** 3))
    o.data.materials.append(m); return place(o, (x, y, 0), (0, 0, a))
def drape(over, m, x0, x1, y0, y1, n=30): # a blanket: highest point under each vertex, then relaxed without sinking in
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons([v.co for v in over.data.vertices], [p.vertices for p in over.data.polygons if max(over.data.vertices[i].co.z for i in p.vertices) < 0.6]); H = {}
    for i in range(n + 1):
        for j in range(n + 1):
            q = V((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, 0.72)); h = t.ray_cast(q, V((0, 0, -1)))[0]; H[i, j] = max(0.02, h.z + 0.025 if h else 0.02)
    Z = dict(H)
    for _ in range(26):
        N = {}
        for (i, j), z in Z.items(): r = [Z[a, b] for a, b in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)) if (a, b) in Z]; N[i, j] = max(H[i, j], sum(r) / len(r) - 0.004, 0.02)
        Z = N
    from mathutils import noise
    vs = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, Z[i, j] + 0.012 * noise.noise(V((i * .5, j * .22, 3)))) for i in range(n + 1) for j in range(n + 1)]
    fs = [(a, a + n + 1, a + n + 2, a + 1) for i in range(n) for j in range(n) for a in [i * (n + 1) + j]]
    me = bpy.data.meshes.new('Blanket'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('Blanket', me); sc.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o
def prop(f, name, size, tris): return deci(fit(join(load(src + '/' + f + '.glb'), name), size), tris)
trunk = prop('caseB', 'trunk', 0.74, 850); case = prop('caseA', 'case', 0.6, 700); roll = prop('bagB', 'roll', 0.72, 700); sleep = prop('bagA', 'sleep', 2.0, 610); cart = prop('cart', 'cart', 1.02, 2300)
for m in bpy.data.materials: # olive sleeping bag instead of bright orange, and a worn grip on the cart
    if m.name.startswith('Griff'): m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.35, 0.03, 0.02, 1)
def group(name, parts): return join(parts, name)
lo, hi = box(roll); lay = math.pi / 2 if hi.y - lo.y > hi.x - lo.x else 0
def rolled(n, loc, a=0): return place(copy(roll, n), loc, (0, 0, lay + a))
def upright(o, n, loc, a): c = copy(o, n); lo, hi = box(c); place(c, (0, 0, 0), (math.pi / 2, 0, 0)); lo, hi = box(c); return place(c, (loc[0], loc[1], loc[2] - lo.z), (0, 0, a))

man = deci(sit(riders + '/cyclist_courier.glb', ('Bag',)), 5200); place(man, (-0.28, 0.05, 0.02))
group('CampA', [man, slab('c1', -0.25, 0.02, 1.15, 1.05, card, 0.06), upright(trunk, 't1', (0.5, 0.2, 0), 0.25), lump('l1', 0.24, trash, 3), place(rolled('r1', (0.5, 0.2, 0.415), 0.3), (0, 0, 0))])
woman = deci(sit(riders + '/cyclist_commuter.glb', ('Helmet',)), 5200); place(woman, (0.25, 0.05, 0.02)); bl = drape(woman, wool, -0.22, 0.72, -0.62, 0.0); l2 = place(lump('l2', 0.3, blue, 8), (-0.52, 0.22, 0)); 
group('CampB', [woman, bl, slab('c2', 0.22, 0.05, 1.1, 1.05, card, -0.05), l2, place(copy(case, 'k2'), (-0.5, -0.3, 0), (0, 0, 0.3))])
lo, hi = box(sleep); print('sleep', lo, hi)
cap = lump('cap', 0.125, hat, 5, (1, 1, 1.05)); place(cap, (-0.84, 0, 0.08))
group('Sleeper', [place(copy(sleep, 's3'), (0, 0, 0.03)), cap, slab('c3', 0, 0, 2.05, 0.95, card), upright(case, 'k3', (-0.62, 0.52, 0), 0.1), place(lump('l3', 0.26, trash, 12), (0.1, 0.56, 0))])
lo, hi = box(cart); print('cart', lo, hi); w = hi.x - lo.x
group('CartLoad', [cart, place(lump('l4', 0.27, trash, 21, (0.85, 1.1, 1)), (0, -0.08, 0.56)), place(lump('l5', 0.2, blue, 30), (0.02, 0.16, 0.62)), place(lump('l6', 0.2, olive, 40, (1, 1.2, 0.8)), (-0.02, -0.22, 0.8)), rolled('r4', (0, 0.1, 0.84), 0.12), place(lump('l7', 0.2, trash, 50, (0.9, 1.1, 0.8)), (0, 0, 0.16))])
group('Cases', [place(copy(trunk, 'a1'), (-0.12, 0, 0), (0, 0, 0.08)), place(copy(case, 'a2'), (-0.05, 0.01, 0.2), (0, 0, -0.14)), upright(trunk, 'a3', (0.48, 0.05, 0), 1.2), place(lump('l8', 0.17, olive, 61), (-0.6, -0.05, 0))])
def cyl(r1, r2, h, m, loc, rot=(0, 0, 0), n=20):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=h); o = bpy.context.active_object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return place(o, loc, rot)
b = cyl(0.15, 0.2, 0.36, yel, (0, 0, 0.26)); bpy.context.view_layer.objects.active = b # a janitor's bucket on castors with a wringer, and the mop standing in it
group('Mop', [b, cyl(0.21, 0.21, 0.025, yel, (0, 0, 0.44)), cyl(0.13, 0.16, 0.16, trash, (0, 0.07, 0.5)), cyl(0.013, 0.013, 1.15, wood, (0.05, 0.1, 0.98), (-0.12, 0.1, 0), 8), cyl(0.1, 0.05, 0.2, cotton, (0, 0.05, 0.5))] + [cyl(0.035, 0.035, 0.03, trash, (x, y, 0.035), (0, math.pi / 2, 0), 10) for x in (-0.12, 0.12) for y in (-0.12, 0.12)])
keep = ('CampA', 'CampB', 'Sleeper', 'CartLoad', 'Cases', 'Mop')
for o in list(sc.objects):
    if o.name not in keep: bpy.data.objects.remove(o)
for im in bpy.data.images:
    if im.size[0] > 512: im.scale(512, 512 * im.size[1] // im.size[0])
for m in bpy.data.materials: # colour maps only: the small props do not need normal and roughness maps at running speed
    if m.use_nodes and not m.name.startswith(('m006', 'f012')):
        b = m.node_tree.nodes.get('Principled BSDF')
        for k in ('Normal', 'Roughness', 'Metallic', 'Emission Color'):
            for l in list(b.inputs[k].links) if b and k in b.inputs else []: m.node_tree.links.remove(l)
        if b: b.inputs['Metallic'].default_value = 0.6 if m.name.startswith('Chrome') else 0; b.inputs['Roughness'].default_value = 0.35 if m.name.startswith('Chrome') else max(0.35, b.inputs['Roughness'].default_value)
for o in sc.objects: lo, hi = box(o); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [round(c, 2) for c in lo], [round(c, 2) for c in hi])
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=False, export_image_format='JPEG', export_jpeg_quality=80)
