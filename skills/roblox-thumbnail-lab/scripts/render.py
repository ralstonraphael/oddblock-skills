"""Run in a headless Blender 5.x process with a staged .blend already loaded."""
import argparse
from fnmatch import fnmatchcase
import json
from pathlib import Path
import sys

import bpy


def add_node(tree, kind, label, x, y):
    node = tree.nodes.new(kind)
    node.label = label
    node.location = (x, y)
    return node


def add_grade(tree, image, settings, label, x, y):
    exposure = add_node(tree, "CompositorNodeExposure", label + " exposure", x, y)
    exposure.inputs["Exposure"].default_value = settings.get("exposure", 0)
    tree.links.new(image, exposure.inputs["Image"])
    hue = add_node(tree, "CompositorNodeHueSat", label + " color", x + 185, y)
    hue.inputs["Saturation"].default_value = settings.get("saturation", 1)
    hue.inputs["Hue"].default_value = settings.get("hue", 0.5)
    tree.links.new(exposure.outputs["Image"], hue.inputs["Image"])
    return hue.outputs["Image"]


def add_group(tree, scene, layer, beauty, current, settings, index, used):
    label = settings["name"]
    patterns = settings["objects"]
    objects = sorted({
        obj.name for obj in layer.objects
        if not obj.hide_render and obj.type not in {"CAMERA", "LIGHT", "EMPTY", "ARMATURE"}
        and any(fnmatchcase(obj.name, pattern) for pattern in patterns)
    })
    if not objects:
        raise ValueError(f"{label} matched no renderable objects")
    overlap = used.intersection(objects)
    if overlap:
        raise ValueError(f"{label} overlaps another group: {', '.join(sorted(overlap))}")
    used.update(objects)
    x = index * 640
    matte = add_node(tree, "CompositorNodeCryptomatteV2", label + " mask", x, -640)
    matte.scene = scene
    matte.layer_name = layer.name + ".CryptoObject"
    matte.matte_id = ", ".join(objects)
    graded = add_grade(tree, beauty, settings, label, x, -280)
    mix = add_node(tree, "ShaderNodeMix", label, x + 400, 50)
    mix.data_type = "RGBA"
    inputs = {socket.name: socket for socket in mix.inputs if socket.enabled}
    tree.links.new(matte.outputs["Matte"], inputs["Factor"])
    tree.links.new(current, inputs["A"])
    tree.links.new(graded, inputs["B"])
    print(f"{label}: {len(objects)} objects", flush=True)
    return next(socket for socket in mix.outputs if socket.enabled)


def configure_textures(spec, spec_dir):
    for name, path in spec.get("relink", {}).items():
        image = bpy.data.images[name]
        image.filepath = str((spec_dir / path).resolve())
        image.reload()
    missing = [
        image.name for image in bpy.data.images
        if image.source == "FILE" and image.users and not image.packed_file
        and not Path(bpy.path.abspath(image.filepath, library=image.library)).is_file()
    ]
    if missing:
        raise ValueError("Relink missing textures before rendering: " + ", ".join(missing))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("spec", type=Path)
    parser.add_argument("output", type=Path, help="Directory for beauty and graded master")
    parser.add_argument("--save-blend", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output = args.output.resolve()
    spec = json.loads(args.spec.read_text())
    scene = bpy.context.scene
    layer = bpy.context.view_layer
    if not scene.camera:
        raise ValueError("The shot needs an active camera")
    configure_textures(spec, args.spec.resolve().parent)
    render = scene.render
    if "resolution" in spec:
        render.resolution_x, render.resolution_y = spec["resolution"]
    render.resolution_percentage = 100
    for name, multiplier in spec.get("light_energy", {}).items():
        light = scene.objects[name]
        if light.type != "LIGHT":
            raise ValueError(f"{name} is not a light")
        light.data.energy *= multiplier

    destination = args.output / "thumbnail.blend"
    if args.save_blend and destination.exists():
        raise FileExistsError(f"An editable project already exists: {destination}")
    args.output.mkdir(parents=True, exist_ok=True)
    render.image_settings.file_format = "PNG"
    render.image_settings.color_mode = "RGBA"
    render.image_settings.color_depth = "8"
    render.use_compositing = True
    layer.use_pass_cryptomatte_object = True
    tree = bpy.data.node_groups.new("Thumbnail grades", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    source = add_node(tree, "CompositorNodeRLayers", "Source render", -660, 60)
    source.scene = scene
    source.layer = layer.name
    beauty = source.outputs["Image"]
    current = add_grade(tree, beauty, spec.get("base", {}), "Background", -480, -280)
    used = set()
    for index, group in enumerate(spec.get("groups", [])):
        current = add_group(tree, scene, layer, beauty, current, group, index, used)
    output = add_node(tree, "NodeGroupOutput", "Graded master", len(spec.get("groups", [])) * 640, 50)
    tree.links.new(current, output.inputs["Image"])

    render.use_compositing = False
    render.filepath = str(args.output / "beauty.png")
    bpy.ops.render.render(write_still=True)
    render.use_compositing = True
    render.filepath = str(args.output / "graded.png")
    bpy.ops.render.render(write_still=True)
    if args.save_blend:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(destination), copy=True)


if __name__ == "__main__":
    main()
