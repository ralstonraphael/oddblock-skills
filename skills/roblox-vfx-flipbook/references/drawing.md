# Drawing notes

Choose a script and run it from the skill folder. For the preview, pass the folder containing a single set of four layer PNGs.

```bash
python3 scripts/slash_flipbook.py --out out/slash --seed 11
python3 scripts/impact_flipbook.py --out out/impact --seed 3
python3 scripts/reveal_flipbook.py --out out/reward --only reveal_burst
python3 scripts/flipbook_preview.py out/reward/reveal_burst/layers --out out/reward/preview
```

## Shape and timing

- Give a slash a heavy head and a long, thin tail. Taper both ends in every pose. Tear edges along the flow and cut thin gaps into the body. In the last frames, split the bright edge into curved dashes roughly five times as long as they are thick.
- Give an aura a gently irregular edge. Redraw the contour each frame so it crackles. For a seamless loop, match the last-to-first change to the rest of the cycle.
- Use the reference to study rhythm and shape. Draw original silhouettes for new effects.

## Other examples

`impact_flipbook.py` is the second worked example, a hit burst (use `--out out/impact`). It is directional: the long spikes point to +X, so the game rotates each particle to the hit's on-screen direction. The timing follows the anime rule:
- frames 0-1: full flash;
- then a hollow shock ring with spikes growing from it;
- then dashes flying out.

It also writes `streak/`, a 256 px spark streak for `VelocityParallel` sparks. Lessons from drawing it (2026-12-03):
- Once the centre hollows, start the spikes at the ring. Spikes that start at the centre leave a dark hole with spokes.
- Keep the ring's broken arcs long. Short arcs read as dots, not dashes.
- Make Mid the inner band of the ring. Otherwise the ring frames go dim.

`reveal_flipbook.py` draws the chest and reward set: `reveal_burst`, a one-shot slam; `rays_loop`, seamless turning god rays; and `star_pop`, a sparkle that swells and then pops. Pick one with `--only`. Lessons:
- **God rays:** a flat wedge with a club-shaped end reads as a flower or a paint splat. Make Glow a wide wedge with a heavier blur (9) so its ends go soft, then put thin pointed beams on top. Each layer up the stack is shorter, so the light is hottest at the centre.
- **Seamless loops:** spin by exactly one pattern period over the 16 frames, and give rays that trade places the same jitter.
- **Rings with rays:** keep the rays outside the ring in every frame. Rays crossing it look like clock ticks.

## PhotoCraft driver notes

- `photocraft-cli serve` speaks JSON lines: `{"id","method","params"}`. Methods: `doc.new`, `engine.execute` (`{"command": id, "params": {...}}`), `doc.exportLayers` (`{"dir","format","prefix","visible_only"}`), `doc.save` (`{"path"}`), `doc.inspect`.
- `serve` writes nothing without `--automation-read-root <dir> --automation-write-root <dir>`. Paths must be relative to that root; absolute paths and `.` components are refused.
- `path.set` holds at most 4096 knots per path: draw one frame per path (`path.set`, `path.fill`, `path.delete`).
- Cut rips with a subpath whose `"op": "subtract"` in the same `path.set`.
- Glow: fill, then `filter.blur.gaussianBlur` `{"radius": r}` on that layer.
- Hide the dark Background (`layer.setProps {"visible": false}`) before `doc.exportLayers` with `visible_only`, so it is not exported.

## Game-feel layer

Optional cues from Egor. Keep gameplay changes separate from visual timing.
1. **Flash** the target white for a few frames.
2. **Sound**: a sharp whack on the exact impact frame.
3. **Particles** blasted out in the direction of the hit.
4. Match the existing knockback timing if the game has it.
5. **Shake + freeze**: a tiny camera shake and a hitstop of a few frames. Out of health: pop it like a balloon (burst of chunks).

Rewards and openings (Egor's chest): wobble faster and faster then squash; stretch up tall and spring back; slam open with a freeze and camera shake; light from inside with slowly turning rays; a shockwave ring on the slam; big stars that pop like bubbles; tiny sparks that keep floating up.

Emitter defaults (Yelik Dev): `LightEmission = 1` for loose sparks and embers (not for the drawn layers; see above); `Size` as a curve (small at birth, peak early, shrink to 0); `Transparency` fading in at the start and out at the end so particles never pop. Exception for anime impacts: the hit flash is full on frame 1 and then cuts, it never fades. That cut is what makes it hit hard.

## Making more effect types

Same method, different geometry. Notes from the source videos:
- **Lightning**: jagged zigzag polyline thickened into a polygon; branches; it flashes and swaps shape every frame or two instead of moving smoothly; last frames break into small shards.
- **Fire**: lumpy teardrop blobs that rise, split and shrink; flat tones, three-tone cartoon lighting (white-yellow centre, orange-red outside, cooling to almost black); the outline gets lumpy with holes so it breaks apart like clouds.
- **Rings/vortex**: 3 to 5 crescent blades around a centre, rotating and thinning frame to frame; inner ones lead.
- **Special/beam**: a vertical jagged column; keep it inside the 4 px margin.
- **Waves**: every piece swaps to a new shape every few frames (it flashes, it does not bounce), plus sub-effects around it (shock rings, dust, wind lines, sparks).
- **Loops** blend the last frames into the first; a one-shot that was baked from a sim starts on its second frame.
- Longer effects chain sheets: a 48-frame explosion is three 4x4 sheets played one after another.
