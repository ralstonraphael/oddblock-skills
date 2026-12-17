"""Private worker for make.py. Run in a fresh, background Blender process."""

import hashlib
import json
import re
import runpy
import sys
from math import isfinite, radians
from pathlib import Path

import bpy
from mathutils import Euler
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from kit import AT, Model
from paint import paint
from studio import setup


def check_contact(m):
    """Reject disconnected ornament clusters. Check the rest pose before export."""
    tree = BVHTree.FromPolygons(m.points, m.faces)
    parent = list(range(len(m.points)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def link(i, j):
        parent[root(i)] = root(j)

    for f in m.faces:
        for i in f[1:]:
            link(f[0], i)
    for i, j in tree.overlap(tree):
        link(m.faces[i][0], m.faces[j][0])
    islands = {}
    for i in range(len(parent)):
        islands.setdefault(root(i), []).append(i)
    if len(islands) > 1:
        details = []
        for island in sorted(islands.values(), key=len, reverse=True)[1:8]:
            center = [round(sum(m.points[i][d] for i in island) / len(island), 3) for d in range(3)]
            details.append(f"{m.groups[island[0]]} near {center}")
        raise ValueError(
            "Detached or buried geometry. Intersect each root with its support: " + ", ".join(details)
        )


def manifest(m, ob, out, view):
    triangles = sum(len(face) - 2 for face in m.faces)
    if triangles > 20000:
        raise ValueError(f"{triangles} triangles. Reduce repeated parts or ring counts.")

    def sha(data):
        return hashlib.sha256(data).hexdigest()

    atlas_hash = sha((out / "atlas.png").read_bytes())
    layout = {b: [p, [round(v, 6) for v in pos]] for b, (pos, p) in m.bones.items()}
    identity = [
        m.name,
        [[round(v, 6) for v in p] for p in m.points],
        m.faces,
        [[round(t, 8) for t in uv] for uv in m.uv],
        layout,
        m.groups,
        {k: list(v) for k, v in m.targets.items()},
        atlas_hash,
    ]
    fp = sha(json.dumps(identity, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())
    return dict(
        name=m.name,
        triangles=triangles,
        vertices=len(m.points),
        bones=list(m.bones),
        size=list(ob.dimensions),
        fingerprint=fp,
        atlas_sha256=atlas_hash,
        view=view,
        tiles=sorted({m.remap.get(t, t) for t in m.used}),
        remap=m.remap,
        parents={n: v[1] for n, v in m.bones.items()},
        blender=bpy.app.version_string,
    )


def render(scene, frame, view, path, w, h, samples):
    scene.render.filepath = str(path)
    scene.cycles.samples = samples
    bpy.context.view_layer.update()
    frame(view, w, h)
    bpy.ops.render.render(write_still=True)


def silhouette(scene, frame, view, out):
    """Show only the contour, from the same angle as the small color proof."""
    layer = bpy.context.view_layer
    floor = scene.objects["BG_Slate"]
    background = scene.world.node_tree.nodes["Background"].inputs[0]
    old_color = tuple(background.default_value)
    override = bpy.data.materials.new("Outline")
    override.use_nodes = True
    nodes = override.node_tree.nodes
    white = nodes.new("ShaderNodeEmission")
    white.inputs["Color"].default_value = (1, 0.96, 0.86, 1)
    override.node_tree.links.new(white.outputs[0], nodes["Material Output"].inputs[0])
    try:
        layer.material_override = override
        floor.hide_render = True
        background.default_value = (0.004, 0.014, 0.04, 1)
        render(scene, frame, view, out / "outline.png", 96, 96, 8)
    finally:
        layer.material_override = None
        floor.hide_render = False
        background.default_value = old_color
        bpy.data.materials.remove(override)


def save(scene, frame, view, out, name, skin, arm, image):
    center, q = frame(view, 1728, 1296)
    scene.cycles.samples = 24
    scene.render.filepath = "//" + name + ".png"
    image.filepath_raw = "//atlas.png"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                sp = area.spaces.active
                rv = sp.region_3d
                rv.view_perspective = "ORTHO"
                rv.view_rotation = q
                rv.view_location = center
                rv.view_distance = scene.camera.data.ortho_scale * 1.18
                sp.overlay.show_overlays = False
                sp.shading.type = "MATERIAL"
                sp.shading.studiolight_background_alpha = 0
            if area.type == "IMAGE_EDITOR":
                area.spaces.active.image = image
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (name + ".blend")), compress=True)


def main():
    if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError("Start with make.py in a clean background Blender.")
    recipe, output, mode, views, override, *swaps = sys.argv[sys.argv.index("--") + 1 :]
    out = Path(output)
    recipe = Path(recipe)
    out.mkdir(parents=True, exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "NONE"
    spec = runpy.run_path(str(recipe))
    name = spec["NAME"] if override == "-" else override
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]{0,39}", name):
        raise ValueError("NAME should be a short PascalCase identifier.")
    scene.name = name
    view = spec.get("VIEW", (0.74, -1, 0.36))
    if len(view) != 3 or not all(isfinite(x) for x in view) or sum(x * x for x in view) < 0.01:
        raise ValueError("VIEW needs a nonzero camera direction")
    m = Model(name)
    m.remap = dict(spec.get("SWAP", {}))
    for pair in swaps:
        k, v = pair.split("=", 1)
        m.remap[k] = v
    for k, v in m.remap.items():
        if k not in AT["tiles"] or v not in AT["tiles"]:
            raise ValueError(f"Unknown tile in {k}={v}")
    spec["build"](m)
    check_contact(m)
    visible = {m.remap.get(k, k) for k in m.used}
    ramps = spec.get("RAMPS", {})
    patches = spec.get("PIXELS", {})
    if (set(ramps) | set(patches)) - visible:
        print("Unused paint:", (set(ramps) | set(patches)) - visible)
    mat, image = paint(out, ramps, patches)
    skin, arm = m.finish(mat)
    report = manifest(m, skin, out, view)
    if mode != "preview":
        bpy.ops.export_scene.fbx(
            filepath=str(out / (name + ".fbx")),
            use_selection=True,
            object_types={"MESH", "ARMATURE"},
            apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Z",
            axis_up="Y",
            add_leaf_bones=False,
            bake_anim=False,
            path_mode="COPY",
            embed_textures=True,
            use_triangles=True,
        )
        bpy.ops.export_scene.gltf(
            filepath=str(out / (name + ".glb")),
            export_format="GLB",
            use_selection=True,
            export_animations=False,
        )
    frame = setup(scene, skin, arm)
    if mode != "check":
        w, h, samples = (864, 648, 5) if mode == "preview" else (1728, 1296, 18)
        render(scene, frame, view, out / (name + ".png"), w, h, samples)
        if views == "views":
            for label, angle in [
                ("front", (0, -1, 0.102)),
                ("side", (1, 0, 0.152)),
                ("back", (-0.47, 1, 0.473)),
            ]:
                render(scene, frame, angle, out / (label + ".png"), 640, 540, 5)
            render(scene, frame, view, out / "small.png", 128, 128, 8)
            silhouette(scene, frame, view, out)
            if spec.get("POSE"):
                pose = spec["POSE"]
                for key, value in pose.items():
                    arm.pose.bones[key].matrix_basis = (
                        Euler(tuple(radians(x) for x in value)).to_matrix().to_4x4()
                    )
                render(scene, frame, view, out / "pose.png", 960, 800, 7)
                for key in pose:
                    arm.pose.bones[key].matrix_basis = Euler().to_matrix().to_4x4()
                bpy.context.view_layer.update()
    if mode != "preview":
        save(scene, frame, view, out, name, skin, arm, image)
    effective = recipe.read_text(encoding="utf-8")
    if override != "-" or swaps:
        effective += f"\n# Applied command-line overrides.\nNAME = {name!r}\nSWAP = {m.remap!r}\n"
    (out / "recipe.py").write_text(effective, encoding="utf-8")
    report["recipe_sha256"] = hashlib.sha256((out / "recipe.py").read_bytes()).hexdigest()
    (out / "manifest.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", "utf-8")
    print(name, report["triangles"], "triangles,", len(m.bones), "bones,", report["fingerprint"])


if __name__ == "__main__":
    main()
