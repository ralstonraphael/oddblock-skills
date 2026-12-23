"""Runs inside Blender. forge.py starts it; do not call it by hand.

blender -b --factory-startup -P worker.py -- RECIPE OUT MODE
"""
import importlib.util, json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector as V
import core, paint, look

FORMS = ('Base', 'Medium', 'Evolved')
clock, T0 = {}, time.time()


def lap(name):
    global T0
    clock[name] = round(time.time() - T0, 2)
    T0 = time.time()


def load(path):
    spec = importlib.util.spec_from_file_location('recipe', path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def image(name, a, path):
    H, W = a.shape[:2]
    im = bpy.data.images.new(name, W, H)
    im.pixels = np.concatenate([a, np.ones((H, W, 1))], -1).astype(np.float32).ravel()
    im.filepath_raw = str(path); im.file_format = 'PNG'; im.save(); im.pack()
    return im


def bake_ao(tex, img, samples, own):
    """One bake for all three forms: they stand 200 studs apart while it runs, so they do not shade each other."""
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples
    s.render.bake.margin = 3
    if not s.world: s.world = bpy.data.worlds.new('World')
    s.world.light_settings.distance = .9
    tex.image = img
    bpy.ops.object.select_all(action='DESELECT')
    for p in core.parts: p['ob'].location.x = 200 * p['stage']
    for p in own: p['ob'].select_set(True)
    bpy.context.view_layer.objects.active = own[0]['ob']
    bpy.ops.object.bake(type='AO', use_clear=False)
    for p in core.parts: p['ob'].location.x = 0


def build(r, out, draft):
    core.D = getattr(r, 'D', 16)
    for k in range(3):
        core.stage = k
        r.build(k)
    W, H = getattr(r, 'SIZE', (1024, 1024))
    used = core.pack(W)
    assert used <= H, f'The atlas needs {used} rows but SIZE has {H}. Lower D or raise SIZE.'
    known = set(r.BONES); used_b = {b for p in core.parts for d in p['wt'] for b in d}
    assert used_b <= known, f'weights name missing bones: {sorted(used_b - known)}'
    s = bpy.context.scene
    col = bpy.data.collections.new(r.NAME); s.collection.children.link(col)
    mat = bpy.data.materials.new(r.NAME); mat.use_nodes = True
    nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = .82; bs.inputs['Specular IOR Level'].default_value = .2
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.interpolation = 'Closest'; nt.nodes.active = tex
    core.realize(col, mat, W, H); lap('shapes')
    S = core.raster(W, H); lap('texels')
    img = bpy.data.images.new('AO', W, H, float_buffer=True)
    img.pixels = np.ones(W * H * 4, np.float32)
    own = [p for p in core.parts if not p.get('twin') and not p.get('shared')]
    bake_ao(tex, img, 8 if draft else 24, own)
    ao = np.clip(np.array(img.pixels[:]).reshape(H, W, 4)[..., 0], 0, 1); lap('occlusion')
    rgb, em = paint.paint(S, core.charts, ao, core.D, r.MATS)
    mask = S['ch'] >= 0
    bc = image('BC', core.dilate(rgb, mask), out / f'{r.NAME}_Color.png')
    ei = image('EM', core.dilate(np.repeat(em[..., None], 3, -1), mask), out / f'{r.NAME}_GlowMask.png')
    image('GL', core.dilate(rgb * em[..., None], mask), out / f'{r.NAME}_Glow.png')
    ei.colorspace_settings.name = 'Non-Color'
    tex.image = bc; nt.links.new(tex.outputs[0], bs.inputs['Base Color'])
    et = nt.nodes.new('ShaderNodeTexImage'); et.interpolation = 'Closest'; et.image = ei
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = getattr(r, 'GLOW', 1.6)
    nt.links.new(et.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], bs.inputs['Emission Strength'])
    nt.links.new(tex.outputs[0], bs.inputs['Emission Color'])
    bpy.data.images.remove(img); lap('paint')
    arm = core.rig(r.NAME, col, r.BONES, getattr(r, 'IKS', ()))
    obs = []
    for k, form in enumerate(FORMS):
        mine = [p['ob'] for p in core.parts if p['stage'] == k]
        bpy.ops.object.select_all(action='DESELECT')
        for o in mine:
            o.data.uv_layers.remove(o.data.uv_layers['AT']); o.data.attributes.remove(o.data.attributes['chart'])
            o.select_set(True)
        bpy.context.view_layer.objects.active = mine[0]
        bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = ob.data.name = f'{r.NAME}_{form}'
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='EAR_CLIP')
        bm.to_mesh(ob.data); bm.free()
        ob.parent = arm
        ob.modifiers.new('Armature', 'ARMATURE').object = arm
        obs.append(ob)
    bpy.context.view_layer.update(); lap('rig')
    fill = float(mask.mean())
    return obs, arm, dict(atlas=[W, H], atlas_used=round(fill, 3))


def bend(ob, arm):
    """Pose every bone a little and report the edge that grows most, as a share of body size."""
    rest = look.points([ob])
    for b in arm.pose.bones:
        for c in b.constraints: c.mute = True
        if b.parent and b.bone.use_deform:
            s = -1 if b.name.endswith('_R') else 1
            R = b.bone.matrix_local.to_3x3()
            b.matrix_basis = (R.inverted() @ (Matrix.Rotation(.26, 3, 'X') @ Matrix.Rotation(s * .16, 3, 'Y')) @ R).to_4x4()
    bpy.context.view_layer.update()
    pose = look.points([ob])
    for b in arm.pose.bones:
        b.matrix_basis = Matrix.Identity(4)
        for c in b.constraints: c.mute = False
    bpy.context.view_layer.update()
    e = np.array([x.vertices[:] for x in ob.data.edges])
    a, b = (np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1) for q in (rest, pose))
    return float((b - a).max() / np.ptp(rest, axis=0).max())


def export(ob, arm, path):
    for o in bpy.data.objects: o.select_set(o in (ob, arm))
    bpy.context.view_layer.objects.active = arm
    arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=str(path.with_suffix('.fbx')), use_selection=True, object_types={'ARMATURE', 'MESH'},
                             global_scale=.01, apply_unit_scale=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE',
                             add_leaf_bones=False, use_armature_deform_only=True, path_mode='RELATIVE', bake_anim=False)
    bpy.ops.export_scene.gltf(filepath=str(path.with_suffix('.glb')), use_selection=True, export_format='GLB',
                              export_animations=False, export_def_bones=True)
    arm.data.pose_position = 'POSE'


def main():
    recipe, out, mode = sys.argv[sys.argv.index('--') + 1:]
    out = Path(out); draft = mode == 'draft'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    r = load(recipe)
    obs, arm, info = build(r, out, draft)
    budget = getattr(r, 'BUDGET', 6500)
    rep = dict(name=r.NAME, mode=mode, bones=len(r.BONES), **info, forms={}, problems=[])
    sole = None
    for k, (ob, form) in enumerate(zip(obs, FORMS)):
        P = look.points([ob]); low = float(P[:, 2].min())
        w = [[g.weight for g in v.groups if g.weight > 1e-4] for v in ob.data.vertices]
        d = dict(triangles=len(ob.data.polygons), size=[round(float(x), 2) for x in np.ptp(P, axis=0)],
                 most_weights=max(map(len, w)), lowest_point=round(low, 3), bend_stretch=round(bend(ob, arm), 4))
        rep['forms'][form] = d
        if d['triangles'] > budget: rep['problems'].append(f"{form}: {d['triangles']} triangles, budget is {budget}")
        if d['most_weights'] > 4 or min(sum(x) for x in w) < .99: rep['problems'].append(f'{form}: every point needs 1 to 4 weights that add up to 1')
        if d['bend_stretch'] > .10: rep['problems'].append(f"{form}: skin stretches {d['bend_stretch']:.0%} of the body when the bones bend")
        sole = low if sole is None else sole
        if abs(low - sole) > .02: rep['problems'].append(f'{form}: stands {low - sole:+.2f} studs away from the Base ground')
    if info['atlas_used'] < .22 and min(info['atlas']) > 256: rep['problems'].append(f"The texture is {info['atlas_used']:.0%} full. Halve SIZE, players load every empty pixel too")
    lap('checks')
    # The outlines have to differ at icon size, or players will not see the upgrade.
    masks = look.outlines(obs, out / 'outlines.png')
    for i, j in ((0, 1), (1, 2)):
        same = float((masks[i] & masks[j]).sum() / (masks[i] | masks[j]).sum())
        rep['forms'][FORMS[j]]['outline_same_as_previous'] = round(same, 3)
        if same > .90: rep['problems'].append(f'{FORMS[j]}: outline is {same:.0%} the same as {FORMS[i]}, reshape the body more')
    look.studio(bpy.context.scene, 8 if draft else 16)
    look.ladder(obs, arm, out / 'ladder.png', draft)
    look.faces(obs, out / 'faces.png')
    if not draft:
        look.turns(obs, out / 'views.png')
    lap('pictures')
    bpy.context.preferences.filepaths.save_version = 0
    for o in obs[:2]: o.hide_set(True); o.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=str(out / f'{r.NAME}.blend'), compress=True)
    if not draft:
        for o in obs: o.hide_set(False)
        want = {}
        for ob, form in zip(obs, FORMS):
            export(ob, arm, out / f'{r.NAME}_{form}')
            want[form] = (len(ob.data.polygons), np.ptp(look.points([ob]), axis=0))
        lap('export')
        for form, (tris, size) in want.items():
            for ext in ('fbx', 'glb'):
                bpy.ops.wm.read_factory_settings(use_empty=True)
                f = str(out / f'{r.NAME}_{form}.{ext}')
                bpy.ops.import_scene.fbx(filepath=f) if ext == 'fbx' else bpy.ops.import_scene.gltf(filepath=f)
                a = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
                m = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() == a]
                got = sum(len(p.vertices) - 2 for o in m for p in o.data.polygons)
                gap = np.abs(np.ptp(look.points(m), axis=0) * (100 if ext == 'fbx' else 1) - size).max()
                names = {b.name for b in a.data.bones}
                if got != tris or gap > .02 or names != set(r.BONES):
                    rep['problems'].append(f'{form}.{ext} came back different: {got}/{tris} triangles, size off by {gap:.3f}, bones {len(names)}/{len(r.BONES)}')
        lap('reload')
    rep['seconds'] = clock
    (out / 'report.json').write_text(json.dumps(rep, indent=1))


main()
