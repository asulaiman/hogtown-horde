# Hogtown Horde houses and shops, from five CC BY 4.0 Sketchfab models (authors and links in img/CREDITS.md).
#   blender -b -P buildings.py -- out.glb kind folder_with_the_unzipped_models
# Each building is turned to face the road (Blender -X), stripped of the faces a runner never sees (the back and the far side), reduced,
# and baked to one colour texture and one glow texture. It is written as 'Bld_<kind>', origin on the ground at the middle of its front.
import bpy, sys, os, math, random
import numpy as np, bmesh
from mathutils import Vector as V, Matrix
OUT, KIND, DIR = sys.argv[sys.argv.index('--') + 1:]
# kind: folder, turn in degrees (None: work it out, front near +X), scale to metres, object names to keep, materials to drop, glass materials, triangles, colour px
A = {'shopA': ('shopA', 180, 0.88, None, (), (), 2600, 1024), 'shopB': ('shopB', -90, None, None, (), (), 1700, 1024),
     'row1': ('row', 180, 1, ('Building 1_', ), (), ('Windows',), 1300, 768), 'row2': ('row', 180, 1, ('Building 2_', ), (), ('Windows',), 700, 768), 'row3': ('row', 180, 1, ('Building 3_', ), (), ('Windows',), 1200, 768),
     'brick': ('brick', 90, 0.0254, None, ('Color_M08', 'Handle', 'Light', 'edge_color'), ('Translucent_Glass',), 3000, 1024),
     'porch': ('porch', None, 1, None, (), ('Window_Glass',), 3200, 1024)}
folder, turn, scale, keep, drop, glass, TRIS, PX = A[KIND]; random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=os.path.join(DIR, folder, 'scene.gltf'))
def base(m):
    for n in m.node_tree.nodes:
        key = {'BSDF_PRINCIPLED': 'Base Color', 'BSDF_DIFFUSE': 'Color'}.get(n.type)
        if key:
            st = [l.from_node for l in n.inputs[key].links]
            while st:
                q = st.pop()
                if q.type == 'TEX_IMAGE' and q.image: return q.image, None
                st += [l.from_node for i in q.inputs for l in i.links]
            return None, tuple(n.inputs[key].default_value)
    return None, (0.5, 0.5, 0.5, 1)
parts = []
for o in list(bpy.data.objects):
    if o.type != 'MESH' or not o.data.materials or not len(o.data.polygons): continue
    mn = o.data.materials[0].name
    if keep and not any(o.name.startswith(k) for k in keep) or any(mn.startswith(d) for d in drop): continue
    me = o.data.copy(); me.transform(o.matrix_world)
    if o.matrix_world.determinant() < 0: me.flip_normals()
    if me.has_custom_normals: me.free_normals_split() if hasattr(me, 'free_normals_split') else None
    while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
    if me.uv_layers: me.uv_layers[0].name = 'src'
    p = bpy.data.objects.new('p', me); sc.collection.objects.link(p); parts.append(p)
for o in list(bpy.data.objects):
    if o not in parts: bpy.data.objects.remove(o)
with bpy.context.temp_override(active_object=parts[0], object=parts[0], selected_editable_objects=parts, selected_objects=parts):
    if len(parts) > 1: bpy.ops.object.join()
w = parts[0]; me = w.data; w.name = 'Bld_' + KIND; me.name = w.name
if turn is None:   # the model stands askew: line its walls up with the axes
    z = sum((complex(math.cos(4 * a), math.sin(4 * a)) * p.area for p in me.polygons if abs(p.normal.z) < 0.2 for a in [math.atan2(p.normal.y, p.normal.x)]), 0j)
    turn = 180 - math.degrees(math.atan2(z.imag, z.real) / 4); print('turn', turn)
me.transform(Matrix.Rotation(math.radians(turn), 4, 'Z'))
P = np.array([v.co for v in me.vertices]); lo, hi = P.min(0), P.max(0)
if scale is None: scale = 6.3 / (hi[2] - lo[2])
me.transform(Matrix.Scale(scale, 4) @ Matrix.Translation(V((-lo[0], -(lo[1] + hi[1]) / 2, -lo[2]))))
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
if KIND == 'brick': bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
n0 = len(bm.faces)
if not KIND.startswith('row'):
    D, Y = max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts); mid = lambda f: f.calc_center_median()
    solid = [not (m.name.startswith('Translucent_Glass') or m.name.startswith('Window_Glass') or m.name == 'material') for m in me.materials]   # panes and the door are single sheets that may face either way
    dead = [f for f in bm.faces if f.normal.z < 0.3 and (f.normal.x > 0.6 and mid(f).x > D * 0.45 or f.normal.y > 0.75 and mid(f).y > Y * 0.7) and solid[f.material_index]]
    dead += [f for f in bm.faces if not solid[f.material_index] and (mid(f).x > D - 0.5 or mid(f).y > Y - 0.6 and abs(f.normal.y) > 0.7)]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.9 and f.calc_center_median().z < 0.4], context='FACES'); print('faces', n0, '->', len(bm.faces))
gi = {i for i, m in enumerate(me.materials) if any(m.name.startswith(g) for g in glass)}; panes = []; seen = set()   # whole windows are lit or dark
if not KIND.startswith('row'):
    for f in bm.faces:
        if f.material_index in gi and f not in seen:
            grp, st = [], [f]; seen.add(f)
            while st:
                q = st.pop(); grp.append(q)
                for e in q.edges:
                    for h in e.link_faces:
                        if h.material_index in gi and h not in seen: seen.add(h); st.append(h)
            panes.append(grp)
WIN = {}
def cell(c): return (round(c.x / 1.5), round(c.y / 1.5), round(c.z / 2.4))
me.materials.append(bpy.data.materials.new('litwin')); LIT = len(me.materials) - 1
for grp in panes:
    c = sum((q.calc_center_median() for q in grp), V()) / len(grp); k = cell(c)
    if k not in WIN: WIN[k] = len(WIN) % 3 != 1
    if WIN[k]:
        for q in grp: q.material_index = LIT
print('windows', len(WIN), 'lit', sum(WIN.values()))
bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
bpy.context.view_layer.objects.active = w; w.select_set(True)
if len(me.polygons) > TRIS:
    md = w.modifiers.new('d', 'DECIMATE'); md.ratio = TRIS / len(me.polygons); bpy.ops.object.modifier_apply(modifier='d')
# bake: every material becomes plain light of its own colour, so nothing is shaded twice
uv = me.uv_layers.new(name='UVMap'); me.uv_layers.active = uv; uv.active_render = True
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0); bpy.ops.object.mode_set(mode='OBJECT')
info = [(m.name, *base(m), any(m.name.startswith(g) for g in glass)) for m in list(me.materials)[:-1]]
idx = [p.material_index for p in me.polygons]
me.materials.clear(); mats = []
for name, im, col, gl in info + [('lit', None, (1, 0.5, 0.17, 1), False)]:
    m = bpy.data.materials.new('b_' + name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], out.inputs[0])
    if gl and not im: e.inputs[0].default_value = (0.02, 0.028, 0.04, 1)
    elif im:
        u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'src'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], e.inputs[0])
    else: e.inputs[0].default_value = col
    print('  mat', name, im.name if im else tuple(round(x, 2) for x in col), 'glass' if gl else ''); me.materials.append(m); mats.append((m, e))
for p, i in zip(me.polygons, idx): p.material_index = i
sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False
def bake(name, px):
    im = bpy.data.images.new(name, px, px); 
    for m, e in mats: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t; t.name = 'target'
    bpy.ops.object.bake(type='EMIT', margin=6)
    for m, e in mats: m.node_tree.nodes.remove(m.node_tree.nodes['target'])
    im.pack(); return im
mats[-1][1].inputs[1].default_value = 0.3
col = bake(w.name + '_c', PX)
mats[-1][1].inputs[1].default_value = 0.8
for m, e in mats[:-1]: e.inputs[1].default_value = 0.22       # the glow map: a faint copy of the walls, plus the lit windows
glow = bake(w.name + '_e', PX // 2)
me.uv_layers.remove(me.uv_layers['src']); me.materials.clear()
nm = bpy.data.materials.new(w.name); nm.use_nodes = True; nt = nm.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.85; b.inputs['Metallic'].default_value = 0
for im, key in ((col, 'Base Color'), (glow, 'Emission Color')):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs[key])
b.inputs['Emission Strength'].default_value = 1; me.materials.append(nm)
for p in me.polygons: p.material_index = 0; p.use_smooth = False
P = np.array([v.co for v in me.vertices]); print('BLD', KIND, len(me.polygons), 'tris', 'min', P.min(0).round(2), 'max', P.max(0).round(2))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='JPEG', export_image_quality=80, export_animations=False, use_selection=True)
print('OUT', os.path.getsize(OUT))
