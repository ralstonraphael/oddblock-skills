"""Orthographic camera and warm/cool stage. Render-only objects stay out of the exports."""

import bpy
from mathutils import Vector as V


def setup(scene, skin, arm):
    world = scene.world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    wn = world.node_tree.nodes
    sky = wn["Background"]
    sky.inputs[0].default_value = (0.53, 0.67, 0.92, 1)
    sky.inputs[1].default_value = 0.68

    def lamp(name, loc, power, size, col):
        obj = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
        scene.collection.objects.link(obj)
        obj.location = loc
        obj.data.color = col
        obj.data.energy = power
        obj.data.shape = "DISK"
        obj.data.size = size
        obj.rotation_euler = (V((0, 0, 2)) - V(loc)).to_track_quat("-Z", "Y").to_euler()
        return obj

    lamp("Key", (-3, -6.5, 9.7), 845, 5, (1, 0.87, 0.715))
    lamp("Fill", (6, -4, 5.6), 450, 5, (0.54, 0.86, 1))
    lamp("Rim", (2.8, 5.9, 8.8), 1035, 4, (1, 0.70, 0.40))
    lamp("Bounce", (-5, 2, 4), 320, 4, (0.45, 0.83, 1))
    lamp("Gold", (-5.8, -3, 4.7), 230, 4, (1, 0.84, 0.64))
    lamp("Face", (1.4, -6.5, 2.9), 114, 4, (1, 0.92, 0.77))
    lamp("Web", (6, -1, 2.7), 159, 3.3, (1, 0.77, 0.45))
    cam = bpy.data.objects.new("CAM_Hero", bpy.data.cameras.new("CAM_Hero"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.exposure = -0.24
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.filter_size = 1.1
    scene.render.use_file_extension = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 8
    cam.data.type = "ORTHO"

    def frame(view, w, h, margin=1.10):
        scene.render.resolution_x = w
        scene.render.resolution_y = h
        v = V(view).normalized()
        q = (-v).to_track_quat("-Z", "Y")
        cam.rotation_euler = q.to_euler()
        coords = [
            q.inverted() @ (o.matrix_world @ v.co)
            for o in [skin.evaluated_get(bpy.context.evaluated_depsgraph_get())]
            for v in o.data.vertices
        ]
        mi, ma = (V(fn(c[i] for c in coords) for i in range(3)) for fn in (min, max))
        cam.data.ortho_scale = max(ma.x - mi.x, (ma.y - mi.y) * w / h) * margin
        center = q @ ((mi + ma) / 2)
        # Keep the bottom camera ray above the floor for wide, low front views.
        setback = (
            max(28, (cam.data.ortho_scale * h / w / 2 - center.z + 0.5) / max(v.z, 0.001))
            if v.z > 0.01
            else 28
        )
        cam.data.clip_end = max(100, setback + cam.data.ortho_scale * 2)
        cam.location = center + v * setback
        return center, q

    def ground():
        bpy.ops.mesh.primitive_plane_add(size=500, location=(0, 0, 0))
        fl = bpy.context.object
        fl.name = "StudioGround"
        m = bpy.data.materials.new("Graphite")
        m.use_nodes = True
        shader = m.node_tree.nodes["Principled BSDF"]
        shader.inputs[0].default_value = (0.027, 0.042, 0.072, 1)
        shader.inputs["Roughness"].default_value = 1
        shader.inputs["Specular IOR Level"].default_value = 0.07
        fl.data.materials.append(m)
        return fl

    floor = ground()
    floor.name = "BG_Slate"
    for thing in list(scene.objects):
        if thing not in (arm, skin):
            thing.hide_set(True)
            thing.hide_select = True
    return frame
