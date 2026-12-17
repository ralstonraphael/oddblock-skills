# Optional Blender workflow

Use for domes, swirls or dissolving shells. Render white on transparent for each layer.

## Good Good 3D's five-node recipe (reel `DdevHBXtAE7`)

Timing (Geometry Nodes):
1. `Scene Time` (Frame) into `Map Range` (Float, Linear, Clamp on), From Min 1, From Max 25 (the effect's frame span), To 0..1. This turns a frame range into a 0..1 value.
2. Into a `Float Curve` for easing (fast start, slow settle for growth; hump shapes for grow-then-shrink).
3. Drive `Transform Geometry` scale (or translation) with it.
4. Same timing on another object, offset in time: put a `Color Ramp` between Map Range and Float Curve and slide its black and white stops. That moves the start and end inside the same range.
5. `Store Named Attribute` (Float, Point) named `age` with the timing value, so the material can read it.

Mask (Shader):
1. `Noise Texture` (or Voronoi), fBM, Scale about 5, Detail 0, Roughness 0.5, Lacunarity 2.
2. `Math` Greater Than (threshold about 0.5) for a hard-edged mask.
3. Rough edges: mix more noise into the texture mapping vector with `Mix Color` set to Linear Light (factor about 0.9).
4. Animate the dissolve: `Attribute` node reading `age`, through `Map Range` (for example 0..1 to 0.25..0.84), into the Greater Than threshold.
5. Animate texture motion with the `Mapping` node's Location, not the W input of 4D noise. It is cheaper and ports to game engines.

Swirls:
1. Centre the texture mapping (location -0.5, -0.5) so it rotates around the middle.
2. A `Gradient Texture` (Quadratic Sphere or Spherical) times a `Multiply` value gives more rotation towards the centre; feed it into a `Combine XYZ` Z and into Mapping rotation.
3. Feed `Scene Time` in to spin it. On round objects, a cheap gradient comes from splitting Generated coordinates with `Separate XYZ`.

Shading: Emission only; the mask drives alpha; mix a contrasting colour into back faces. Keep each material simple and stack effects for richness.

## Baking any effect to a clean flipbook (yorusdevs Niagara video)

- Render every frame twice, once on black and once on white. Alpha = 1 - (white - black); colour = black / alpha where alpha > 0. Dark streaks vanish on black and soft glow vanishes on white, but the difference recovers both.
- For the white-layer method, render each layer pass (glow, rim, mid, core) as its own white-on-alpha sequence instead of one coloured render.
- Pack 16 frames into a 4x4 sheet at 1024x1024; chain sheets for longer effects (48 frames = 3 sheets).
- Loops: blend the last frames into the first. One-shots from a sim: drop the first (warm-up) frame.
- Run the same 4 px edge check as drawn sheets (`scripts/flipbook_preview.py`).
