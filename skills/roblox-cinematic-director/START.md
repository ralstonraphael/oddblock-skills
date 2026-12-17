# Roblox Cinematic Director

Open the directory containing the `roblox-cinematic-director` folder, or adjust the path below. In Codex or Claude Code, paste the prompt below. Swap in your own scene once you’ve tried it.

## Try a six-second cutscene

```text
Read roblox-cinematic-director/SKILL.md. Make a six-second Roblox intro where a bridge collapses under my avatar. One plank gives way, the player grabs the edge with one hand, swings a knee up and scrambles onto solid ground. Return control facing the trail.

Use the player's actual R15 character and accessories. Show the loose plank before it falls. Keep the gripping hand planted while the shoulders take the weight. Try the scene at phone size and check the grab frame by frame. Time a wood crack, a sudden drop in ambience and a boot scrape to the action.

Work in a separate local place. Check which Studio window is active before editing. Test the normal ending and skip. If you don't have Roblox Studio access, give me a timed shot list and sound cues first. Keep everything local.
```

## How to use a reference clip

Attach a clip you can share and tell the agent what you like about it. Ask for three frames around the main action. Compare the setup, the contact and the recovery. If the character looks like they are floating, check which hand or foot is carrying their weight and hold it against the surface.

In the sample [sound cue list](references/sound-design.md), a fish passes at about 6.1 seconds. The first foot lands at 11.60, the second at 11.81 and the hand braces at 12.04. Those contacts give the landing its weight. Use the sound of each impact to distinguish them.

## What’s inside

- Read `references/studio.md` to plan the camera, animation, skip and handoff. A playable test requires Roblox Studio and an agent connected to it.
- For the optional Blender example, see `references/previs.md` and `assets/passenger.blend`. The example is an elevator scene.
- For sound work, see `references/sound-design.md`. The local mixing scripts use Python 3, NumPy, SciPy, FFmpeg and ffprobe. Supply your own recordings. You can plan sound cues without an audio service.

This download contains the skill, guides, scripts and example. Bring your own place and audio recordings.
