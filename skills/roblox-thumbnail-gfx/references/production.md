# Manual production

The main reference is [gfxrhino’s Studio to Blender to Photoshop walkthrough](https://youtu.be/GyoA8dHKdZw). The working setup uses Studio and Blender 5.2.1. [Photopea](https://www.photopea.com/) is an option for PSD or hand finishing. Use local tools for private files. The optional [Pillow](https://github.com/python-pillow/Pillow) library handles text, JPEG encoding, and small previews. Blender's [Cryptomatte](https://docs.blender.org/manual/en/5.2/render/layers/passes.html) keeps object edges and occlusion intact while grading.

## Studio assets and rigging · 0:00–4:11

- Confirm current assets in the correct Studio instance. Use the existing owned exports when they match the game.
- For a new capture, use the isolated Studio asset staging workflow. Export selected geometry and keep the exported texture folders with it. An OBJ can supply meshes and material references. Use an existing rigged blend or a verified game rig when animatable joints matter.
- Import OBJ separated by group. For an avatar, start from the approved game-art model or rig, place the hair and accessories, and bone-parent them at the matching joints. Confirm face and clothing UVs, texture paths, and test a shoulder and head pose. Roblox’s official [R15 rigs and reference assets](https://create.roblox.com/docs/avatar/resources) cover clean baselines. The tutorial’s [Starter Rigs and HD Faces](https://softgb.gumroad.com/l/robloxstarterrigs) cover generic GFX.
- Check material wiring individually. Feed color maps to Base Color as sRGB and use Non-Color for roughness, metallic, and normal maps. Use a Normal Map node for normals. Start with matte shading for simple Roblox plastic and tune per surface. Preserve working baked textures. The tutorial’s [PBR Solution](https://efficientguy.gumroad.com/l/PBRSolution) is optional where an importer tangles the channels.

## Scene, camera, and light · 4:12–7:35

- Pose the key interaction and check which way both characters face. Place the subjects against a simple silhouette-friendly set. Use actual game textures for Roblox studs when available. Native Blender instances, bump, and UV mapping cover the same job as the tutorial's optional [Stud it](https://efficientguy.gumroad.com/l/rblxstudit).
- Set the target aspect at the start. Keep the camera locked for same-angle layers, render the set and subjects together for contact shadows, and name the avatar, boss, props, and set objects so the compositor can group them. For a split use the same lens and comparable character scale across halves.
- Light the face or active prop with a soft key. Use fill to preserve shadow detail and motivated rim light for separation. Eevee is useful for fast layout and has Cryptomatte in the tested Blender build. Use Cycles for a final when the shot needs its lighting behavior. Inspect the actual render for gloss, clipping, texture seams, and particle clutter before compositing.

## Layers, color, and export · 7:36–14:51

- Render both the original and the grade from one locked camera. Keep editable materials and a scene copy from before compositing. Use object masks for separate subject, prop and background adjustments. Start with exposure, then tune saturation. Preserve the natural light on the face and keep clear space around the action.
- Keep typography and hand-painted highlights in editable layers. Export an opaque JPEG or PNG in the target framing. Check the compressed image at 180 and 120 pixels wide, or at 96 and 64 pixels for an icon. Inspect the same regions at full resolution for clipped highlights, halos and hard mask edges.
- For an automated grade, comparison sheet and offline feed preview, the optional [Thumbnail Lab Blender guide](https://github.com/ralstonraphael/oddblock-skills/blob/main/skills/roblox-thumbnail-lab/references/blender.md) includes sample settings and the rendering and export scripts. The manual workflow above needs only your own scene and editor.
