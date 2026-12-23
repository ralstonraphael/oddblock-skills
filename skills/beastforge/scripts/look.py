"""Review pictures: outlines, the three forms side by side, and turnaround views. EEVEE only."""
import bpy, math
import numpy as np
from mathutils import Vector as V
VIEWS = dict(hero=(.62, -1, .34), front=(0, -1, .06), side=(1, 0, .08), back=(-.55, 1, .45), yard=(.5, -1, .85))
GROW = (1, 1.35, 1.8)       # display size of the three forms, as in a game that scales pets when they evolve


def points(obs):
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in obs:
        e = o.evaluated_get(dg); me = e.to_mesh()
        a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3)
        m = np.array(o.matrix_world); out.append(a @ m[:3, :3].T + m[:3, 3]); e.to_mesh_clear()
    return np.concatenate(out)


def camera():
    s = bpy.context.scene
    if not s.camera:
        s.camera = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM')); s.collection.objects.link(s.camera)
    return s.camera


def frame(P, view, w, h, margin=1.1):
    cam = camera(); v = V(view).normalized(); q = (-v).to_track_quat('-Z', 'Y'); R = np.array(q.to_matrix())
    c = P @ R; lo, hi = c.min(0), c.max(0)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(hi[0] - lo[0], (hi[1] - lo[1]) * w / h) * margin
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.rotation_euler = q.to_euler(); cam.location = V(R @ ((lo + hi) / 2)) + v * 80; cam.data.clip_end = 3000
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100


def shoot(path):
    s = bpy.context.scene; tmp = path.with_suffix('.tmp.png'); s.render.filepath = str(tmp)
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(tmp)); a = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im); tmp.unlink()
    return a


def save(a, path):
    H, W = a.shape[:2]; im = bpy.data.images.new('sheet', W, H)
    im.pixels = np.concatenate([a[..., :3], np.ones((H, W, 1))], -1).astype(np.float32).ravel()
    im.filepath_raw = str(path); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)


def only(obs, k):
    for i, o in enumerate(obs): o.hide_render = i != k


def outlines(obs, path):
    """Each form filling a 96 px square, shape only. Returns the masks."""
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.render.film_transparent = True
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    masks = []
    for k, o in enumerate(obs):
        only(obs, k); P = points([o]); frame(P, VIEWS['hero'], 96, 96); masks.append(shoot(path)[..., 3] > .5)
    big = np.concatenate([np.pad(np.kron(m, np.ones((4, 4))), 12) for m in masks], 1)
    save(np.repeat(1 - .92 * big[..., None], 3, -1), path); s.render.film_transparent = False
    return masks


def studio(s, samples):
    s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = samples; s.eevee.use_raytracing = False
    w = s.world or bpy.data.worlds.new('World'); s.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes.get('Background')
    if not bg:
        bg = nt.nodes.new('ShaderNodeBackground'); o = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], o.inputs[0])
    bg.inputs[0].default_value = (.50, .64, .90, 1); bg.inputs[1].default_value = .75
    for n, d, e, c, a in (('Key', (-.55, -1, 1.25), 3.0, (1, .90, .76), 4), ('Rim', (.7, 1, .9), 2.4, (1, .80, .58), 4), ('Fill', (1, -.5, .4), .9, (.62, .84, 1), 10)):
        o = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); s.collection.objects.link(o)
        o.data.energy, o.data.color, o.data.angle = e, c, math.radians(a); o.rotation_euler = (-V(d)).to_track_quat('-Z', 'Y').to_euler()
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    s.render.image_settings.color_mode = 'RGBA'
    bpy.ops.mesh.primitive_plane_add(size=900); f = bpy.context.object; f.name = 'Floor'
    m = bpy.data.materials.new('Floor'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs[0].default_value = (.20, .34, .62, 1); b.inputs['Roughness'].default_value = 1; f.data.materials.append(m)


def ladder(obs, arm, path, draft):
    """Base, Medium and Evolved in one picture at growing sizes."""
    x, P, copies = 0, [], []
    width = [float(np.ptp(points([o])[:, 0])) * g for o, g in zip(obs, GROW)]
    for o, g, w in zip(obs, GROW, width):
        c = bpy.data.objects.new('show', o.data); bpy.context.scene.collection.objects.link(c)
        c.scale = (g,) * 3; c.location.x = x + w / 2; x += w * 1.12; copies.append(c)
    for o in obs: o.hide_render = True
    bpy.context.view_layer.update()
    P = points(copies); w, h = (1200, 520) if draft else (1800, 780)
    frame(P, (.30, -1, .30), w, h, 1.05); save(shoot(path), path)
    for c in copies: bpy.data.objects.remove(c)
    for o in obs: o.hide_render = False


def faces(obs, path, bone='head'):
    """Close-ups of the head from the front and from the raised game camera, one row per form."""
    rows = []
    for k, o in enumerate(obs):
        g = o.vertex_groups.get(bone)
        if not g: break
        near = np.array([any(w.group == g.index and w.weight > .5 for w in v.groups) for v in o.data.vertices])
        if not near.any(): break
        only(obs, k); P = points([o])[near]; row = []
        for v in ('front', 'yard'): frame(P, VIEWS[v], 420, 320, 1.25); row.append(shoot(path))
        rows.append(np.concatenate(row, 1))
    if rows: save(np.concatenate(rows[::-1], 0), path)
    for o in obs: o.hide_render = False


def turns(obs, path):
    rows = []
    for k, o in enumerate(obs):
        only(obs, k); P = points([o]); row = []
        for v in ('front', 'side', 'back', 'yard'):
            R = P; frame(R, VIEWS[v], 460, 460, 1.12)
            q = bpy.context.scene.camera.rotation_euler.to_matrix(); c = R @ np.array(q); bpy.context.scene.camera.data.ortho_scale = float(np.ptp(c[:, :2], axis=0).max() * 1.12)
            row.append(shoot(path))
        rows.append(np.concatenate(row, 1))
    save(np.concatenate(rows[::-1], 0), path)
    for o in obs: o.hide_render = False
