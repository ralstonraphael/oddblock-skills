# Roblox Weapons from Reference (Claude skill)

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Turns a reference image (or a written idea) into a game-ready Roblox weapon. It runs a measured match loop
(trace, overlay, IoU score each round), checks that parts actually connect, keeps moving parts separate,
and exports a smooth FBX for Studio.

## Install
Tell your agent: "Clone https://github.com/ralstonraphael/oddblock-skills and copy skills/roblox-weapon-from-reference into ~/.claude/skills/. Include the repo's root LICENSE as ODDBLOCK-LICENSE.txt in the copied folder."
Then restart it and say: "Use roblox-weapon-from-reference to build this gun" plus your reference image.

Codex users: `agents/openai.yaml` is included.

## What you need
- Blender 4.x or 5.x
- Python 3 with numpy and Pillow for the compare scripts
- Optional: an OpenRouter key in `OPENROUTER_API_KEY` to generate a concept sheet when you only have an idea (~$0.14 per sheet)

## Files
- `SKILL.md`: the workflow Claude follows
- `references/`: the match loop, alignment checks, Studio import and test checklist
- `scripts/examples/`: compare and camera-solve scripts plus an example gun spec. They are examples
  from a real build: crop boxes and correspondences are for those mockups, so measure your own.

Made by Oddblock Studios. Post what you build in #show-your-build on our Discord: https://discord.gg/hyUh2VCseQ
