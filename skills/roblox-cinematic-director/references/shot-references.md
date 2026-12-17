# From a scene list to usable shot references

Start with the question the reference must answer. Use a still for framing, a pose sequence for a decision, and a moving study for timing or weight. Spend the most detail on the transition most likely to fail. Keep a text-only request text-only.

## Establish what stays fixed

Use the supplied brief and approved designs for intent. When available, gather a clean gameplay wide, the real avatar and prop together, a side view of the hardest contact, and the first playable view after the cut. Record which source governs appearance, scale, motion and destination. If a placeholder stands in for a live rig, name the substitution. Use measured rig reach, bounds and world anchors for implementation. Mark missing measurements as unknown.

For spatially difficult action, draw or block a top view showing marks, camera side and travel. Add a side view for falls, jumps or a change of support. Use one origin and a known-size object. A depth map can suggest foreground ordering. It cannot establish absolute distances or hidden geometry.

## Make a list the animator can follow

Use one row per shot. Keep the same IDs in prompts, filenames, the edit and captures. Give the scene's frame rate and say whether out points are exclusive.

    Shot ID / in-out / panel or clip / change in belief or action / entry and exit pose / camera start, trigger and stop / sound cue / next input

For contact shots, add the supporting body or object, the limb by anatomical side, the last separated frame, first contact and first settled frame. Label screen direction separately. Distinguish an action performed by the character from input the player actually controls.

Generate the establishing frame or reuse the approved one. Feed it back with the last accepted pose to preserve proportions, costume, props, light and screen direction. Request the fewest panels that explain what changes. Keep typography and times in the list. Inspect each panel for early spoilers, hand swaps, extra limbs, changing scale, intersections and impossible camera travel. Correct a failed pose locally. Treat every generated pose as a proposal until it works on the rig.

## Use a short motion study when it answers a real question

For example, can a hanging character release the branch, close the gap and take the animal's weight? Show the closing momentum before release. Watch a fixed side view to separate body movement from camera movement.

1. Provide individual clean start and end frames, one continuous action, the direction of travel, intended contact time and what must remain unchanged. Avoid feeding a grid as a single opening frame. State the planned shot length separately from a slow-motion study.
2. Respect existing authorization for external media and spending. For [OpenRouter video](https://openrouter.ai/docs/guides/overview/multimodal/video-generation), check the current model catalog for first and last frame support, aspect, duration, resolution, audio and price. Keep credentials in secure runtime input. Send only the selected frames and motion prompt. Poll the existing job after submission. A new submission is a separate charge.
3. Inspect the clip at speed and step through the release, contact and settle. Record **keep**, **reject** and **rebuild on the rig** with timecodes. Flag cuts, drifting props, stretched bodies or motion that cheats the contact. Carry only sound physical ideas into the animation. Do not infer game events from generated footage.
4. Convert accepted moments to shot-relative frame offsets for the [review sheet](previs.md#check-the-exact-moment-something-changes). Compare concept, blocked motion and final gameplay at matching poses, aspect and scale. Check the actual return to control. Label timed artwork, generated motion and tested gameplay separately.
