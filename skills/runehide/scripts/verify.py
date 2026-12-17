"""blender -b --factory-startup --python-exit-code 1 -P verify.py -- OUTPUT_DIR"""

import hashlib
import json
import math
import re
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    """Always open the source first, in an untouched background process."""
    if path.suffix == ".blend":
        result = bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if path.suffix == ".fbx":
            result = bpy.ops.import_scene.fbx(
                filepath=str(path), use_image_search=False, use_anim=False
            )
        else:
            result = bpy.ops.import_scene.gltf(
                filepath=str(path), import_pack_images=True, disable_bone_shape=True
            )
    require(result == {"FINISHED"}, "Blender could not load the file")
    objects = list(bpy.context.scene.objects)
    if path.suffix == ".blend":
        # The editable scene can also contain lights, a backdrop and a camera.
        objects = [
            o for o in objects if o.type == "ARMATURE" or (o.type == "MESH" and o.find_armature())
        ]
    require(
        sorted(o.type for o in objects) == ["ARMATURE", "MESH"],
        "Expected one armature and one skinned mesh",
    )
    rig, skin = sorted(objects, key=lambda o: o.type)
    require(skin.find_armature() == rig, "Mesh is detached from the rig")
    for obj in objects:
        s = obj.matrix_world.to_scale()
        require(
            obj.matrix_world.determinant() > 0 and min(s) > 0 and max(s) / min(s) < 1.0001,
            f"Invalid, reflected or nonuniform scale on {obj.name}",
        )
    return rig, skin


def check_shells(mesh):
    """Closed individual shells are intentional. Do not weld them together."""
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        require(all(v.link_edges for v in bm.verts), "Loose vertex")
        require(
            all(e.is_manifold and e.is_contiguous for e in bm.edges),
            "Open shell, non-manifold edge or inconsistent winding",
        )
        pending = set(bm.faces)
        count = 0
        while pending:
            face = pending.pop()
            origin = face.verts[0].co.copy()
            visit = [face]
            volume3 = 0
            while visit:
                face = visit.pop()
                volume3 += face.normal.dot(face.calc_center_median() - origin) * face.calc_area()
                for edge in face.edges:
                    for other in edge.link_faces:
                        if other in pending:
                            pending.remove(other)
                            visit.append(other)
            require(volume3 > 0, f"Inverted or zero-volume shell near {tuple(origin)}")
            count += 1
        return count
    finally:
        bm.free()


def check_mesh(mesh, expected, path):
    mesh.calc_loop_triangles()
    tris = mesh.loop_triangles
    require(
        0 < len(tris) <= 20000 and len(tris) == expected,
        f"Triangle count {len(tris)} differs from {expected} or exceeds budget",
    )
    require(all(p.loop_total in (3, 4) for p in mesh.polygons), "Unexpected n-gon")
    require(all(t.area > 1e-14 for t in tris), "Degenerate triangle")
    uv = mesh.uv_layers.active
    require(
        uv and all(-1e-6 <= x <= 1.000001 for l in uv.data for x in l.uv),
        "Missing UVs or coordinates outside the atlas",
    )
    for tri in tris:
        a, b, c = [uv.data[i].uv for i in tri.loops]
        require(abs((b - a).cross(c - a)) > 1e-12, f"Collapsed UV on triangle {tri.index}")
    # glTF splits vertices along UV and normal seams, so test closure before that split.
    return check_shells(mesh) if path.suffix != ".glb" else None


def check_texture(mesh, path, atlas):
    require(len(mesh.materials) == 1 and mesh.materials[0], "Expected one material")
    nodes = mesh.materials[0].node_tree.nodes
    shader = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    require(shader and shader.inputs["Base Color"].is_linked, "Unlinked base color")
    tex = shader.inputs["Base Color"].links[0].from_node
    require(tex.type == "TEX_IMAGE" and tex.image, "Missing atlas texture")
    image = tex.image
    require(min(image.size) > 0 and image.has_data, "Undecodable atlas")
    require(
        image.packed_file and image.packed_file.data == atlas,
        "Packed texture differs from atlas.png or is missing",
    )
    if path.suffix != ".blend":
        require(atlas in path.read_bytes(), "Atlas bytes missing from export")
    if path.suffix != ".fbx":
        require(tex.interpolation == "Closest", "Expected nearest sampling")
    return tex.interpolation


def points(skin):
    bpy.context.view_layer.update()
    obj = skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def check_rig(rig, skin, names, before):
    bones = rig.data.bones
    require(sorted(bones.keys()) == sorted(names) and len(bones) > 1, "Bone names differ")
    roots = [b for b in bones if not b.parent]
    require(len(roots) == 1 and roots[0].name == "Root", "Expected one top-level Root")
    require((rig.matrix_world @ roots[0].head_local).length < 1e-4, "Root moved off origin")
    groups = {g.index: g.name for g in skin.vertex_groups if g.name in bones}
    assigned = {}
    maximum = 0
    for v in skin.data.vertices:
        links = [g for g in v.groups if g.group in groups and g.weight > 0]
        require(
            1 <= len(links) <= 4 and abs(sum(g.weight for g in links) - 1) < 1e-4,
            f"Invalid influence count or total weight at vertex {v.index}",
        )
        maximum = max(maximum, len(links))
        for g in links:
            assigned.setdefault(groups[g.group], []).append(v.index)
    require("Root" not in assigned, "Root must remain unweighted")

    moved = {}
    for name, indices in sorted(assigned.items()):
        bone = rig.pose.bones[name]
        basis = bone.matrix_basis.copy()
        try:
            bone.matrix_basis = basis @ Matrix.Rotation(math.radians(8), 4, "X")
            after = points(skin)
            moved[name] = sum((after[i] - before[i]).length > 1e-5 for i in indices)
            require(moved[name], f"No deformation when rotating {name}")
            # A chain can carry descendants. Siblings and unrelated limbs must stay fixed.
            allowed = set(indices)
            for child in bone.children_recursive:
                allowed.update(assigned.get(child.name, ()))
            if any(
                (a - b).length > 1e-4
                for i, (a, b) in enumerate(zip(after, before))
                if i not in allowed
            ):
                raise ValueError(f"Rotating {name} moved vertices outside its branch")
        finally:
            bone.matrix_basis = basis
    require(
        max((a - b).length for a, b in zip(points(skin), before)) < 1e-4,
        "Pose failed to return to rest",
    )
    return maximum, moved


def inspect(path, manifest, atlas):
    rig, skin = load(path)
    shells = check_mesh(skin.data, manifest["triangles"], path)
    filtering = check_texture(skin.data, path, atlas)
    if "parents" in manifest:
        require(
            {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
            == manifest["parents"],
            "Skeleton differs from the recipe",
        )
    before = points(skin)
    require(len(before) == len(skin.data.vertices), "Unexpected vertex-changing modifier")
    require(all(math.isfinite(x) for p in before for x in p), "Invalid world coordinates")
    low, high = [[op(axis) for axis in zip(*before)] for op in (min, max)]
    size = [b - a for a, b in zip(low, high)]
    require(abs(low[2]) < 1e-4, "Creature is off the ground plane")
    require(
        len(manifest["size"]) == 3
        and all(a > 0 and math.isclose(a, b, abs_tol=1e-4) for a, b in zip(size, manifest["size"])),
        f"Unexpected world size {size}",
    )
    maximum, moved = check_rig(rig, skin, manifest["bones"], before)
    return {
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "bounds": [low, high],
        "vertices": len(before),
        "closed_shells": shells,
        "interpolation": filtering,
        "parents": {b.name: b.parent.name if b.parent else None for b in rig.data.bones},
        "max_influences": maximum,
        "pose_8deg_moved_vertices": moved,
        "vertices_moved_outside_branch": 0,
    }


def main():
    require(
        bpy.app.background and not bpy.data.filepath and not bpy.data.is_dirty,
        "Use a fresh background Blender process with --factory-startup",
    )
    folder = Path(sys.argv[sys.argv.index("--") + 1]).resolve(strict=True)
    source = folder / "manifest.json"
    report = folder / "verified.json"
    # Never leave a stale success marker after a failed recheck.
    if report.exists():
        require(
            json.loads(report.read_text("utf-8")).get("tool") == "Runehide",
            "Refusing to replace unrelated verified.json",
        )
        report.unlink()
    manifest = json.loads(source.read_text("utf-8"))
    name = manifest["name"]
    require(re.fullmatch(r"[A-Z][A-Za-z0-9]*", name), "Use a PascalCase creature name")
    require(
        isinstance(manifest["fingerprint"], str) and manifest["fingerprint"],
        "Missing build fingerprint",
    )
    atlas = (folder / "atlas.png").read_bytes()
    require(
        hashlib.sha256(atlas).hexdigest() == manifest["atlas_sha256"],
        "atlas.png does not match the manifest",
    )
    rows = []
    for ext in (".blend", ".fbx", ".glb"):
        path = folder / (name + ext)
        try:
            row = inspect(path, manifest, atlas)
            if rows:
                require(row["parents"] == rows[0]["parents"], "Bone hierarchy changed")
                require(
                    row["pose_8deg_moved_vertices"].keys()
                    == rows[0]["pose_8deg_moved_vertices"].keys(),
                    "Weighted bones changed",
                )
                require(
                    all(
                        abs(x - y) < 1e-4
                        for a, b in zip(rows[0]["bounds"], row["bounds"])
                        for x, y in zip(a, b)
                    ),
                    "World bounds changed",
                )
            rows.append(row)
        except Exception as exc:
            raise RuntimeError(f"Verification failed for {path.name} — {exc}") from exc
    result = {
        "tool": "Runehide",
        "status": "PASS",
        "blender": bpy.app.version_string,
        "name": name,
        "fingerprint": manifest["fingerprint"],
        "triangles": manifest["triangles"],
        "bones": sorted(manifest["bones"]),
        "size": manifest["size"],
        "atlas_sha256": manifest["atlas_sha256"],
        "files": rows,
    }
    report.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Verified {name} in Blender, FBX and GLB. See {report}")


if __name__ == "__main__":
    main()
