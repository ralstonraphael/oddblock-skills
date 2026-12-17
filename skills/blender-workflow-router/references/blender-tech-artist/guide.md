# Blender production checks

## Protect the scene first

Check the open file path, unsaved changes, active scene and selection. Keep the user's original intact. Start experiments in a separate scene or a fresh Blender process. Set the active object and selection explicitly before each operator. Update the view layer before measuring world transforms or evaluated meshes.

Check the installed Blender version, add-ons and available tools before choosing a workflow. A Blender connection is optional. If you cannot run Blender, provide the planned operations or a runnable script and clearly state which checks remain unverified.

## Shape and shading

Start with the largest shapes, real dimensions and pivot points. Compare a blockout from the intended camera before adding detail. Keep source geometry editable and use a separate export copy for applying modifiers.

For a manufactured part, a useful starting order is mirror, array, solidify, boolean, bevel, subdivision, weighted normals and triangulation. Omit any stage without a purpose. Apply nonuniform scale on an unrigged working mesh before setting bevel widths. Start with a two-segment bevel on edges that should catch highlights, then inspect the profile at delivery size. The radius must fit the smallest nearby feature.

For machined panels, mark sharp edges by angle and use weighted normals. Check grazing light across a flat face. A late Smooth by Angle modifier can change the result. Use one normal treatment at a time and compare renders. For soft organic surfaces, start with smooth shading. For blocky or voxel work, preserve the deliberate facets and stepped silhouettes.

## Materials and UVs

Reuse a few master materials with variations. Match the requested look before introducing wear. If physically based shading looks too uniform, try a low-contrast noise ramp driving roughness. Check it under a neutral key light. A tinted base color, roughness variation and surface relief belong in different maps.

For textured assets, unwrap before baking. Place seams away from the primary view, equalize island scale, then pack with space for filtering. Check texel density on exposed faces at the target resolution. For square textures, a quick measure is the image width multiplied by the square root of UV area divided by mesh area in square meters. Check individual parts as well as the average. Preserve extra UV layers used for decals or tiling.

## Bake for the destination

When a destination cannot evaluate Blender nodes, bake the channels the asset uses. Work in a copy with a dedicated bake UV layer and an active target image. Use a Cycles diffuse color pass without lighting for diffuse base color. Purely metallic regions may bake black in that pass. For those regions route base color to emission and bake emission on the temporary copy. Save the images, restore the previous settings and reconnect them on the export materials.

For a simple Roblox mesh, begin with the base color map. Supply roughness, metalness and tangent-space normal maps separately if needed. Check the normal map as non-color data, the intended UV layer, and scale against a known size in the destination. Avoid baking scene lighting into the albedo unless the art direction calls for it.

## Review the output

1. Measure the evaluated triangle count, scale and pivots. Check unintended open edges, stray geometry, missing UVs and loose attachments.
2. Frame the subject using the camera field of view. Review the actual image from the intended viewing distance and a side angle that exposes gaps. Use a key, fill and rim for a neutral product shot if the brief allows it.
3. Fix the largest visible mismatch first. If lighting and materials still look wrong after a few passes, recheck the silhouette and camera before tuning surface detail.
4. Import the actual delivery file into a clean scene or the target viewer. Check materials, scale, orientation and any moving parts again. Distinguish source checks from destination checks in the handoff.

Use the [asset checklist](../core/validation-checklist.md) and, for a supplied image, the [visual comparison](../core/visual-match-checklist.md). Report untested checks explicitly. Exporting an asset does not grant permission to upload or publish it.
