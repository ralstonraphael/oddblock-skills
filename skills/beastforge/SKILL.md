---
name: beastforge
description: Build a pixel-textured game creature in Blender with three evolution forms (base, medium, evolved) that share one skeleton and one texture, stay light enough for phones, and export to FBX and GLB for Roblox. Use for evolving pets, monsters, bosses-to-be, merge or upgrade games, pixel creature skins, slow Blender creature builds, and picking tiles from the bundled 312-tile pixel texture pack.
---

# Beastforge

> **Beastforge is free** from [Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills/tree/main/skills/beastforge).

One recipe makes three forms of the same creature. They share bones, texture and foot positions, so a game can swap the mesh when a pet evolves and keep every animation.

Look at [three forms side by side](references/three-forms.jpg) and [calm to fierce faces](references/faces.jpg) before designing. Two examples ship with this skill: [Embershell](references/embershell.jpg), a simple four-legged one, and [Frostclaw](references/frostclaw.jpg), a crab with one big claw and six insect legs.

For one creature without evolutions, the Runehide skill in the same repository has eight ready body plans.

## Build

Needs Python 3.9+ and Blender 5.x. No Python packages, network or open Blender window. `S` is the folder that holds this file.

```sh
python3 "$S/scripts/forge.py" "$S/recipes/embershell.py" ./embershell      # check the setup with the example
cp "$S/recipes/embershell.py" ./frostback.py                              # then start your own
python3 "$S/scripts/forge.py" ./frostback.py ./frostback                   # draft: pictures in a few seconds
python3 "$S/scripts/forge.py" ./frostback.py ./frostback --final           # all views, FBX, GLB, reload checks
```

On Windows use `py -3`. Set `BLENDER_BIN` if Blender is not found. Recipes are Python programs, so only run ones you trust. Leave the bundled files as they are and edit copies.

## Work in this order

1. **Write one sentence per form.** Name the single feature that grows. "A mossy tortoise; its shell plates rise into spines; the shell splits into a volcano." If the third form needs a second idea, the first was too small.
2. **Block all three outlines before any paint.** Run a draft and open `outlines.png`. A stranger should put the forms in order from the black shapes alone.
3. **Set the face.** Calm for the Base, angry from the first evolution on. Follow [the design guide](references/design.md) and check it in `faces.png`, which shows the front and the raised game camera.
4. **Paint.** Use the pattern functions, the [texture pack](references/texture-pack.png) or your own. See [painting](references/painting.md).
5. **Fix what the report names**, then run `--final`. Open `ladder.png` and `views.png` yourself. The checks measure size, seams and bones. They cannot tell whether it looks good.
6. **Hand over** the `.blend`, the three FBX or GLB files, the textures, the recipe and `report.json`. Say what was not tested. In-game size, lighting, animation clips and frame rate need a check in the game.

## Rules that keep the forms compatible

- `build(k)` runs for `k` = 0, 1, 2. A part that keeps its **name** may move its points, and reuses the first form's texture area and weights. New geometry or new paint needs a **new name**.
- `BONES` stays the same for all forms. Attach new horns and spines to bones that already exist.
- Soles stay where the Base puts them. Widen a foot, but do not move it.
- Grow by reshaping the body: chest, limbs, jaw, horns, shell. Small spikes on an unchanged body do not read as an upgrade.
- Let glow spread: eyes on the Base, tips and seams on Medium, a full pattern on Evolved.

## Read when needed

- [design.md](references/design.md): outlines, faces and evolution ideas
- [painting.md](references/painting.md): shapes, colour ramps, materials and the texture pack
- [speed.md](references/speed.md): faster builds on your computer and lighter creatures in the game
- [roblox.md](references/roblox.md): import settings, loading and problems we ran into
