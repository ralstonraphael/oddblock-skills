# Blender (headless): Forma GLB -> FBX for Roblox Studio's 3D importer.
#
#   blender -b --factory-startup --python-exit-code 1 -P glb_to_fbx.py -- model.glb model.fbx
#
# One mesh per named Forma part, material names kept, Y-up / -Z forward, face smoothing
# taken from the GLB normals. Measure a known dimension in Studio before adjusting scale.
import sys
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
import os
glb, fbx = os.path.abspath(argv[0]), os.path.abspath(argv[1])
if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
    raise RuntimeError("Run this script in a fresh background process with --factory-startup.")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not objs:
    sys.exit("no meshes in " + glb + " (did you export with --scene?)")
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, apply_unit_scale=True,
                         axis_forward="-Z", axis_up="Y", mesh_smooth_type="FACE")
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
print(f"fbx {fbx}: {len(objs)} parts, {tris} triangles")
for o in sorted(objs, key=lambda o: o.name):
    print(f"  {o.name}: {sum(len(p.vertices) - 2 for p in o.data.polygons)} tris")
