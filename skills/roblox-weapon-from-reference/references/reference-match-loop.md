# The reference-match loop (do this on the FIRST pass)

Learned building three legendary spear guns for a Roblox game. The first pass (build from a written spec, eyeball one
render) produced guns that "looked cheap" and drifted from the concept. The second pass, measured against the reference,
landed a 0.935 side-silhouette IoU and sign-off. Everything below is what changed. Do it from the start.

## 0. Get a real reference before modelling
- If the user gives only words, generate a concept sheet FIRST: OpenRouter
  `google/gemini-3-pro-image`, `modalities ["image","text"]`, `image_config {aspect_ratio "16:9", image_size "2K"}`, ~$0.14.
  One sheet = the SAME weapon twice: an orthographic left side view (state the muzzle direction) on top and a 3/4 view
  below, plain light-grey background, no text/hands. Pass one existing in-game weapon render as a style reference image.
  Example: `scripts/examples/openrouter_mockup_gen.py`. Keep the key in an environment variable only, never in a file.
- Show the user the mockup before modelling; it is the contract.

## 1. Trace in reference pixels, not in guessed units
- Crop the reference's side view to the weapon. Pick ONE scale (px per stud) from a known dimension (the target length),
  and an origin pixel (grip at trigger height). Every part's outline/box/profile is written in the build script as
  reference-pixel data and converted with that one scale. Never place parts by eye in Blender units.
- Notice where the reference's sections sit on different centre lines (e.g. the reactor higher than the bore) and keep it.
- If the reference shows the opposite flank, mirror the render (or the camera), don't rebuild mirrored.

## 2. A compare camera that needs no manual fitting
- Side: an ORTHOGRAPHIC camera framed exactly on the same crop box (same aspect, same bbox), Workbench flat colour. Then a
  50% overlay lines up with no fiddling.
- 3/4: solve a perspective camera from 10-13 hand-picked correspondences (model point -> reference pixel), least squares
  over position/rotation/lens (`scripts/examples/solve_cam34_tempestrail.py`, ~20 px mean error is fine). When the
  reference's 3/4 contradicts its own side view, the SIDE view wins.

## 3. Measure every round
- Per round write `compare/round<N>_side.png` and `_34.png`: reference | render | 50% overlay | edge overlay (reference red,
  render cyan, agree white) | silhouette diff with the **IoU** printed (`scripts/examples/compare_iou_solarflare.py`).
- List the 10 largest differences (section proportions, part positions, missing parts, colour, silhouette), fix their
  cause, re-render. At least 3 rounds; stop when the side IoU is >= ~0.93 and the edge overlay agrees section by section.
- Required contract parts the reference doesn't show (ammo pips, a loaded spear past the muzzle) are fine: list them as
  known differences instead of fighting the overlay.

## 4. Smooth, not faceted ("it looks cheap")
- Low poly does NOT mean flat-shaded everything. Shade smooth by angle on rounded parts: ~40 deg for most, 46 deg for
  8-sided forms (at 40 their 45-deg faces stay faceted), 70 deg on thin 6-sided tubes (cages, rings). Boxes/panels stay crisp.
  Blender 5: `bpy.ops.object.shade_smooth_by_angle(angle=...)` or the Smooth by Angle modifier, applied.
- Organic weapons: fewer, clean, evenly spaced loops (10-14 sides on tapered tubes), no noise wobble, no slivers.
- FBX export `mesh_smooth_type='FACE'` (with 'OFF' every surface ships faceted to Roblox). Rest of the call:
  `global_scale=0.01, apply_unit_scale=True, axis_forward='-Z', axis_up='Y', use_custom_props=True`, meshes only.
- Budget: a hero weapon at 5,000-7,000 triangles reads premium; under ~4,000 it starts to look starved.
- Look-check previews with Workbench STUDIO lighting + specular (smoothness visible); flat colour only for the overlays.

## 5. Automate the checks the eye misses
No floating parts (min distance to a neighbour), magazine leaves along ReloadVector without intersecting (BVH at
0.2/0.4/0.6/0.8), projectile coaxial with the bore and the only thing past the muzzle, the living/core part visible from
the side AND from first person (ray samples), the first-person camera not inside the body, bbox within +-10%, triangle
budget. Write them into `manifest.json` `checks` with pass flags. Contract template: `scripts/examples/GUN_SPEC_example.md`.

## 5b. Model it to MOVE ("it needs to work like a gun")
Players should see parts move on every shot. Plan the moving groups in the brief and model them as their own meshes
with their pivots: barrel cluster (spin), trigger BLADE separate from the guard (a one-piece trigger+guard can't pull),
hammer/bolt/charging handle, claws or jaws (open on fire/reload), a ring or drum (index per shot), magazine (+ anything
riding on it, `follows`), the loaded projectile (rechamber), ammo pips. In the engine contract every mechanism part needs
mode + axis + pivot + ANGLE (check your own system: a missing angle field can make a part silently not move). Prove it moved:
sample each part's CFrame relative to the Handle every 0.25 s through a fire + reload and list the max offset/angle.

## 6. Running it with agents
- One modelling agent per weapon, each in its OWN versioned folder
  (`<Gun>/v2/`). Never delete or overwrite outside it.
- Headless Blender in parallel: `blender -b --factory-startup --python build.py` (on macOS the binary is
  `/Applications/Blender.app/Contents/MacOS/Blender`).
  The Blender MCP's `*_for_cli` tools fail unless `BLENDER_PATH` is set in the MCP server's environment; the GUI tools
  drive ONE shared window, so only one agent (or the main thread) may use them, for a final viewport review.
- Brief with the decisions made (frame, names, contract, budget, folder, report format, token target ~200k).

## 7. Roblox side
Upload the FBX with your usual path (Studio's 3D Importer or Open Cloud), insert it, then build the weapon model
your game expects from `manifest.json` (parts, roles, points). Mind the axis change between Blender and Roblox: convert
once, for meshes and attachment points alike. Neon parts glow; a PointLight on the core part sells it.
