<p align="center">
  <img src="assets/oddblock-banner.jpg" alt="Oddblock Skills" width="100%">
</p>

<p align="center">
  <b>Agent skills from the team behind Spear The Fish on Roblox.</b><br>
  The same instructions our agents follow to build our game, one skill at a time.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#skills">Skills</a> ·
  <a href="#roblox-thumbnail-lab">Thumbnail Lab</a> ·
  <a href="#the-depth-method">The Depth Method</a> ·
  <a href="#weapons-from-reference">Weapons from Reference</a> ·
  <a href="https://discord.gg/hyUh2VCseQ">Discord</a>
</p>

---

## Install

Paste this into Claude Code or Codex to install a skill for your project. Replace `depth-method` with the skill you want.

```text
Clone or update https://github.com/ralstonraphael/oddblock-skills. Install skills/depth-method in my current project under .claude/skills/ for Claude Code or .agents/skills/ for Codex. Then tell me how to invoke it.
```

Invoke `/depth-method` in Claude Code or `$depth-method` in Codex. If it does not appear, start a new session in the project. To run the workflow directly in your current chat, use the prompt in [The Depth Method](#the-depth-method).

## Skills

| Skill | What it makes | Needs |
|---|---|---|
| [**roblox-thumbnail-lab**](skills/roblox-thumbnail-lab) | Stage a Blender shot and compare covers or icons in a simulated Roblox Home feed | Python 3.9+, optional Blender 5.x and Pillow |
| [**roblox-weapon-from-reference**](skills/roblox-weapon-from-reference) | A game-ready Roblox weapon from a reference image or a one-line idea | Blender |
| [**depth-method**](skills/depth-method) | Aligned depth maps and editable Blender props checked against a reference | Python, Blender for modeling |

More drop as we build them. Watch the repo or join the [Discord](https://discord.gg/hyUh2VCseQ) to catch them.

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

**You'll need:** Blender 4 or 5, Python 3 with `numpy` and `Pillow`. Optional: an [OpenRouter](https://openrouter.ai) key in `OPENROUTER_API_KEY` for concept sheets (about $0.14 each).

---

## Show us what you build

Post your builds in **#show-your-build** on our [Discord](https://discord.gg/hyUh2VCseQ). The best ones end up in a TikTok.

<sub>Made by Oddblock Studios. MIT licensed: use it, change it, ship it.</sub>
