# Blender clip workflow

Check the current file and unsaved changes before opening a scene. Use a separate Blender process for a new scene. These examples use Blender 5.x. Use the tools available on the artist's system and confirm the rig plug-in before relying on its operators.

## Files: master and versions

```
master/    Rig_R15_Master.blend        never animated in, never saved over
work/      Speargun_Fire_v001.blend    one file per clip per version
export/    Speargun_Fire_v001.fbx      or the baked Roblox string
```

Bump the version rather than saving over a take you might want back. Blender's own `.blend1`
backup is not a substitute — it only keeps one step.

## Rig import (the addon path)

```python
bpy.ops.object.rbxanims_importmodel()   # the .obj exported by the Studio plugin
bpy.ops.object.rbxanims_genrig()        # build the armature
bpy.ops.object.rbxanims_genik()         # IK controls — do this BEFORE animating contact
```

The addon assumes **the armature has the identity matrix**. Do not move, rotate or scale the
armature object. Animate bones in Pose Mode only. Blender is Z-up/−Y-forward and Roblox is
Y-up/−Z-forward; the addon handles that conversion on bake — which is exactly why hand-built
transforms on the armature object corrupt the export.

## Animating

- **Pose Mode only** for character work.
- **Rotation-driven** unless translation is genuinely required. Roblox joints are rotational;
  translating bones can export as something the engine will not reproduce.
- Key only what moves. A key on every bone on every frame makes curve work impossible and
  bloats the export.
- Set fps explicitly: `bpy.context.scene.render.fps = 30`. The scene here defaults to **24**,
  which will silently change your clip's duration when it reaches Roblox.
- Blocking on constant interpolation:
  ```python
  for fc in action.fcurves:
      for kp in fc.keyframe_points:
          kp.interpolation = 'CONSTANT'
  ```
  Switch to `'BEZIER'` for the spline pass — deliberately, per curve group, not globally.
- **Cyclic modifier** for clean loops rather than hand-matching the last pose to the first.
- Noise modifiers only for authored subtlety, sparingly, and never as a substitute for real
  overlap.

## Curve hygiene

After the spline pass, look at the Graph Editor — do not trust auto-interpolation.

- Auto-clamped invents overshoot on holds. Flatten those handles.
- A curve that is smooth through an impact frame is wrong: impacts want a corner.
- Check that curves for different body parts do **not** all terminate on the same frame.
- Delete flat, redundant curves entirely; an all-zero channel still exports.

## Previewing

Render actual frames — do not describe an animation you have not seen.

```python
scene.render.filepath = "//anim_preview_"
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_percentage = 50
bpy.ops.render.opengl(animation=True)     # viewport render: fast, good enough to judge
```

Then read the PNGs back. For first person, set the camera to the **gameplay FOV** first:

```python
cam.data.lens_unit = 'FOV'
cam.data.angle = math.radians(70)         # match the game's actual FOV
```

## Export

**Preferred** — bake to the Roblox string:
```python
bpy.ops.object.rbxanims_bake()        # to clipboard, paste into the Studio plugin
bpy.ops.object.rbxanims_bake_file()   # to a file
```

**Fallback** — FBX into Studio's Animation Editor:
```python
bpy.ops.export_scene.fbx(
    filepath=path, use_selection=True, add_leaf_bones=False,
    bake_anim=True, bake_anim_use_all_bones=True,
    bake_anim_simplify_factor=0.0,     # do NOT let the exporter thin your keys
)
```

Verify after export: duration, fps, and that no scale factor crept in.

## Blender 5.x troubleshooting

All three were hit and solved during the skill's own smoke test on 5.2.1.

### 1. Operators need a VIEW_3D area override, not just an object override

`bpy.ops.object.mode_set` and friends poll for context the MCP session does not have. An
object-only `temp_override` is **not enough** — it fails with "Context missing active object"
or silently does nothing (bones added to an armature that never entered edit mode).

```python
win = bpy.context.window_manager.windows[0]
area = next(a for a in win.screen.areas if a.type == 'VIEW_3D')
region = next(r for r in area.regions if r.type == 'WINDOW')
with bpy.context.temp_override(window=win, screen=win.screen, area=area, region=region,
                               object=obj, active_object=obj,
                               selected_objects=[obj], selected_editable_objects=[obj]):
    bpy.ops.object.mode_set(mode='EDIT')
    ...
```

Anything that is **data rather than an operator** needs none of this: `pose_bone.rotation_euler`
and `keyframe_insert()` work from any mode. Prefer data over operators wherever possible.

### 2. `action.fcurves` no longer exists — slotted actions

Blender 5.x moved F-Curves into layers/strips/channelbags. Every older tutorial's
`action.fcurves` raises `AttributeError`. Use a helper that handles both:

```python
def fcurves_of(obj):
    ad = obj.animation_data
    act = ad.action
    if hasattr(act, "fcurves"):          # Blender <= 4.3
        return list(act.fcurves)
    out = []                             # Blender 4.4+ / 5.x
    for layer in act.layers:
        for strip in layer.strips:
            cb = strip.channelbag(ad.action_slot)
            if cb:
                out.extend(cb.fcurves)
    return out
```

### 3. `render.opengl` renders the VIEWPORT unless told otherwise

`bpy.ops.render.opengl(write_still=True)` ignores the scene camera and captures the user's
viewport angle — so a "preview from the gameplay camera" silently is not one.

```python
bpy.ops.render.opengl(write_still=True, view_context=False)   # uses scene.camera
```

### Protect other work

Check `bpy.data.filepath` and `bpy.data.is_dirty`. Never reset an open Blender session for a preview. Run tests on a new copy and check its frame rate against the target before keying.
