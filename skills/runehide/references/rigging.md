# Build a rig with the anatomy

Compare [Riftback at rest and in a bent pose](rig.jpg). The three markers follow the actual shoulder, elbow and wrist pivots.

## What gets automated

A recipe places anatomical landmarks as it builds shapes. Runehide creates the armature, hierarchy, vertex groups, rigid weights, armature modifier and export selection. Each vertex has one owner. Separate overlapping shells articulate like plates, and chains bridge the rings assigned to neighboring joints. This is a forward-kinematic rig for stylized meshes. It assumes the geometry is built by the recipe. An arbitrary imported mesh needs its own segmentation and landmarks.

Root stays at (0,0,0), unweighted. Body is the first active bone. Give Body a pivot inside the hips or rib cage. For example, use `m.body_pivot((0,.45,1.65))` for a custom torso. The shared `body()` helper sets its own pivot. Call `m.body_pivot` **after** that helper when overriding it. Pose Body for whole-body motion.

## Hinge and mirror

```python
# Add inside build(m), with a torso already overlapping each shoulder.
for side in m.twins():
    shoulder = (0.74, 0, 1.91)
    elbow = (1.23, -0.18, 1.04)
    wrist = (1.26, -0.73, 0.42)
    with m.part(side + "_Arm", shoulder, tip=elbow):
        m.sweep([shoulder, elbow], [.42, .35], "dusk")
        with m.part(side + "_Elbow", elbow, tip=wrist):
            m.sweep([elbow, wrist], [.36, .28], "moon")
            m.ball(elbow, (.38, .37, .37), "navy", n=8, rings=4)
```

- A part inherits the current parent. Set `parent="Chest"` explicitly when needed. On exit it restores the prior owner. The pivot is where the part rotates. A tip orients its local Y axis. Without a tip Blender draws a short vertical bone.
- Keep a cuff, tattoo, socket or gem in the block of the piece it follows. To add trim later, open `with m.bind("L_Elbow"):` around it. Use the original coordinate frame again if necessary.
- Place both limb roots and pivots inside the shoulder mass. Check the far side in profile. A hinge can rotate correctly and still reveal a gap if the shells barely overlap.

## Spine, tail or tentacle

```python
path = [(0,1.21,1.55), (0,1.91,1.5), (.21,2.56,1.32),
        (.7,3.08,1.4), (1.1,3.39,1.8), (1.2,3.45,2.23)]
owners = m.chain("Tail", path, [.35,.31,.27,.21,.15,.04], "iris", stride=2)
with m.bind(owners[-1]):
    m.ball(path[-1], (.16,.15,.21), "gold", n=8, rings=4)
```

The return value identifies the owner of each ring. Stride two creates joints at centers 0, 2 and 4 in this example. Place each dorsal spike in its own ring's block. Branch the neck and tail from the supporting torso so a look-around pose leaves the tail on the floor. The [coil example](../recipes/coil.py) parents its head to the last neck joint.

## Inspect the result

Add a top-level `POSE = {"Head": (0, 0, 12), "L_Elbow": (-18, 0, 0)}` using existing bone names and local XYZ degrees. A build with `--views` renders the pose and restores the bind pose. Check the toes stay planted, the jaw opens about the hinge, and the feathers keep their overlap. On a rotated joint, test the local axes before increasing the angle. A mirrored joint has its own orientation.

In Blender, turn overlays on, select the ARM object in the Outliner, and enter Pose Mode. The armature has In Front enabled so the controls show through the skin. Use Alt-R to clear rotation. Try modest opposing bends before attempting full movements. Sculpted muscles, IK, facial expressions and animation clips need additional work.

## Acceptance and repair

| Evidence | If it fails |
| --- | --- |
| Contact test in the recipe | Check the reported group and position. Sink a floating root, expose a fully enclosed ornament, or remove it. Never weld across a moving seam. |
| Closed shell and UV checks | Remove repeated centers, zero-radius tips, collinear profile points and flat sections. Keep the point order consistent. |
| Unweighted Root, unique joints and normalized weights | Attach all geometry inside Body or a child. Verify parent names and avoid accidentally reusing a name in a loop. |
| 8° movement test per weighted bone | Check owner selection, pivot, armature parent and modifier. Each tested joint must move vertices and return to rest. Vertices outside its branch must stay still. This test does not prove clearance throughout an animation. |
| Texture bytes and bounds across .blend, FBX and GLB | Keep the atlas packed. Export only skin and armature. Look for changed scale, filtering or missing rig data. GLB vertices split at UV seams, so shell closure is checked in the source and FBX. |
| Hero, rear, side, front and small views | Change actual anatomy when a silhouette collapses. Recheck the same view before changing the camera. |

One material and 4,000–10,000 triangles are good starting targets. The worker caps one mesh at 20,000 triangles. For Studio, check physical size, forward axis and lighting at import. If needed apply the atlas to [SurfaceAppearance.ColorMap](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance) and use [Pixelated sampling](https://create.roblox.com/docs/reference/engine/enums/ResamplerMode). FBX can reimport with linear filtering. Prefer GLB to preserve the nearest sampling hint. For public distribution, remember that Blender can store absolute local paths in FBX and .blend metadata. [Roblox modeling specifications](https://create.roblox.com/docs/art/modeling/specifications)

`manifest.json` records the recipe hash, remaps, bounds, skeleton and fingerprint. Compare the fingerprint to repeat a build on the same Blender version. It covers topology, positions, UVs, bone layout, ownership and atlas bytes. Render noise, path strings, metadata and binary file headers can vary. `verified.json` is created after a second Blender process reopens the three actual model files. It records output hashes, hierarchies and movement counts.
