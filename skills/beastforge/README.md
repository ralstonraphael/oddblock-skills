# Beastforge

Make a creature that evolves. One recipe gives you a base, a medium and a fully evolved form with the same bones and the same texture, ready for Roblox or another engine.

**[Free from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills) · [Agent instructions](SKILL.md) · [Texture pack](references/texture-pack.png) · [Speed tips](references/speed.md)**

![Embershell grows from a small tortoise into a volcano.](references/embershell.jpg)

*Embershell, the example in this folder. 1,650, 1,976 and 2,304 triangles, sharing one 512 pixel texture.*

## Try it in Claude Code or Codex

You need Blender 5.x and Python 3.9 or newer. Paste this into your coding agent from a project folder:

```text
Clone https://github.com/ralstonraphael/oddblock-skills in a temporary folder and read skills/beastforge/SKILL.md. Copy that whole skill folder into .claude/skills/ for Claude Code or .agents/skills/ for Codex in this project. Keep any existing version. Check that Blender and Python work by building the bundled Embershell example, and show me ladder.png.
```

Then describe your own:

> Use beastforge to make a frost crab that evolves twice. Base: a calm crab with one snowy claw. Medium: the claw grows ice blades. Evolved: a glacier on its back. Show me the black outlines before you paint it.

![Frostclaw: a frost crab whose claw and glacier grow.](references/frostclaw.jpg)

*Frostclaw was made with this skill from a brief like that one. Its recipe is included.*

## What is inside

- **Three forms from one recipe**, with checks for triangles, foot position, bone weights and outlines that look too alike
- **312 pixel tiles**: 26 seamless patterns in 12 palettes, 32 x 32 pixels, usable without the rest
- **A fast launcher**: quick drafts, no repeated work, and one Blender at a time so your computer stays usable
- **Guides** for [design and faces](references/design.md), [painting](references/painting.md), [speed](references/speed.md) and [Roblox](references/roblox.md)

## Creatures made this way

![Twelve creatures in three forms each.](references/three-forms.jpg)

These are from our own game and are here as a reference for shapes and colours. Their files are not included.

You may use what you make, and the tiles, in free and paid games. The files themselves may not be resold. See [the license](ODDBLOCK-LICENSE.txt).

[Show us your creature in the Oddblock Discord](https://discord.gg/hyUh2VCseQ).
