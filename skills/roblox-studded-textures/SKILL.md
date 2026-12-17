---
name: roblox-studded-textures
description: Add raised square stud textures to existing 3D pets, props, vehicles or scenery in Blender for Roblox. Use for square stud spacing, selective smooth details, tileable height and normal maps, and baking surface relief onto an existing UV layout.
---

# Square stud textures for Roblox

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Give broad surfaces a repeating square with a flat top, rounded corners and a narrow bevel. Keep the silhouette intact. See the [original shark](assets/Before.png) and [baked result](assets/After.png). The [starter prompt](PROMPT.txt) works with a supplied model.

## Choose the surfaces first

1. Work locally on a copy. Inspect scale, UVs, materials, existing normal maps and moving parts. Import FBX or GLB into a fresh Blender scene and save a working .blend first. A screenshot can guide the look. You need the mesh to produce a fitted map.
2. Decide where the texture stops. On pets, cover the coat and broad ear or wing panels. Leave eye highlights, nose, tongue and tiny trim clean. On a crate, cover the panels and leave the label and latch smooth. For a single mesh with mixed details, duplicate the material into a new slot on the work copy and assign the protected faces to it. A printed detail inside one face needs a texture mask or a custom shader.
3. Set one center-to-center spacing in Blender units. Start with the width of a typical head divided by 9 or a broad prop panel divided by 6. Carry that spacing onto smaller parts. If the surface barely fits a full stud, consider leaving it smooth. Keep the base color and markings. Remove an old stud layer on the copy before replacing it.
4. Capture a baseline with an angled light and a side view. Record the original pose. For a collection, test one representative model before repeating the settings.

## Bake a fitted PNG

Run [stud_bake.py](scripts/stud_bake.py) using Blender's Python. Tested with Blender 5.2.1. Replace the example file, mesh name, material slot numbers and pitch. Run from the directory containing the extracted skill folder and use a new output directory.

```bash
blender --background --factory-startup --disable-autoexec "working.blend" --python-exit-code 1 -P "roblox-studded-textures/scripts/stud_bake.py" -- --mesh "Body" --slots 0 2 --pitch 0.25 --strength 0.85 --size 1024 --out "builds/body-01"
```

- Use the exact object name in Object Mode. Slot numbers start at zero. Only listed slots receive studs. All used slots on that mesh contribute to the same map, including existing normal detail. Each needs a Principled BSDF connected directly to the active material output. Inspect complex materials separately.
- Use unit world scale, no reflection, and a single active render UV layout with unique, separated islands inside 0–1. Leave room for the 16 px bake margin. The helper checks overlap and bounds. Inspect padding manually. Preserve color alignment if re-unwrapping. Resolve modifiers on an export copy. Keep the rig intact and bake in its rest pose.
- Use 512, 1024, 2048 or 4096 for the square map. Start at 1024. Aim for roughly 16 or more pixels per repeat on the visible surfaces. Turn strength down for harsh ridges. Increase pitch for noisy, crowded rows.
- Each run targets one visible mesh. For separate meshes, use a fresh folder and the same pitch for each. If several pieces share a single texture atlas, bake them together on a temporary combined copy with matching UVs and transforms. Separate runs produce separate images.
- The helper projects [the height tile](assets/StudHeight.png) in object space, then bakes the shading into a positive-Y tangent normal in Cycles. It writes StudNormal.png and Studded.blend with the baked map packed and connected. Keep original external dependencies alongside the project. Save previews separately. The script neither creates UVs nor exports meshes.

## When a fitted bake is unnecessary

For a surface with evenly spaced, aligned tile UVs, use [the single square normal](assets/StudNormal.png) as Non-Color data through a tangent Normal Map node. One repeat equals one square. Set repeat counts proportional to physical dimensions. A 4 by 2 panel at 0.25 spacing takes 16 by 8 repeats. Preserve the color UVs. A Blender-only Mapping node needs a bake to carry the repeats into another application.

For a quick rigid preview without UVs, use Object coordinates scaled by 1 / pitch, a repeating box-projected height image set to Non-Color, and a Bump node into the shader Normal input. Start with distance 0.085 × pitch and strength 0.85. Choose one relief method per surface. On bends, use a UV bake so the texture moves with the skin.

## Check the result

- Compare the same camera and light before and after. Inspect the rear, rounded edges and a second pose. Check a 96 px view. Fix box-projection breaks on diagonal panels by aligning the projection to the panel or using a straightened UV island. Check that the tops read as raised under a moving light.
- Reopen the saved scene. Confirm the original colors, rig, smooth details and UVs. Deliver the PNG, working scene, previews, selected slots, pitch and strength. Report any skipped checks.
- For an authorized Studio handoff, keep the same UVs, face layout and tangents on the mesh. Use the fitted PNG for [SurfaceAppearance.NormalMap](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance#NormalMap) on the matching MeshPart. Roblox expects OpenGL tangent normals. Keep the green channel as baked. Preserve the matching color map. Verify under Studio lighting and in motion before claiming an in-game result. Keep uploads and publishing separate from the local build.
