# Roblox notes

What we learned from putting a few hundred creatures into a game. Check the current Roblox documentation when something differs.

## Import

- Use the FBX with Studio's 3D Importer. The files are written at 0.01 scale so that one Blender unit becomes one stud. Check the size of the first import.
- Imported meshes can face the opposite way. Check the direction once and correct it in your spawn code or on the root.
- Do not give a mesh the same name as a bone.
- The importer may bring in only the colour. Add a `SurfaceAppearance` for the rest: `_Color.png` as the colour map and `_GlowMask.png` as the emissive mask. Start with an emissive strength of 1. Higher values washed out our eyes.

## Evolving a pet

All forms share bones and texture, so swap the body mesh and keep the rig, animations and skin. Scale the model a little too. We use about 1.35 times per level.

## Loading

- A creature that appears solid black usually has a texture that has not arrived yet. Load the pictures of the next area early with `ContentProvider:PreloadAsync` and keep them in use. Roblox can drop pictures that nothing draws.
- Test with an empty cache or a fresh account. On your own computer everything is already stored, so problems do not show.
- Changing many `SurfaceAppearance` pictures at once in Studio can hit an upload limit. Work in batches of about 40 and check each batch.

## Before release

Look at the creature at its real size next to an avatar, from the camera players use, on a phone with the graphics set low.
