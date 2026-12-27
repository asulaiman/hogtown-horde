# Joins the seven baked buildings into one file:  blender -b -P merge.py -- out.glb a.glb b.glb ...
import bpy, sys
OUT, *IN = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in IN: bpy.ops.import_scene.gltf(filepath=f)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='AUTO', export_animations=False)
