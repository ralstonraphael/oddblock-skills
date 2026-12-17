# Blender previs and AI motion

## Work from an editable stage

Keep the creative direction specific to this scene. In a versioned working file, stage a continuous performance with simple geometry at the intended avatar proportions. Set the delivery aspect, fps and a cheap preview render. Place named cameras at physically plausible positions. Animate the subject first, then test camera motion against a locked view. Render the opening, last pose, each turn and both sides of contacts. Change the angle or pose when the subject merges with the background.

For drawing-led boards or tightly timed jokes, several held poses per shot can be enough. A moving shot, timing-dependent contact or camera handoff needs a moving test. Maintain clean source handles around cuts so a revision can slip timing without rebuilding the take.

## Make a review cut

The [example plan](../assets/passenger.json) and [editable demo stage](../assets/passenger.blend) form a self-contained six-panel exercise. For the demo, substitute "$SKILL/assets/passenger.blend" and "$SKILL/assets/passenger.json" for the two inputs below. The stage is blocked for six holds, with no polish between poses. For real work build a fresh stage suited to the brief. Copy the JSON to the project and adapt the cameras, beats and times to the actual performance. A plan alone cannot create the staging. For two versions, change only the storytelling variable under test. Use stable IDs and different output folders.

Run [cut.py](../scripts/cut.py) with Blender 5.2 in a separate background process. Set SKILL to this skill's absolute folder. The local command below expects FFmpeg with libx264 on PATH and a new directory for the result.

```sh
blender --background --factory-startup --disable-autoexec "/absolute/Stage.blend" --python-exit-code 1 --python "$SKILL/scripts/cut.py" -- "/absolute/edit.json" "/absolute/review-A"
```

Append a path to a premixed audio file after the output directory only if wanted. It starts at zero, pads silence or cuts to picture. Omit for silent review. No scene audio is included automatically.

- `fps` is an integer. Each shot needs a unique string `id`, exact `camera` object name, a one-line `beat`, integer source `frame`, positive output duration `frames`, and `mode`.
- `hold` repeats one rendered image. `play` renders consecutive source frames at matching fps. For example frame 121 with 12 frames of play uses 121 through 132 inclusive. For a stepped action, use distinct panel IDs such as 04a and 04b.
- The tool uses the file's active scene, renderer and resolution. Set a small preview size first. It bypasses the sequencer, compositor, border, multiview and camera markers in memory. Bake simulations before out-of-order sampling. It never saves the source. For final effects, use the actual finishing pipeline.
- Inspect `cut.mp4`, `sheet.png` and `cut.csv`. The original sheet shows opening poses in reading order. Output frame 0 is the start. Out points are exclusive. Check frame count, sync and duration against the last out point divided by fps. If execution failed, output may be partial. Correct the error and use a new folder. Run `python3 -B "$SKILL/scripts/test_cut.py"` for timing and review checks.

### Check the exact moment something changes

When a choice, impact or reveal happens inside a moving shot, mark the frames that prove it. Include anticipation, contact, response or recovery as useful. Put an optional `review` list on each relevant shot. For example, this shot uses source frames 121 through 132.

```json
{"id":"04","camera":"Wide","frame":121,"frames":12,"mode":"play",
 "beat":"The rider lets go to catch the passenger.",
 "review":[{"offset":0,"label":"Last safe grip"},
           {"offset":5,"label":"Hand opens"},
           {"offset":11,"label":"Both are falling"}]}
```

Offsets are integer frames from the shot's start, in strictly increasing order from 0 through `frames - 1`. The middle mark here samples source frame 126. A hold always samples its one pose. Use short visible actions for labels. After trimming, recheck the marks against the performance.

With marks, inspect `review.png` alongside `review.csv` and the full-size `moment-*.png` frames. The CSV gives output and source frame numbers, shot ID, elapsed seconds and the full label. The [labeling helper](../scripts/review_sheet.py) uses host `python3` with Pillow 10.1+ when available. The fallback is a plain sheet in CSV order. Without marks the original outputs are unchanged. Watch the movie without annotations to verify the timing and story still read.

## Direct motion by task

- For humanoid background movement, request a clear initial pose, physical action, stopping point and end pose. For instance, “Standing still, an exhausted courier straightens abruptly, takes one step back, then settles with weight on the back foot, chin raised.” Specify in-place versus travel. Match the final rig and review actual movement before selecting.
- For nuanced acting, shoot or use permitted reference. Compare guarded and unguarded takes at the same camera distance. Preserve asymmetry and the moment of hesitation. For a nonhuman character, design its own joint limits, center of mass and rhythm.
- For essential contacts, solve planted feet, fingertip, gaze or prop constraints on the final rig. Preserve weight transfer, arcs and delayed secondary action. Check planted points in world space across the contact. Retargeting can change reach and introduce sliding. Keep root travel under one owner.
- Compare AI output to a keyed take by repair time and acting clarity. For a strong shot retain editable animation, a camera, cue offsets and reference frames. A generated video can explore a look but cannot supply a rig or guarantee a matching playable camera.

## Optional tools to evaluate

These are leads, not prerequisites. Check current access, support, rights and cost before selection. Work locally with available tools unless the task authorizes external processing.

- [Scenario previs](https://github.com/scenario-labs/skills/tree/main/skills/dcc/blender/scenario-blender-previs-storyboard) for floor plans, alternative coverage and camera audits. [DirectorSKILL](https://github.com/wuwangzhang1216/DirectorSKILL) for staging. [Cinema skills](https://github.com/Benitoow/cinema-skills) for breakdowns and cut lists.
- [Animatica](https://github.com/animatica-ai/animatica-blender-plugin) for pose-guided takes. Verify cloud processing before submitting assets. [Kimodo](https://github.com/nv-tlabs/kimodo) for constrained motion if local resources and model licenses permit.
- [Roblox body capture](https://create.roblox.com/docs/animation/capture) or [Studio animation generation](https://create.roblox.com/docs/studio/mcp) for a compatible humanoid. Verify rig and feature availability. [Staticaliza](https://github.com/Staticaliza/Staticaliza-Blender-Animation-Tools) is a transfer candidate. Test a pan, lens change, planted hand and hard cut separately before trusting an import.
