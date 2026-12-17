# From the cut to the playable scene

## Plan the handoff first

Write what starts the sequence, whose camera it owns, the earliest allowed input, what changes in the world, and what should be true after completion, interruption or skip. Choose a concrete final aim point, visible affordance and player action. Work backward from the actual gameplay pose and field of view. A fade can hide a load but it cannot tell the player where to go.

Use current Studio guidance and the project's authorized editing workflow for implementation. Confirm the right place, mode and ownership before changing it. If Studio is unavailable, finish the offline timing, asset mapping and proof plan. Report the missing in-engine checks. Avoid treating a supplied local export as current live code.

Check whether the moment works from the gameplay camera. Take control only for information or performance that needs the framing, within the brief. Let an incidental line, a companion's response or the payoff of a familiar gesture continue during play when it can be seen safely.

**Interactive scenes.** Rehearse paths on paper before animating. Give each supported input a visible response, including doing nothing if allowed. Keep the result consistent with real game state. In the elevator example, a returning player might hold the door early. The giant hand arrives late and gives a thumbs-up. Otherwise it catches the door as before. Both routes admit the chick, with different reactions. Offer this only when the game can honor the action.

## Transfer one difficult shot first

1. Bring the edit, timing table, reference frames, cast and cue list. For each shot specify its scene anchor, camera start/end framing, subject scale, eyeline, contact frame, first visible reveal and exit pose. Recreate the shot around a local stage anchor so rotating or relocating the stage preserves relationships.
2. On the intended rig, verify joint names, rest pose, scale, axis orientation, root travel and animation ownership. Compare first, middle, contact and last poses side by side. Re-key a contact if retargeting breaks it. For a live avatar, test large accessories and body variation. Use a double when a controlled silhouette is necessary and compatible with the brief.
3. Match composition through the final viewport. Compare head height and eye location as fractions of frame height and width. Match perspective, camera roll, effective field of view and aspect policy. Blender lens millimeters alone do not specify the Roblox view. Check scene and camera coordinate conversions separately. A hard cut must switch directly between shots without blending through walls.
4. Keep the visual hierarchy on low graphics with only geometry, color and available lighting. Use effects as accents. Confirm required actors, props, audio and distant scenery are ready before taking input. If a critical dependency fails, use a short fallback and a reachable playable state.
5. Test the hardest shot inside Studio before committing to the full sequence. If the staging fails, fix it there and update the reference edit.

## Polish a moving shot

- **Framing.** Test the near side of every orbit in both requested aspect ratios. Step through the turn frame by frame. A lamp that clears the wide camera can fill the vertical frame for a tenth of a second. Keep the near path clear, cap the orbit radius where scenery closes in, and limit lead toward a second actor so the player stays readable.
- **Light and motion.** Compare lighting on the first face, fastest pass and landing together. Separate the silhouette with a directional key, cooler fill, contact shadow and a little haze. Let the head lead the shoulders. Offset trailing limbs and feather tips. Verify a planted hand or foot against the floor from a second angle.
- **Effects.** Attach trails to the actual moving tips and taper them with speed. A burst should originate at the gate, wake or point of impact. Follow the initial impulse with a different material response such as drift, spray or settling petals. Carry the moving silhouette through fog. Remove a bright wipe or flat ring if it obscures the contact.
- **Release.** Distinguish the movie's last frame from the playable exit. Match camera direction, pitch, distance and focus across the handoff. If an orbit continues over the live player, release locomotion on time and cancel the camera blend on interruption or replay. Consume a shared skip key through release so a skip cannot trigger a jump. Test the next intentional jump separately.

## Runtime contract

- One active owner for camera, focus, field of view and input. Coordinate with the game's controller. Capture only the state the sequence needs to change. Restore only state it still owns. Reconcile replaced cameras, new characters and menus opened during playback. Avoid blanket UI toggles.
- Use elapsed time for the edit. Sample within shots and switch at their boundaries. Associate contacts with animation markers where appropriate. Dispatch crossed cues once per run, including under a hitch. Avoid replaying stale impacts on skip. Keep authoritative outcomes on the server and presentation local. Shared scenes need a policy for late joins and individual skips.
- Provide a readable skip affordance across supported controls when skipping is appropriate. Keep audio tails, captions, reduced motion and repeat views intentional. End, skip, interrupted load, respawn, errors and replacement by another sequence should converge on safe cleanup. Disconnect callbacks and discard temporary actors, tracks, sounds and overrides.
- For any external player, inspect how it advances time, dispatches cues and restores state. A capped timestep can slow the picture while music runs ahead. A repeated frame can fire the same cue twice.

## Evidence to collect

| Trial | Observe |
|---|---|
| First encounter, immediate repeat and skip | Start one real action before the trigger and finish one meaningful action after it. Compare actual and authored duration, count critical cues, measure total time without control across the loop and try the next input. Keep the payoff and destination clear on every route. |
| Interactive paths | Try early, late and absent input where supported. Verify the character responds to the chosen path and the outcome occurs once. |
| Different refresh rates and a hitch | Check cadence, elapsed drift and once-only effects. Distinguish observed device rates from a simulated test. |
| Skip before, during and after reveal | Verify the intended outcome, previous UI state, camera, controls, sound and absence of stale callbacks. |
| Cold load, missing actor, respawn, menu, retrigger | Verify recovery without a stranded player or duplicated result. |
| Small screen, wide screen, reduced motion | Inspect crop, readable silhouette, captions, touch targets and the final gameplay aim. |
| Captioned dialogue | On a narrow view, interrupt a wrapped line during its fade. Confirm the new speaker stays visible and the last line and touch prompt can coexist. |
| Multiplayer where relevant | Confirm the other client's camera, shared world state and late arrival behavior. |

Record each relevant test as observed, failed or untested with the reason. Report the highest-impact remaining issue. Distinguish an offline render, Studio preview, saved edit and published experience.

Consult the applicable current guides for [camera](https://create.roblox.com/docs/workspace/camera), [animation events](https://create.roblox.com/docs/animation/events) and [streaming](https://create.roblox.com/docs/workspace/streaming).
