# Blender (headless): render a Forma GLB as a studded Roblox-plastic toy in a lit studio,
# optionally as an exploded view.
#
#   blender -b --factory-startup --python-exit-code 1 -P render_studded.py -- model.glb out.png
#       [--studs 40] [--view hero|side|front|top] [--explode 0.0] [--samples 96]
#       [--res 1600x1200] [--no-studs] [--eevee]
#
# The stud tile is generated here (no image file needed): each part keeps its own colour,
# with soft round studs box-projected over it at a fixed world size (--studs = studs along
# the model's longest side). Green-ish emissive parts glow.
import argparse, math, os, sys, tempfile
import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("glb"); ap.add_argument("png")
ap.add_argument("--studs", type=float, default=40)
ap.add_argument("--view", default="hero", choices=["hero", "hero_r", "side", "side_r", "front", "top"],
                help="_r = from the +Y side (for details only on that side)")
ap.add_argument("--explode", type=float, default=0.0, help="push parts out from the centre (0.5 = half the model size)")
ap.add_argument("--samples", type=int, default=96)
ap.add_argument("--res", default="1600x1200")
ap.add_argument("--no-studs", action="store_true")
ap.add_argument("--tile", default="", help="stud tile PNG (2x2 studs, mid grey ~0.5), e.g. the real one Roblox Studio ships; see scripts/roblox_studs.py")
ap.add_argument("--eevee", action="store_true", help="faster, slightly flatter")
a = ap.parse_args(argv)
a.glb, a.png = os.path.abspath(a.glb), os.path.abspath(a.png)  # Blender resolves relative saves oddly

if not bpy.app.background or bpy.data.filepath or bpy.data.is_dirty:
    raise RuntimeError("Run this script in a fresh background process with --factory-startup.")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a.glb)
sc = bpy.context.scene
objs = [o for o in sc.objects if o.type == "MESH"]
if not objs:
    sys.exit("no meshes in " + a.glb + " (did you export with --scene?)")


def bounds(obs):
    pts = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


lo, hi = bounds(objs)
ctr, size = (lo + hi) / 2, max(hi - lo)

# ---- exploded view: move every part away from the model centre along its own offset ----
if a.explode > 0:
    # classic exploded view: every part's centre moves away from the model centre in
    # proportion to its distance, so small bits (rivets, bolts) stay with what they sit on
    for o in objs:
        olo, ohi = bounds([o])
        o.location += ((olo + ohi) / 2 - ctr) * a.explode * 2
    bpy.context.view_layer.update()
    lo, hi = bounds(objs)
    ctr, size = (lo + hi) / 2, max(hi - lo)

# ---- procedural stud tile: 2x2 studs, grey around 1.0 so it only shades the part colour ----
N = 256
yy, xx = np.mgrid[0:N, 0:N] / N * 2.0                # 2 studs across the tile
fx, fy = xx % 1.0 - 0.5, yy % 1.0 - 0.5              # position inside one stud cell
r = np.sqrt(fx * fx + fy * fy)
R = 0.3
inside = np.clip((R - r) / 0.025, 0, 1)                # soft stud edge
dome = np.sqrt(np.clip(1 - (r / R) ** 2, 0, 1))        # height of the stud cap
light = 0.5 + 0.5 * np.clip(-fx - fy, -R, R) / R       # lit from the top-left
ring = np.exp(-((r - R - 0.03) / 0.03) ** 2) * np.clip(fx + fy + 0.2, 0, 1)  # small shadow lower-right
val = 0.5 + inside * (0.12 * dome + 0.12 * (light - 0.5)) - 0.12 * ring
_tmp = bpy.data.images.new("stud_tile_gen", N, N, alpha=False)
px = np.dstack([val, val, val, np.ones_like(val)]).astype(np.float32)
_tmp.pixels.foreach_set(px[::-1].ravel())
# write it out and load it back: Cycles in background mode does not see in-memory images
_tile_path = os.path.join(tempfile.mkdtemp(), "stud_tile.png")
_tmp.filepath_raw, _tmp.file_format = _tile_path, "PNG"
_tmp.save()
_auto = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "roblox-stud-tile-128.png")
if not a.tile and os.path.exists(_auto):
    a.tile = _auto       # made once by: python3 scripts/roblox_studs.py assets/  (reads your own Studio install)
if not a.tile and not a.no_studs:
    print("NOTE: using drawn round studs. For the real Roblox studs run: python3 scripts/roblox_studs.py assets/")
img = bpy.data.images.load(os.path.abspath(a.tile) if a.tile else _tile_path)
img.colorspace_settings.name = "Non-Color"
tile_world = size / a.studs * 2


def stud_material(mat):
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        return
    N_, L = nt.nodes, nt.links
    base_in = bsdf.inputs["Base Color"]
    col = tuple(base_in.default_value)
    if not a.no_studs:
        tc = N_.new("ShaderNodeTexCoord")
        mp = N_.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile_world,) * 3
        L.new(tc.outputs["Object"], mp.inputs["Vector"])
        tx = N_.new("ShaderNodeTexImage"); tx.image = img; tx.projection = "BOX"; tx.projection_blend = 0.25
        tx.interpolation = "Cubic"
        L.new(mp.outputs["Vector"], tx.inputs["Vector"])
        src = base_in.links[0].from_socket if base_in.is_linked else None
        rgb = N_.new("ShaderNodeRGB"); rgb.outputs[0].default_value = col
        ramp = N_.new("ShaderNodeValToRGB")  # tile 0.38..0.62 -> 0.8..1.15 multiplier
        ramp.color_ramp.elements[0].position = 0.38; ramp.color_ramp.elements[0].color = (0.8, 0.8, 0.8, 1)
        ramp.color_ramp.elements[1].position = 0.62; ramp.color_ramp.elements[1].color = (1.15, 1.15, 1.15, 1)
        L.new(tx.outputs["Color"], ramp.inputs["Fac"])
        mix = N_.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        L.new(src if src else rgb.outputs[0], mix.inputs[6]); L.new(ramp.outputs["Color"], mix.inputs[7])
        L.new(mix.outputs[2], base_in)
        bump = N_.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6
        bump.inputs["Distance"].default_value = tile_world * 0.08
        L.new(tx.outputs["Color"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # glowing parts: keep their emission, make it visible in the render
    try:  # only parts the GLB marked emissive (Blender's default emission colour is white, strength 0)
        es, ec = bsdf.inputs["Emission Strength"], bsdf.inputs["Emission Color"]
        if es.default_value > 0 and (ec.is_linked or max(ec.default_value[:3]) > 0.05):
            es.default_value = 1.6  # higher washes cyan to white under AgX
    except KeyError:
        pass
    # clean toy plastic / painted metal
    rr = bsdf.inputs["Roughness"]
    if not rr.is_linked: rr.default_value = min(max(rr.default_value, 0.28), 0.55)
    m = bsdf.inputs["Metallic"]
    if not m.is_linked: m.default_value = min(m.default_value, 0.35)
    try:
        bsdf.inputs["Coat Weight"].default_value = 0.2; bsdf.inputs["Coat Roughness"].default_value = 0.15
    except KeyError:
        pass


for mat in {s.material for o in objs for s in o.material_slots if s.material}:
    if mat.use_nodes:
        stud_material(mat)
for o in objs:
    o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True

# ---- studio: floor, soft world, key / rim / fill / top area lights ----
floor_mat = bpy.data.materials.new("floor"); floor_mat.use_nodes = True
fb = floor_mat.node_tree.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = (0.42, 0.46, 0.55, 1); fb.inputs["Roughness"].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=size * 14, location=(ctr.x, ctr.y, lo.z))
bpy.context.object.data.materials.append(floor_mat)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.62, 0.75, 1); bg.inputs[1].default_value = 0.2


def area(name, energy, sz, off, color):
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA")); sc.collection.objects.link(o)
    o.data.energy, o.data.size, o.data.color = energy, sz, color
    o.location = ctr + off
    o.rotation_euler = (ctr - o.location).to_track_quat("-Z", "Y").to_euler()


s = size
area("key", 320 * s * s / 4, s * 0.9, Vector((s * 0.9, -s * 1.1, s * 1.2)), (1.0, 0.95, 0.88))
area("rim", 300 * s * s / 4, s * 0.6, Vector((-s * 0.8, s * 1.2, s * 0.9)), (0.8, 0.88, 1.0))
area("fill", 70 * s * s / 4, s * 1.5, Vector((-s * 1.3, -s * 0.6, s * 0.4)), (0.9, 0.93, 1.0))
area("top", 50 * s * s / 4, s * 1.2, Vector((0, 0, s * 1.6)), (1, 1, 1))

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 70
d = {"hero": (1.0, -1.15, 0.55), "hero_r": (1.0, 1.15, 0.55), "side": (0.02, -1, 0.15), "side_r": (0.02, 1, 0.15),
     "front": (1, -0.05, 0.2), "top": (0.01, -0.3, 1)}[a.view]
d = Vector(d).normalized()
aim = ctr + Vector((0, 0, -(hi.z - lo.z) * 0.05))
cam.location = aim + d * s * 2.5
cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.clip_end = s * 50

rx, ry = (int(v) for v in a.res.lower().split("x"))
sc.render.resolution_x, sc.render.resolution_y = rx, ry
if a.eevee:
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
else:
    sc.render.engine = "CYCLES"
    sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
    try:  # use the GPU when there is one (Metal, CUDA, OptiX, HIP)
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("METAL", "OPTIX", "CUDA", "HIP"):
            try:
                prefs.compute_device_type = kind; prefs.get_devices()
                if any(dv.type != "CPU" for dv in prefs.devices):
                    for dv in prefs.devices: dv.use = True
                    sc.cycles.device = "GPU"; break
            except TypeError:
                continue
    except Exception as e:
        print("gpu:", e)
try:
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
except TypeError:
    pass
sc.render.filepath = a.png
bpy.ops.render.render(write_still=True)
print("rendered", a.png, "parts", len(objs))
