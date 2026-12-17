# Runehide

Turn a creature idea into an editable Blender model with a pixel texture, a working rig and FBX and GLB exports. Pick a starting shape from the eight below or describe something new.

**[Free from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills) · [Quick start](references/quick-start.jpg) · [Agent instructions](SKILL.md) · [How the rig works](references/rig.jpg)**

Thanks to **Danny** for helping make the Pixel Texture skill used to build the original atlas.

![Choose a body plan. A forest hare, a sun bird, a coiled viper and an ice gorilla.](references/starters.jpg)

![Four more body plans. A gliding ray, a reef crab, a garden snail and an upright hopper.](references/field.jpg)

## Try it in Codex or Claude Code

You'll need Python 3.10 or newer and Blender 5.2. The scripts run locally with Blender in the background. You can leave an open scene alone. Paste this request into your coding agent from a project folder.

```text
Clone https://github.com/ralstonraphael/oddblock-skills in a temporary folder. Read skills/runehide/SKILL.md. Copy that whole skill folder into .agents/skills/ for Codex or .claude/skills/ for Claude Code in this project. Keep the license, images and code together. If Runehide is already installed, preserve my edits. Check Python and Blender, then build the bundled gorilla with --views in a new project folder. Show me the planted and raised fists, run the export checks and give me the Blender, GLB and FBX files.
```

Then try a creature of your own.

> Use Runehide to make a hermit crab carrying a tiny mushroom garden. Give it a broad sideways stance, one oversized claw and a striped shell. Show me the outline, then open the claw while the mushrooms stay put.

## Run a recipe directly

From the root of this repository, pick a new output folder for each run. Replace `ray` with `crab`, `hopper`, `snail`, `wing`, `coil`, `runner`, `gorilla` or `skipper`. The last example is a [remix of the runner](references/remix.jpg). Use only Python recipes you trust.

```sh
python3 skills/runehide/scripts/make.py ray ./my-ray --views
```

Use `py -3` on Windows. Set `BLENDER_BIN` to your Blender executable if detection fails. Edit the saved `recipe.py` to change the next build. Use [the variation guide](references/body-plans.md) to combine structures and [the tile sheet](references/tiles.png) to design a new coat.

## Check the pose

![The shoulder, elbow and wrist in two Blender poses.](references/rig.jpg)

Runehide builds joints and weights from the landmarks in each recipe. It opens the saved models in a fresh Blender process and checks that each weighted joint moves its part without disturbing other branches. The poses are stills. Animation clips, rigging an existing imported mesh and in-game testing are separate steps.

Check orientation, size and texture filtering in your game engine. FBX can reopen with softer filtering. GLB preserves the nearest-sampling setting in Blender.

[Share your build in the Oddblock Discord](https://discord.gg/hyUh2VCseQ). If something breaks, include the recipe name, Blender version and the error with personal paths removed. [You can also open a GitHub issue](https://github.com/ralstonraphael/oddblock-skills/issues).
