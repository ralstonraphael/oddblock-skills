<p align="center">
  <img src="assets/oddblock-banner.jpg" alt="Oddblock Skills" width="100%">
</p>

<p align="center">
  <b>Claude skills from the team behind Spear The Fish on Roblox.</b><br>
  The same instructions our agents follow to build our game, one skill at a time.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#skills">Skills</a> ·
  <a href="#weapons-from-reference">Weapons from Reference</a> ·
  <a href="https://discord.gg/hyUh2VCseQ">Discord</a>
</p>

---

## Install

Paste this to your agent (Claude Code, Codex, or anything that reads skills):

```text
Clone https://github.com/ralstonraphael/oddblock-skills and copy the skills in its skills/ folder into ~/.claude/skills/. Then tell me which ones you installed.
```

Or do it yourself:

```bash
git clone https://github.com/ralstonraphael/oddblock-skills.git
cp -R oddblock-skills/skills/* ~/.claude/skills/
```

Restart your agent and the skills load on their own. To get new skills later, run `git pull` in the repo and copy again.

## Skills

| Skill | What it makes | Needs |
|---|---|---|
| [**roblox-weapon-from-reference**](skills/roblox-weapon-from-reference) | A game-ready Roblox weapon from a reference image or a one-line idea | Blender |

More drop as we build them. Watch the repo or join the [Discord](https://discord.gg/hyUh2VCseQ) to catch them.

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
