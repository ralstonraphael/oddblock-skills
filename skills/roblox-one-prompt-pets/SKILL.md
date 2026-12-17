---
name: roblox-one-prompt-pets
description: Designs and builds original stylized Roblox companion models in Blender from one brief. Use for one-shot pet modeling, hatchable creatures, studded textures, expressive faces, rigid animation loops and multi-angle Blender previews.
---

# One Prompt Pets

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Turn one request into finished editable Blender scenes. Work through design, construction, inspection and fixes in the same run. Follow the requested count. [The sample prompt](PROMPT.txt) asks for two. [Mochi](assets/three-quarter.png) is a runnable moon moth example.

## Starting point

- Use the user's species, palette, signature feature and movement. Infer missing creative details. When the brief is open, choose contrasting profiles and show those choices in the result.
- If the user supplies references, match the proportions and landmark counts they show. Label unseen surfaces you invented. A single sentence is enough to start. No image generator, online service, paid add-on or preexisting model is required.
- Work in a fresh output folder per pet. Copy the scripts into a working directory for edits. Use a fresh Blender process with factory startup. Avoid modifying an open scene. The included example was tested with Blender 5.2.1. Use the local Blender executable or its full path.
- Run the example below to learn the structure if useful. For a new request write a new builder per species using the helpers. Replace the anatomy, pivot layout, panels, markings and movement. Deliver the actual requested pets, even when the example renders successfully.

## One brief, four passes

1. **Pick the big shapes and the action.** Write one line per pet listing its species, characteristic outline, expression, identifying feature, main motion and what follows a beat later. Plan where each part hinges. Use the [dragon and fox notes](references/design.md) for proportions and timing.
2. **Build from every angle.** Start with a rounded head and smaller body. Block in the distinguishing parts before the jewelry. The first silhouette should read without glowing effects. Finish the side and rear, connect the roots of wings and tails, and carry the markings onto the back. Put the expression on the actual head geometry and check it during a blink.
3. **Give the surfaces a studded finish.** Use the [stud recipe](references/studs.md) on broad forms by default. Keep pupils, highlights, mouth, tiny details and polished accents clean. Use the same pitch across parts with applied scale. Check that the relief holds still when the pet turns.
4. **Animate, inspect, repair.** Use a root, head, blink controls and separate pivots for each moving feature. Animate anticipation, a clear peak and a soft recovery. Delay distal parts. Preserve breathing room between wings, tails and ears. Default to 24 fps, render 1–144, and repeat frame 1 at 145 for interpolation. Rebuild after fixing defects.

## Run the bundled example

In this skill directory, choose a fresh path in a writable workspace.

```bash
blender --background --factory-startup --python-exit-code 1 -P scripts/mochi.py -- --out builds/mochi-01
```

The example creates an editable scene, a triangle and loop report, six PNG previews, and two reusable stud maps. It uses Blender's own Python. No package installation is needed. See [the scripting guide](references/build.md) for using the helpers, rendering a movie and troubleshooting. If Blender is unavailable, provide the scripts and identify the unverified steps.

## Review before delivery

- Open the renders. At 96 px check species, expression and feature count. At full size check the profile for floating eyes, gaps, intersections, covering trim and stretched studs. Inspect the back and peak pose. Compare pets at the same visual scale.
- Watch the motion across a loop boundary. Inspect the blink, anticipation, peak and recovery. A matching first and final transform alone does not prove smooth movement.
- Read each audit. Report mesh, material and evaluated triangle counts. The example uses a 20,000 triangle design target for the whole Blender preview. Follow a supplied budget instead. Check the real game separately for cost at the intended simultaneous pet count.
- Hand over the scenes, editable scripts and dependencies, textures, views, animation preview and concise results. Mention any checks you could not perform. Keep source and export copies separate. These are rigid Blender previews. A game rig, UV baking, importer tests and device performance checks require their own evidence. Keep uploads, changes to places and publishing outside this default workflow.
