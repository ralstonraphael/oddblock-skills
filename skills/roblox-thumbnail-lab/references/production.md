# From assets to finished art

## Choose a source

**Real models available.** Use the supplied scene or permitted exports. Work in a copy. For Blender, preserve the source rig, bind pose, UVs and texture maps. Pose bones in pose mode. Reuse the actual hair, decal, shirt, hand shape and signature prop. Anchor the gripping hand to a real contact point, then align shoulder, elbow and wrist. Check the torso's turn, readable limbs and weight under the contact. Render an inexpensive draft before committing to final samples. Give the hero, subject, scenery and copy separate layers or Cryptomatte IDs. Pack textures into a portable scene and reopen it if delivering editable 3D.

**Screenshots or previous covers available.** Make a rough 16:9 layout from authorized crops. Assign one reference per role — model identity, pose, lighting or lettering. Remove conflicting references when the result drifts. If the user requests an AI finish, use the available image generator/editor and attach the actual source images. For a locked render, use the editor's mask or composite only the approved changed patch back onto the source. If visual generation is unavailable, use the supplied assets and local design tools where possible. Call a rough layout a draft. Do not silently substitute a paid service.

**Only a brief available.** For an original concept, use a clearly labeled illustrative approach. When exact fidelity is needed, request the missing model views, such as a three-quarter avatar in the correct outfit and a side view of the pet. An image model cannot verify a rig.

## Compose

- Mark the hero and target as two large masses and draw the path between them. First-person hands enter from the lower corners. Leave a clean shape of sky in a near miss. For a transformation, count inputs and separate all silhouettes. For motion, separate the moving object from the background and keep its trajectory clear.
- Match the actual material language. On a studded game, keep a recognizable square pattern across broad planes and clean eyes, teeth and decals. Put the strongest contrast at the focal point. Light the face with a broad key and restrained fill. Separate similarly colored shapes with local light or a value shift. Compare brightness and color against neighboring cards before increasing saturation.
- For a mascot, hold outfit, skin, hairline and head proportions constant. Change expression and gaze together. At card size, one brow and a mouth silhouette are more effective than many tiny lines. Check hands, anatomy, extra limbs, model details, prop count and shadows after every AI edit.
- Prefer no copy when the pose carries the message. Otherwise try one short, accurate verb in empty space. Match the approved lettering's weight, outline, case and tilt. Use an available licensed font or editable text layer for exact continuity. Check counters, punctuation, baseline and clipping at 160 px. A raster label is not editable type.

## Adaptable image brief

> Make one [placement and aspect] for [title]. Use the attached [asset] for identity and [layout] for staging. The player should feel [emotion] because [visible action and target]. Frame [camera and crop]. Put [subject] at [position and apparent size] and [target] at [position]. Preserve [specific model features and materials]. Use [light and background contrast]. Show exactly [count]. Render only [exact copy or no text]. Exclude [false affordances]. Keep [existing approvals] intact.

For a single expression change, select just the decal and specify eyelids, brows, gaze and mouth. Preserve perspective, head curvature and plastic shading. For multiple shots, save the coordinates of equal-sized face crops, arrange them in a grid, request a distinct expression per cell, align outputs to the original grid and feather each face into its original frame. Reject patches that double an eye or shift a hairline. Keep the originals.

## Export and review

Use [Roblox's thumbnail guidance](https://create.roblox.com/docs/production/publishing/thumbnails) for a 16:9 target, ideally 1920×1080. Compose a separate [square icon](https://create.roblox.com/docs/production/publishing/experience-icons) at 512×512 or larger and inspect around 150×150. Use sRGB PNG or high-quality JPEG. Preserve the intended crop and keep essential information clear of bottom overlays. Check current placement limits before upload.

Optional FFmpeg examples for already composed sources with the correct shape. Use fresh output names. Scaling does not recover source detail.

```sh
ffmpeg -n -i wide.png -vf "scale=1920:1080:flags=lanczos,setsar=1" -frames:v 1 -pix_fmt yuvj444p -q:v 1 cover.jpg
ffmpeg -n -i square.png -vf "scale=512:512:flags=lanczos,setsar=1" -frames:v 1 icon.png
ffmpeg -n -i cover.jpg -vf scale=160:90:flags=lanczos -frames:v 1 phone.png
```

Inspect exports for geometry and spelling, then compare at phone size, desktop size, light and dark backgrounds. Include only creator-owned deliverables in the upload ZIP. Keep review HTML, prompts, notes and editable masters separate.
