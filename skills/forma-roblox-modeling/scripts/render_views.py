"""Orthographic reference-style views of a GLB, for comparing against a turnaround sheet.

    blender -b --factory-startup --python-exit-code 1 -P render_views.py -- model.glb out_prefix [--res 1600] [--hero-az 35 --hero-el 22]

Writes out_prefix_side.png, _top.png, _front.png, _back.png (orthographic, white background,
tight framing) and out_prefix_hero.png (3/4 perspective from front-left and above, like most
concept sheets). Flat studio light, emissive parts glow. Model axes: +X forward, Z up
(Forma's convention; the glTF importer turns them into Blender's).

Compare each generated view with the matching panel on your reference sheet.
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("glb")
ap.add_argument("prefix")
ap.add_argument("--res", type=int, default=1600)
ap.add_argument("--hero-az", type=float, default=-35.0, help="degrees around Z from the +X (muzzle) side")
ap.add_argument("--hero-el", type=float, default=22.0)
ap.add_argument("--glow", type=float, default=2.5)
a = ap.parse_args(argv)
glb, prefix = os.path.abspath(a.glb), os.path.abspath(a.prefix)

if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
    raise RuntimeError("Run this script in a fresh background process with --factory-startup.")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in objs:
    for m in o.data.materials:
        if not m or not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if b and b.inputs["Emission Strength"].default_value > 0:
            b.inputs["Emission Strength"].default_value = a.glow
    for poly in o.data.polygons:
        poly.use_smooth = True

lo = Vector((1e9, 1e9, 1e9)); hi = -lo
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
ctr, size = (lo + hi) / 2, hi - lo

sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        continue
sc.render.film_transparent = False
sc.view_settings.view_transform = "Standard"
w = sc.world or bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (1, 1, 1, 1)
bg.inputs["Strength"].default_value = 1.0
for rot, en in (((50, 0, 30), 3.0), ((60, 0, 210), 1.2), ((-40, 0, 120), 0.8)):
    l = bpy.data.lights.new("l", "SUN"); l.energy = en
    lo_ = bpy.data.objects.new("l", l); sc.collection.objects.link(lo_)
    lo_.rotation_euler = [math.radians(v) for v in rot]

cam_d = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam


def look(frm):
    cam.location = frm
    cam.rotation_euler = (ctr - frm).to_track_quat("-Z", "Y").to_euler()


# Blender axes after glTF import: Forma +X stays +X, Forma Z-up stays Z-up, Forma Y -> -Y.
views = {
    "side": (Vector((0, -1, 0)), (size.x, size.z)),     # looking at the model's left side, muzzle right
    "top": (Vector((0, 0, 1)), (size.x, size.y)),
    "front": (Vector((1, 0, 0)), (size.y, size.z)),     # looking down the muzzle
    "back": (Vector((-1, 0, 0)), (size.y, size.z)),
}
D = max(size) * 4
for name, (d, (fw, fh)) in views.items():
    cam_d.type = "ORTHO"
    pad = 1.06
    sc.render.resolution_x = a.res
    sc.render.resolution_y = max(64, int(a.res * fh / fw)) if fw >= fh else a.res
    if fw < fh:
        sc.render.resolution_x = max(64, int(a.res * fw / fh))
    cam_d.ortho_scale = max(fw, fh) * pad
    look(ctr + d * D)
    if name == "top":
        cam.rotation_euler = (0, 0, 0)
        cam.location = ctr + Vector((0, 0, D))
    sc.render.filepath = f"{prefix}_{name}.png"
    bpy.ops.render.render(write_still=True)

cam_d.type = "PERSP"; cam_d.lens = 50
sc.render.resolution_x, sc.render.resolution_y = a.res, int(a.res * 9 / 16)
az, el = math.radians(a.hero_az), math.radians(a.hero_el)
dist = max(size) * 2.2
look(ctr + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * dist)
sc.render.filepath = f"{prefix}_hero.png"
bpy.ops.render.render(write_still=True)
print("views written:", prefix + "_{side,top,front,back,hero}.png")
