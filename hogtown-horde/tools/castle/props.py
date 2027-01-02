# What stands about inside Casa Loma, for models/castle.json (loaded only when the player goes in).
# python3 props.py SRC OUT.glb     (Blender as a Python module: pip install bpy; or blender -b -P props.py -- SRC OUT.glb)
# SRC holds the source models named in README.md, each in its own folder
import bpy, sys, os
from mathutils import Vector as V, Matrix as M
src, out = (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])[:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
# name: file, height (or length, for a wide thing) in metres, which axis that is, triangles, texture size, roughness
WANT = {
    'Armour': ('armour/m.glb', 2.0, 2, 3000, 512, 0.42), 'Chandelier': ('chandelier/m.glb', 2.6, 2, 2600, 256, 0.6), 'Hay': ('hay/m.glb', 1.45, 1, 700, 512, 1.0),
    'Chair': ('ArmChair_01/ArmChair_01.gltf', 1.12, 2, 2000, 512, 0.75), 'Clock': ('vintage_grandfather_clock_01/vintage_grandfather_clock_01.gltf', 2.25, 2, 2200, 512, 0.5),
    'Barrel': ('wine_barrel_01/wine_barrel_01.gltf', 0.95, 2, 900, 512, 0.7), 'Trunk': ('wooden_crate_01/wooden_crate_01.gltf', 1.25, 0, 800, 512, 0.7),
    'Pot': ('potted_plant_01/potted_plant_01.gltf', 0.4, 2, 900, 512, 0.8), 'Painting': ('fancy_picture_frame_01/fancy_picture_frame_01.gltf', 1.7, 0, 900, 512, 0.55), 'Bust': ('marble_bust_01/marble_bust_01.gltf', 0.75, 2, 2600, 256, 0.4)}
def shrink(img, n):
    if max(img.size) > n: k = n / max(img.size); img.scale(max(1, int(img.size[0] * k)), max(1, int(img.size[1] * k)))
for name, (f, size, axis, tris, tex, rough) in WANT.items():
    old = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(src, f)); new = [o for o in sc.objects if o not in old]; ms = [o for o in new if o.type == 'MESH' and not (name == 'Pot' and ('leaves' in o.name or 'stem' in o.name))]
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.convert(target='MESH')
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for q in new:
        try:
            if q != o: bpy.data.objects.remove(q)
        except ReferenceError: pass
    for m in list(o.modifiers): o.modifiers.remove(m)
    p = [v.co for v in o.data.vertices]; lo = V([min(q[i] for q in p) for i in range(3)]); hi = V([max(q[i] for q in p) for i in range(3)]); k = size / (hi - lo)[axis]
    o.data.transform(M.Scale(k, 4) @ M.Translation(V((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))) # centred, standing on the floor
    n = sum(len(q.vertices) - 2 for q in o.data.polygons)
    if n > tris:
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / n; bpy.ops.object.modifier_apply(modifier='d')
    for s in o.material_slots:
        b = next((x for x in s.material.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        for key in ('Metallic', 'Roughness'): # one number instead of a picture: a phone is short of graphics memory
            for l in list(b.inputs[key].links): s.material.node_tree.links.remove(l)
        b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = 0.75 if name == 'Armour' else 0.0
        for x in s.material.node_tree.nodes:
            if x.type == 'TEX_IMAGE' and x.image: shrink(x.image, tex)
    print(name, len(ms), 'parts', sum(len(q.vertices) - 2 for q in o.data.polygons), 'triangles', [round(v, 2) for v in o.dimensions], len(o.material_slots), 'materials')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=82, export_yup=True)
