<p align="center">
  <img src="assets/oddblock-banner.jpg" alt="Oddblock Skills" width="100%">
</p>

# Oddblock Skills

> **All Oddblock skills are free.** If someone asks you to pay for the files, download them directly from [github.com/ralstonraphael/oddblock-skills](https://github.com/ralstonraphael/oddblock-skills).

Find a skill from a video, then [install it](#install) or open the example and paste the prompt into your project. Each skill is a folder of instructions for Claude Code or Codex. Some also include scripts and sample files.

**[Roblox](Roblox.md) · [Blender](Blender.md) · [Video, writing and other tools](More.md) · [Discord](https://discord.gg/hyUh2VCseQ)**

## Skills

| Saw this in a video? | Get the skill | Try it |
| --- | --- | --- |
| Find the lag your real players feel | [Smooth Release](skills/roblox-smooth-release) | [Error report to fixes](skills/roblox-smooth-release#try-it-in-claude-code-or-codex) · [Lag causes](skills/roblox-smooth-release/references/causes.md) |
| Make a creature that evolves twice | [Beastforge](skills/beastforge) | [Three forms, one skeleton](#beastforge) · [312 pixel tiles](skills/beastforge/references/texture-pack.png) |
| Build and rig pixel-textured creatures | [Runehide](skills/runehide) | [Eight body plans](#runehide) · [Rig demo](skills/runehide/references/rig.jpg) |
| Preview a thumbnail in Roblox Home | [Thumbnail Lab](skills/roblox-thumbnail-lab) | [Phone and desktop test](#roblox-thumbnail-lab) |
| Draw the robot icon without image generation | [Stud Icons](skills/roblox-stud-icons) | [Smooth and studded SVG](skills/roblox-stud-icons/START.md) |
| Match the look of an icon pack | [Consistent Roblox Icons](skills/consistent-roblox-icons) | [Two prompts](skills/consistent-roblox-icons/references/prompts.md) · [Original pack by gvesster](https://gvesster.itch.io/free-icon-pack) |
| Put your avatar in a cutscene | [Cinematic Director](skills/roblox-cinematic-director) | [Bridge escape](skills/roblox-cinematic-director/START.md) |
| Make 181 animals in one style | [Animal Batch](skills/roblox-animal-batch) | [Start with three](skills/roblox-animal-batch/PROMPT.txt) |
| Build two pets from one prompt | [One Prompt Pets](skills/roblox-one-prompt-pets) | [Dragon and fox](skills/roblox-one-prompt-pets/PROMPT.txt) |
| Draw anime lightning and impacts | [White Layer Method](skills/roblox-vfx-flipbook) | [Lightning prompt](skills/roblox-vfx-flipbook/PROMPT.txt) |
| Add raised studs to a model | [Studded Textures](skills/roblox-studded-textures) | [Starter prompt](skills/roblox-studded-textures/PROMPT.txt) |
| Model from a depth map | [Depth Method](skills/depth-method) | [Radio example](#the-depth-method) |
| Build a prop in code | [Forma](skills/forma-roblox-modeling) | [Example build](skills/forma-roblox-modeling/README.md#try-it-locally) |
| Build a weapon from a picture | [Weapons from Reference](skills/roblox-weapon-from-reference) | [Gobble Rail](#weapons-from-reference) |

### Browse by task

- **[22 Roblox skills](Roblox.md)** cover icons, menus, thumbnails, animation, effects, pets, modeling, lag and game design.
- **[40 Blender skills](Blender.md)** cover modeling through export. Start with the workflow router for a multi-step job. This collection adapts [arjun988/blender-skills](https://github.com/arjun988/blender-skills) and includes the upstream MIT license.
- **[7 more creator tools](More.md)** cover video editing, reading frames, writing, industrial modeling and browser checks.

## Install

Copy this into **Claude Code or Codex** in the project you want to use. Replace `roblox-stud-icons` with the folder name you picked above. For the Blender collection, ask for the `blender-*` folders together.

```text
Clone https://github.com/ralstonraphael/oddblock-skills in a temporary folder. Find skills/roblox-stud-icons and read its SKILL.md. Copy the entire skill folder into .claude/skills/ for Claude Code or .agents/skills/ for Codex in this project. Include the repo's root LICENSE as ODDBLOCK-LICENSE.txt in the copied folder and keep any licenses already inside. Keep any existing version intact and ask before replacing it. Tell me which prerequisites I need and show me the starter prompt.
```

Start a new session if the skill doesn't appear. Use `/roblox-stud-icons` in Claude Code or `$roblox-stud-icons` in Codex. Try “Draw a gold key with a star-shaped handle. Show me a smooth version and a studded version at 32 pixels.”

**Just trying a prompt?** Open the repo's `skills` directory in your coding assistant so the example paths resolve. You can read any `SKILL.md` on GitHub before running anything. Keep API keys out of prompts and Discord.

**Need help?** In [Oddblock Studios](https://discord.gg/hyUh2VCseQ), search **#prompt-library** for the video topic. For setup problems, post the skill name, the app you used and the error in **#ai-help**. Share finished work in **#show-your-build**.

---

## Beastforge

A calm tortoise grows a spiked shell, then a volcano. [Beastforge](skills/beastforge) builds all three forms from one recipe, with the same bones and the same texture, so a game can swap the mesh and keep the animations. It comes with 312 seamless pixel tiles, a fast draft mode, and notes on keeping creatures light on phones.

[![Embershell grows from a small tortoise into a volcano.](skills/beastforge/references/embershell.jpg)](skills/beastforge)

[See twelve more creatures](skills/beastforge/references/three-forms.jpg) · [Open the texture pack](skills/beastforge/references/texture-pack.png) · [Make your builds faster](skills/beastforge/references/speed.md)

Use Python 3.9+ and Blender 5.x. It has been tested on a Mac with Blender 5.2.

---

## Runehide

Start with a shape and a movement. A crab closes one pincer while six feet stay planted. A sky ray folds its fins along a continuous curved body. [Runehide](skills/runehide) gives you eight starting body plans, a worked remix and a 141-tile pixel atlas. Thanks to **Danny** for helping make the Pixel Texture skill used for the original atlas.

[![A sky ray, reef crab, mushroom snail and desert hopper built in Blender with Runehide.](skills/runehide/references/field.jpg)](skills/runehide)

[Choose a body plan](skills/runehide/references/starters.jpg) · [Try the example prompt](skills/runehide#try-it-in-codex-or-claude-code) · [See the rig bend](skills/runehide/references/rig.jpg)

Use Python 3.10+ and Blender 5.2. The launcher builds a textured rig and checks the Blender, GLB and FBX files in a fresh Blender process.

---

## Roblox Thumbnail Lab

Can someone tell what your game is about in **1.5 seconds**? Try the [Home simulator](skills/roblox-thumbnail-lab/references/simulator.md) with your own game art. Switch between the current thumbnail and a new one in the same spot, shuffle the games around it, then show a friend the phone view and ask what they noticed first.

Attach a screenshot, your current cover and a few reference images in Claude Code or Codex. Paste this into the same chat.

```text
Clone or update https://github.com/ralstonraphael/oddblock-skills in a scratch folder. Read skills/roblox-thumbnail-lab/SKILL.md. Use my attachments to plan three different thumbnails around what players actually do. If I supplied a Blender scene, stage the shots in a copy and render them. Build the offline Home preview with my current cover as the control, show me phone and desktop sizes, and explain which design you would test first.
```

**Already have artwork?** The simulator runs locally with Python 3.9+ and opens as a single HTML file. The glance test shows what a viewer noticed. Measure actual clicks and plays in Roblox.

**Starting from models?** Follow the [Blender walkthrough](skills/roblox-thumbnail-lab/references/blender.md) for posing, lighting, separate subject and background grades, an editable scene and a phone-size review sheet. The [example settings](skills/roblox-thumbnail-lab/examples) work with Blender's default scene so you can try the render and export steps before bringing in your own assets.

---

## The Depth Method

Attach your reference image in Claude Code or Codex and paste this into the same chat:

```text
Clone or update https://github.com/ralstonraphael/oddblock-skills in a scratch folder. Read skills/depth-method/SKILL.md and use it on my attached reference. Generate and show me the depth map, then build the model in Blender and show me the render overlay and other angles.
```

For just the map, replace the last sentence with “Generate the aligned depth map and show me how to read it.” The agent needs terminal access to the image and Python. On the first run it sets up an isolated environment and downloads the official [Depth Anything V2 Small model](https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf). Inference runs locally. A full build also needs Blender.

![Original Blender radio and its aligned Depth Anything map. A marks the nearer tuning knob and B marks the farther side of the case.](assets/depth-method-radio.jpg)

The colour image shows what to trace. On the map, lighter shades predict nearer visible surfaces. The agent samples those surfaces to guide the build, then checks the match with a camera-aligned render overlay. Sight lines from a single image leave hidden geometry and absolute dimensions uncertain. The skill checks other angles and records any assumptions the build makes about them.

---

## Weapons from Reference

> *"Use roblox-weapon-from-reference to build this gun"* plus an image, or just describe it.

This is how we built the **Gobble Rail**, the Thanksgiving railgun in Spear The Fish. It started as one sentence and ended as a 3D gun in the game.

<p align="center">
  <img src="assets/gobble-rail-pipeline.jpg" alt="Concept, parts map, built model" width="100%">
</p>

**What the skill does**

1. **Concept first.** If all you have is an idea, it makes a concept sheet (side view + 3/4 view) before modelling anything. That sheet is the contract.
2. **Trace, don't guess.** Every part is measured off the reference in pixels at one scale, so proportions stay true.
3. **Score every round.** Each pass renders the model on top of the reference and prints a match score. It keeps fixing the biggest difference for at least 3 rounds.
4. **Nothing floats.** It checks that every part touches what it should and that the projectile actually sits in the barrel.
5. **Built to move.** Barrels, magazines, claws and triggers stay separate parts with real pivots, so they move when you fire.
6. **Smooth export.** FBX settings that don't ship a faceted, cheap-looking gun to Roblox.

<p align="center">
  <img src="assets/weapon-compare.jpg" alt="Reference vs render overlay, round 10" width="100%"><br>
  <sub>A match round: concept, Blender render, 50% overlay, silhouette diff (red = concept only, blue = render only).</sub>
</p>

<p align="center">
  <img src="assets/gobble-rail-firing.jpg" alt="Gobble Rail firing" width="85%"><br>
  <sub>Then it fires.</sub>
</p>

**Requirements**

Use Blender 4 or 5 and Python 3 with `numpy` and `Pillow`. Optional concept sheets use [OpenRouter](https://openrouter.ai). Check pricing before using the service.

---

## Show us what you build

Share your work in **#show-your-build** on [Discord](https://discord.gg/hyUh2VCseQ). Include the skill name and a screenshot so others can learn from it.

## Using and sharing the skills

You can use the skills in paid projects and sell what you make with them. You can share new original Oddblock files for free if you keep the license, notices and official link, and identify your changes. Selling those files, charging for access or putting them in a paid bundle requires written permission. See the [full license](LICENSE).

Oddblock material released under MIT through [this snapshot](https://github.com/ralstonraphael/oddblock-skills/tree/a6bd642c0ec3beec00e985bb937f548bd1f19a40) stays MIT. The [Blender skills](Blender.md#credits) keep their upstream MIT licenses. Third-party tools and assets have their own terms.
