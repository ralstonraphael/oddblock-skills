# Roblox setup

After preview approval, import the four transparent PNGs for each effect under the intended creator. Use each image content ID and confirm that it renders. Keep each effect's files together and match the layer names to the palette keys.

## Match the clip

The two groups use the same palette in Glow, Rim, Mid, Core order. The colors are `#7A4DFF`, `#3FA9FF`, `#C8F0FF`, `#FFFFFF`. Each group fires its four layers simultaneously. Use the camera-facing settings below for both. In the dark scene the main burst and the charge played at 30 fps, with LightEmission values of 0.85, 0.35, 0.55 and 0.8 and Brightness of 3.2. The sample below uses more restrained daylight values.

The example builds a slash aligned to an attachment. For the lightning examples set Speed to zero, choose FacingCamera and pass the four image URLs and four colors for that group. Call play on the charge group during windup, then on the impact group at contact. Use separate hosts if the burst needs to stay at the contact point as the target moves.

## Four stacked emitters per effect

```lua
-- One effect = four ParticleEmitters on one Attachment, one per white layer.
-- Colour comes from Color, so the same four textures serve every palette.
local LAYERS = {
	-- name, ZOffset (higher draws nearer the camera), LightEmission
	-- LightEmission 1 washes the layers out to white in a daylight scene; these held their colour (checked in Play 2026-12-03)
	{ name = "Glow", z = 0.00, light = 0.6 },
	{ name = "Rim",  z = 0.05, light = 0.0 },
	{ name = "Mid",  z = 0.10, light = 0.2 },
	{ name = "Core", z = 0.15, light = 0.4 },
}

local FRAMES, FPS = 16, 24

local function buildFlipbook(attachment: Attachment, textures: { [string]: string }, palette: { [string]: Color3 }, size: number)
	local emitters = {}
	for _, layer in LAYERS do
		local e = Instance.new("ParticleEmitter")
		e.Name = "FX_" .. layer.name
		e.Texture = textures[layer.name]                         -- "rbxassetid://<image id>"
		e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4
		e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot       -- plays the 16 frames once over Lifetime
		e.Lifetime = NumberRange.new(FRAMES / FPS)
		e.Rate = 0                                               -- only :Emit()
		e.Speed = NumberRange.new(0.01)                          -- tiny speed gives VelocityPerpendicular a direction
		e.EmissionDirection = Enum.NormalId.Top                  -- the attachment's up axis = swing-plane normal
		e.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
		e.LockedToPart = true
		e.Size = NumberSequence.new(size)                        -- check: Size may be half the drawn width
		e.Color = ColorSequence.new(palette[layer.name])
		e.LightEmission = layer.light
		e.ZOffset = layer.z
		e.Rotation = NumberRange.new(0)
		e.RotSpeed = NumberRange.new(0)
		e.Parent = attachment
		table.insert(emitters, e)
	end
	return emitters
end

local function play(emitters)
	for _, e in emitters do
		e:Emit(1)
	end
end
```

- For a camera-facing effect (hit burst, aura, explosion), set `Speed` to zero and use `Orientation = FacingCamera`.
- To aim a slash, rotate the Attachment: its up axis is the swing-plane normal and the drawing's arc lies in that plane.
- A palette is four `Color3`s. Starting points from the preview script: storm `#7a4dff #3fa9ff #c8f0ff #ffffff`, fire `#ff4a10 #ff6a1a #ffc24a #fff8e0`, poison `#38e04a #2fb83d #b8ff6a #f6ffe6`, void `#8a3cff #4b16b8 #b77cff #f3e8ff` (Glow, Rim, Mid, Core).
- A drawn flipbook already animates its own shape, so keep `Size` and `Transparency` flat on these four emitters. The Yelik Dev size curve and fade belong on the loose particles around the effect (sparks, dust, embers), not on the drawn sheet.
- Never share one emitter set between players with different palettes: changing `Color` retints particles already in flight. Build a set per weapon or per player.

## Playtest checklist

These each cost a playtest to find. Check them before tuning anything else.
- **Rotation direction.** A `FacingCamera` particle's `Rotation` turns it counter-clockwise on screen. To point a drawing whose spikes run along +X at a screen angle `a` (measured counter-clockwise from screen right), set `Rotation = a`, not `-a`.
- **Streak sparks.** A streak drawn upright needs `Rotation = 90` with `Orientation = VelocityParallel`, or it flies sideways.
- **Daylight.** `LightEmission = 1` on every layer turns the effect white and flat outdoors. Use Glow 0.6, Rim 0, Mid 0.2, Core 0.4 (above). The same bug showed up in another reveal effect that used 1 on all layers.
- **Same-frame Emit.** `Emit` is deferred: two `Emit` calls on the same emitter or attachment in one frame both draw at the attachment's end-of-frame position. Moving `WorldPosition` between them does nothing. Keep a small pool (3 worked) of attachment + emitter sets per look and rotate through it.
- **Cold textures.** The first emits of a session can draw nothing or a blurry mip. At start, emit once from every emitter at a hidden host and call `ContentProvider:PreloadAsync` on the emitters. A hit in the first ~4 s can still show one soft frame.
- **Live properties.** `Size` and `Color` are read live, so changing them retints or resizes particles already in flight. `TimeScale = 0` freezes an emitter, which is handy for screenshots.
- **Testing from the command bar.** `require` from an `execute_luau` context returns a separate module instance with its own runtime folders. Count or pause across every copy, not only the one you required.
- **Hit dedupe.** One contact can arrive from prediction and from the server. Match the two events by hit ID so rapid valid hits still render.

## Game-feel hooks to add with the effect

- Hit flash: a `Highlight` on the target with `FillColor` white, `FillTransparency` 0, `DepthMode` Occluded, removed after about 0.06 s (2 to 4 frames).
- Hitstop: pause the attacker's and target's `AnimationTrack`s (`AdjustSpeed(0)`) for 0.04 to 0.08 s, then restore. Client-side only; the server never waits.
- Shake: a few frames of small random `Camera.CFrame` offsets on the hitting player's client, decaying to zero.
- Use the existing knockback event for timing. Keep the visual effect independent of gameplay physics.
- Sound on the impact frame, not on the swing start.
