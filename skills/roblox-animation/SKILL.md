---
name: roblox-animation
description: Block and refine Roblox animation clips for characters, props and first-person viewmodels. Use for posing, contact, loop timing, Blender export and Studio playback markers.
---

# Roblox animation

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Animation is decided in the first ten minutes, in the poses — not in the polish. The failure
mode this skill exists to prevent is smoothing a bad blocking pass until it is uniformly
mushy and calling it done.

**Two rules that decide most outcomes:**

1. **Silhouette before motion.** If the major poses do not read while scrubbing, no amount of
   curve work will save it. Judge blocking on stills, not playback.
2. **Author what has a performance; leave the rest procedural.** Body mechanics, reloads and
   hand/weapon recoil belong in a clip. Camera kick, idle sway, aim offsets and dynamic look
   belong in Roblox code. Baking runtime feel into a clip makes it un-tunable — see
   `reference/roblox-runtime.md`.

## Start from the target rig

Inspect the source rig, rest pose, frame rate and intended player camera. Keep the original rig untouched. For a prepared rig, work in a copy. For a new import, use an FBX handoff supported by the target setup, or a compatible Studio export plugin and its matching Blender add-on. The optional `rbxanims_*` operators in the Blender notes refer to the Den_S add-on fork by Cautioned. Check which operators exist in the installed version before using them.

## Workflow

Run these in order. Each phase has a gate; do not carry a failed gate forward.

1. **Understand** — rig, purpose, 1st/3rd person, loop or one-shot, duration, FOV, weapon,
   contact points, markers, personality. Missing but non-critical? Choose a sensible default
   and say what you chose. Fill `templates/animation-brief.md`.
2. **Reference** — break the action into named beats: Ready · Anticipation · Action · Impact ·
   Overshoot · Recovery · Settle. Name the strongest silhouette.
3. **Working file** — duplicate the master. Version it: `Speargun_Fire_v001.blend`. Never
   animate in the master.
4. **Blocking** — pose-to-pose, constant interpolation, storytelling poses only.
   *Gate: does it read while scrubbing?*
5. **Breakdowns** — only keys that control arcs, spacing, hand paths, overlap, drag.
6. **Spline / polish** — Graph Editor with intent. Sharp for impact, eased for organic.
   Offset joint timing so nothing starts and stops together.
   *Gate: no two limbs settle on the same frame.*
7. **Contact / IK** — hands locked to the weapon unless slipping is deliberate. Check from
   several angles.
8. **Preview** — render from the gameplay camera **at gameplay FOV**, plus side and 3/4.
   *Gate: you have actually looked at it. Never claim it reads well unpreviewed.*
9. **Export** — use a compatible add-on bake or FBX. Preserve scale, orientation, duration.
10. **Validate in Studio** — rig, axes, scale, joints, duration, loop flag, priority, blending,
    camera clipping, hand/weapon separation.
11. **Iterate** — fix the largest problem first, one class at a time: silhouette → timing →
    spacing → contact → arcs → overlap → polish. Never add keys to hide a structural fault.

Details: `reference/blender-workflow.md`, `reference/animation-principles.md`.
Weapons: `reference/weapon-animation.md`. Runtime split and markers: `reference/roblox-runtime.md`.
Before declaring done: `checklists/animation-qa.md`.

## Markers, not timers

For clip-synced presentation, prefer `GetMarkerReachedSignal` to a fixed delay. Keep ammunition, damage and reward validation on the server. Example marker names include

`Fire` · `SpearReleased` · `ReloadStart` · `SpearRemoved` · `SpearInserted` ·
`ReloadComplete` · `Footstep` · `Splash` · `Impact`

## Reporting

Always report: file created · duration · fps · major poses · markers · export location ·
remaining issues. State plainly what you previewed and what you did not.
