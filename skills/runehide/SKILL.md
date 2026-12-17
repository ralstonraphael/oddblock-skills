---
name: runehide
description: Create, revise, auto-rig and export original pixel-textured fantasy creatures in Blender. Use for Cinderwing-style beasts, low-poly game pets, Roblox-ready monster rigs, wing or tail variants, and matching creature families. Builds editable Blender scenes, rigged FBX and GLB files, pixel atlases and rendered proofs. Designed for authored procedural creatures, not arbitrary imported characters.
---

# Runehide

> **Runehide is free.** [Get the full skill from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills/tree/main/skills/runehide). Thanks to Danny for helping make the Pixel Texture skill used to create the original atlas.

Make the species readable in silhouette. Keep the faceted planes, inset pixel eyes and stepped marks of [the dragon](references/anatomy.jpg). Change anatomy before ornament.

## Pick a starting point

Choose by movement and outline. Compare [four classic builds](references/starters.jpg) with [four more body plans](references/field.jpg). Read [the design guide](references/design.md). For a family or a very unusual species, also use [the variation guide](references/body-plans.md) and [outline test](references/outlines.jpg). Write one sentence describing stance, weight-bearing contacts, the identifying outline and the moving feature. Use the user's own reference and palette when supplied. Invent a coherent direction for anything unspecified.

| Start from | Useful when | First change |
| --- | --- | --- |
| [runner](recipes/runner.py) | Quadruped, hare, cat, deer | Leg spacing, muzzle and ears |
| [wing](recipes/wing.py) | Bird, glider, griffin | Wrist path, wing span and bill |
| [coil](recipes/coil.py) | Serpent, aquatic or long-bodied creature | Centerline, supporting coil and fin contours |
| [gorilla](recipes/gorilla.py) | Ape or knuckle walker | Shoulder mass, fist contacts and jaw |
| [crab](recipes/crab.py) | Lateral walker, insect or living reef | Fan the legs, set the claw hinges, offset the pincers |
| [ray](recipes/ray.py) | Manta, kite or broad swimmer | Bend the disc, sweep the edges, trail a flexible tail |
| [hopper](recipes/hopper.py) | Kangaroo, jerboa or upright sprinter | Fold the knees, lengthen the feet, balance with the tail |
| [snail](recipes/snail.py) | Crawler, hermit or mobile garden | Shape a low foot, wind the shell, lift the feelers |

Copy one recipe into the project, change `NAME`, and edit `build(m)`. Define `POSE` for the joints you want to demonstrate. [The gorilla example](references/rig.jpg) shows exactly where three arm pivots land. For a new species, change the primary anatomy, face and one moving feature. If none fits, build a new body with the same primitives. Reuse only the helpers that fit the pose. For a requested colorway, keep the geometry. Combine parts for new body plans. Leave bundled files intact.

- [Worked remix](references/remix.jpg) shows how [skipper](recipes/skipper.py) changes the runner’s proportions, tail, palette and ear rig.
- [Geometry, scale and paint](references/authoring.md) covers the shape API, transforms, tile swaps, color ramps and pixel marks.
- [Rigging and checks](references/rigging.md) covers joints, chains, skin ownership, proof poses, reimports and repair.
- [Tile sheet](references/tiles.png) names the available cells. [Revision examples](references/revisions.jpg) show actual fixes.

## Build in the project

See the [one-page quick start](references/quick-start.jpg) for setup. With the extracted folder in your project, try “Use $runehide to make a volcanic lynx with a split tail. Show the tail bent, verify the rig and deliver the Blender, FBX and GLB files.”

Use Python 3.10+ and Blender 5.2 with its bundled FBX and glTF support. No Python packages, network, keys or running Blender session are needed. Let `S` be the directory containing this file. The launcher discovers Blender on PATH and in standard macOS or Windows locations. Set `BLENDER_BIN` to the executable to override it. On Windows use `py -3` and a quoted absolute script path.

Run only trusted recipes. They execute Python with local access. Use a new output folder for each pass, outside the skill. Substitute real paths for the shell variables below.

```sh
# Inspect an example, or go straight to an edited recipe.
python3 "$S/scripts/make.py" gorilla ./example --preview --views
cp -n "$S/recipes/runner.py" ./my_beast.py
# Edit my_beast.py before the first build.
python3 "$S/scripts/make.py" ./my_beast.py ./draft-01 --preview --views
python3 "$S/scripts/make.py" ./my_beast.py ./final-01 --views
```

## Review and deliver

1. Read the 96 px `outline.png` without color, then check `small.png` for eyes and markings. Inspect hero, front, side, rear and the proof pose at full size. A nonempty `POSE` and `--views` are both required for `pose.png`. Confirm important tips separate and attachments follow their joint. Use the same camera for revisions.
2. Fix the responsible pivot, profile, layer depth or tile. Rebuild into a new folder and compare. For export-only checks use `--check`. It skips renders. A preview produces no verified models.
3. Run the final build with `--views`. Read `verified.json` and inspect the final images. A failed build can leave partial files. Resolve errors before handing them off.
4. Deliver the .blend, .fbx, .glb, atlas.png, recipe.py, renders and reports. State triangle and bone counts, tested views and remaining limitations. The rig is forward kinematics with rigid weights. The pose is a proof image. Clips and engine testing are separate tasks. Keep the game and public uploads untouched unless requested.

For a batch, give each creature its own recipe and folder. Compare all outlines at the same display size. When a pair reads as twins, move the heaviest point or change how one stands. A recolor alone leaves the silhouette unchanged. Run [the package test](scripts/check_pack.py) after changing shared code.
