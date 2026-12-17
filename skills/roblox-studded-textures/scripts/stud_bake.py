"""Bake square relief into a mesh's existing UVs. Run in background Blender."""
import argparse
import math
import sys
from pathlib import Path

import bpy
import numpy as np


def check_uv(ob):
    mesh = ob.data
    uv = mesh.uv_layers.active
    if not uv or not uv.active_render or not mesh.polygons:
        raise ValueError("Select the same populated UV map for editing and rendering.")
    for tri in mesh.loop_triangles:
        a, b, c = (uv.data[i].uv for i in tri.loops)
        if not all(-1e-6 <= v <= 1.000001 for p in (a, b, c) for v in p):
            raise ValueError("The bake requires UVs inside the 0–1 square.")
        if abs((b-a).cross(c-a)) < 1e-12:
            raise ValueError("Collapsed UV face. Repair the unwrap before baking.")
    settings = bpy.context.scene.tool_settings
    sync = settings.use_uv_select_sync
    settings.use_uv_select_sync = True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.reveal()
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.uv.select_overlap(extend=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    settings.use_uv_select_sync = sync
    if any(p.select for p in mesh.polygons):
        raise ValueError("Overlapping UVs. Use unique islands for this bake.")


def add_relief(tree, shader, tile, pitch, strength):
    def create(kind, x):
        node = tree.nodes.new('ShaderNode'+kind)
        node.location = (x, -500)
        return node

    coords = create('TexCoord', -1200)
    scale = create('VectorMath', -1000)
    scale.operation = 'SCALE'
    scale.inputs['Scale'].default_value = 1 / pitch
    tex = create('TexImage', -780)
    tex.image = tile
    tex.projection = 'BOX'
    tex.projection_blend = .15
    tex.extension = 'REPEAT'
    bump = create('Bump', -400)
    bump.inputs['Strength'].default_value = strength
    bump.inputs['Distance'].default_value = pitch * .085
    link = tree.links.new
    link(coords.outputs['Object'], scale.inputs[0])
    link(scale.outputs[0], tex.inputs['Vector'])
    link(tex.outputs['Color'], bump.inputs['Height'])
    socket = shader.inputs['Normal']
    if socket.is_linked:
        link(socket.links[0].from_socket, bump.inputs['Normal'])
    link(bump.outputs['Normal'], socket)


def bake(args):
    ctx = bpy.context
    if not bpy.app.background or not bpy.data.filepath or ctx.mode != 'OBJECT':
        raise ValueError("Run on a saved .blend in background Object Mode.")
    ob = ctx.scene.objects.get(args.mesh)
    if not ob or ob.type != 'MESH' or not ob.visible_get() or ob.hide_render:
        raise ValueError("Choose one visible, renderable mesh by exact object name.")
    if not math.isfinite(args.pitch) or args.pitch <= 0 or not 0 < args.strength <= 1:
        raise ValueError("Use positive spacing and strength in (0, 1].")
    if any(abs(s-1) > .0001 for s in ob.matrix_world.to_scale()) or ob.matrix_world.is_negative:
        raise ValueError("Use a bake copy with unit world scale and no reflection.")
    if any(m.show_render and m.type != 'ARMATURE' for m in ob.modifiers):
        raise ValueError("Resolve render modifiers on a separate bake mesh first.")
    if ob.library or ob.get('square_stud_bake'):
        raise ValueError("Start from the local source mesh, not an earlier stud bake.")
    used = {p.material_index for p in ob.data.polygons}
    slots = set(args.slots)
    if not slots or not slots <= used:
        raise ValueError(f"Choose from used zero-based material slots {sorted(used)}.")
    if not ob.material_slots or any(s.material is None for s in ob.material_slots):
        raise ValueError("Assign a material to each slot before baking.")
    for other in ctx.selected_objects:
        other.select_set(False)
    ob.select_set(True)
    ctx.view_layer.objects.active = ob
    if not ob.select_get():
        raise ValueError("Make the mesh selectable.")
    ob.data = ob.data.copy()
    check_uv(ob)
    tile = bpy.data.images.load(str(Path(__file__).resolve().parents[1]/'assets'/'StudHeight.png'))
    tile.colorspace_settings.name = 'Non-Color'
    result = bpy.data.images.new('SquareStudNormal', args.size, args.size, alpha=False)
    result.colorspace_settings.name = 'Non-Color'
    materials = []
    for i, slot in enumerate(ob.material_slots):
        if i not in used:
            continue
        source = slot.material
        mat = source.copy()
        slot.material = mat
        tree = mat.node_tree
        outputs = [n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output] if tree else []
        links = outputs[0].inputs['Surface'].links if len(outputs) == 1 else []
        if not links or links[0].from_node.type != 'BSDF_PRINCIPLED':
            raise ValueError(f"Connect one Principled BSDF directly to the output in {source.name}.")
        shader = links[0].from_node
        materials.append((slot, source, mat))
        if i in slots:
            add_relief(tree, shader, tile, args.pitch, args.strength)
        target = tree.nodes.new('ShaderNodeTexImage')
        target.image = result
        tree.nodes.active = target
    args.out.mkdir(parents=True, exist_ok=False)
    sc = ctx.scene
    engine = sc.render.engine
    sc.render.engine = 'CYCLES'
    samples = sc.cycles.samples
    sc.cycles.samples = 4
    status = bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', normal_r='POS_X',
        normal_g='POS_Y', normal_b='POS_Z', use_clear=True, use_selected_to_active=False,
        margin=16, margin_type='EXTEND', target='IMAGE_TEXTURES', save_mode='INTERNAL')
    if status != {'FINISHED'}:
        raise RuntimeError("Normal bake failed.")
    sc.cycles.samples = samples
    sc.render.engine = engine
    data = np.empty(args.size*args.size*4, dtype=np.float32)
    result.pixels.foreach_get(data)
    if not np.isfinite(data).all() or np.ptp(data[::4]) < .02:
        raise ValueError("Empty or flat bake. Check UV coverage, spacing and material slots.")
    result.filepath_raw = str(args.out/'StudNormal.png')
    result.file_format = 'PNG'
    result.save()
    result.pack()
    # Rebuild from clean copies so no procedural bump is applied twice.
    for slot, source, temporary in materials:
        mat = source.copy()
        slot.material = mat
        bpy.data.materials.remove(temporary)
        tree = mat.node_tree
        output = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
        shader = output.inputs['Surface'].links[0].from_node
        tex = tree.nodes.new('ShaderNodeTexImage')
        tex.image = result
        tex.location = (shader.location.x - 570, shader.location.y - 600)
        normal = tree.nodes.new('ShaderNodeNormalMap')
        normal.location = (shader.location.x - 230, shader.location.y - 600)
        normal.uv_map = ob.data.uv_layers.active.name
        tree.links.new(tex.outputs['Color'], normal.inputs['Color'])
        tree.links.new(normal.outputs['Normal'], shader.inputs['Normal'])
    ob['square_stud_bake'] = True
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out/'Studded.blend'), relative_remap=True)
    print("Studded", ob.name, "slots", sorted(slots))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mesh', required=True)
    parser.add_argument('--slots', type=int, nargs='+', required=True)
    parser.add_argument('--pitch', type=float, required=True)
    parser.add_argument('--strength', type=float, default=.85)
    parser.add_argument('--size', type=int, choices=(512, 1024, 2048, 4096), default=1024)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.out = args.out.resolve()
    bake(args)
