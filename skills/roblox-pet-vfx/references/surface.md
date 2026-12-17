# Lighting a moving feature

## Choose an area of moving skin

Pick a patch that matches the material. Check front and side views. Coordinates below are fractions of the full part size in local space. A wide body may include the wings in its collision hull. Sampling far outside such a part often returns the same extreme point for a dozen queries. Use several near-surface queries at different heights and depths. Check the spread after projection.

```luau
local function pin(p: BasePart, q: Vector3): Attachment
    local cf = p.CFrame
    local hit = p:GetClosestPointOnSurface(cf:PointToWorldSpace(p.Size*q))
    local a = Instance.new("Attachment")
    a.Position = cf:PointToObjectSpace(hit)
    a.Parent = p
    return a
end

-- Example for one flank. Refit the coordinates to the actual pose and axes.
local function flank(p: BasePart, emitter: ParticleEmitter, side: number)
    local samples = {}
    for _,q in {Vector3.new(.15,.46,.15), Vector3.new(.38,.12,.28),
                Vector3.new(.26,.26,-.10), Vector3.new(.34,.16,-.34)} do
        local a = pin(p, q*Vector3.new(side,1,1))
        local ok = true
        for _,v in samples do
            if (v-a.Position).Magnitude < p.Size.Magnitude*.025 then ok=false end
        end
        if ok then table.insert(samples,a.Position) end
        a:Destroy()
    end
    assert(#samples >= 3, "Inspect and refit this patch")
    local origin = Instance.new("Attachment")
    origin.Parent = p
    origin.Position = samples[1]
    emitter.Enabled = false
    emitter.LockedToPart = false
    emitter.Speed = NumberRange.new(.4, .9)
    emitter.Lifetime = NumberRange.new(.8, 1.4)
    emitter.Parent = origin
    local rng = Random.new()
    local due, last = rng:NextNumber(0,.55), 0
    local function update(age: number)
        if age < due then return end
        local i = rng:NextInteger(1,#samples)
        if i == last then i=i%#samples+1 end
        last = i
        origin.Position = samples[i]
        emitter:Emit(1)
        due = age + rng:NextNumber(.17,.93)
    end
    return origin, update
end
```

Call update with elapsed seconds from the existing client loop. Remove the callback and destroy the returned attachment at teardown. Use a fresh emitter for each independent region. Released particles remain free when the origin moves. Vary velocity and gravity to suit the material and scale. Check during a fast pose change. For a deforming mesh use bone-local positions or authored UV masks. A rigid part attachment only follows its parent transform.

## Give the feature its own light

Preserve an existing SurfaceAppearance with a dedicated emissive mask. When painting a new mask in the original UV layout, use black on the face and shaft, gray on the transition and white on the tips. Preview with the diffuse texture visible. For merged meshes, prefer a dedicated mask. With no source UVs, an existing color map can double as a luminance mask on a selected part. That approximation will also light pale patches. Reduce the effect on large areas and draw the exact accent with the stroke.

Prepare any changed texture maps on cloned appearances in Studio Edit with permission to assign asset properties. Keep runtime work to cloning prepared surfaces and changing accessible scalar/color properties. For each part save the original instance, parent, color, EmissiveStrength and EmissiveTint. Preserve variant colors. When temporarily swapping a surface, keep the original alive. Restore it on unbind and only destroy the replacement you created.

Set tint and strength once when binding the visual. Keep original values for restoration. Let rarity affect the static tint, local contrast or a subtle secondary particle. A narrow, tapered beam works for an existing stripe, vein or ridge. Keep its width and brightness steady. Select the material and source independently.

For a lasting attached texture, choose a lifetime of roughly 5–10 seconds per site. Hold the size fixed. Fade from transparent to the target opacity in the first 6.5% and back out over the last 6.5%. Renew the texture at 93.5% of its life so the fades overlap. Choose independent lifetimes and start times per site. Synchronize only the two sheets that make up one drawing. Inspect the overlap at normal speed. Avoid rhythmic starts in the source artwork itself.

## Draw and play the two layers

Run the Python generator from an empty directory. It expects the PhotoCraft automation CLI as `photocraft-cli` on PATH. It produces LivingTips.pcraft, the original layer exports and a clean upload directory. Each PNG is 512 × 512. Cells are 128 × 128, read row by row. The point of attachment stays at pixel 64,64 within each cell. The two plant motifs share an inner glint. Vary the outer drawing for new species.

| Shape | A useful starting point |
| --- | --- |
| Rime | Crystals spreading from a horn |
| Petals | Blossoms unfolding at feather tips |
| Plume | Feathers fanning from a tail |
| Sprout | Leaves opening along an ear |
| Volt | Forks on antlers |
| Surf | Water curling over a dorsal ridge |
| Moon | Crescents on a moth wing |
| Sun | Rays on a crest |

Use texture assets the experience can load. Preload on the client and check the status for every asset. Bind paired sheets to a separate, fixed attachment. Use Grid4x4, Loop, a shared frame rate per pair chosen from 10–18 fps, FlipbookStartRandom false, Rate 0, Speed 0, LockedToPart true and identical rotation, lifetime and size curves. Emit one of each together. Tint the wide layer a saturated hue and the thin layer near white. Keep the size steady. Give small features less visual weight. Use an independent unlocked emitter for drifting particles. Check a full cycle in slow motion for seams or clipped cells.

## Test a roster

1. Exercise the real client binder on temporary clones at close range in small groups. Wait for the binding event or poll for its result with a bounded timeout. Record ID, rarity, intended feature, actual parent, material, number of strokes, particles and missing textures. Flag any generic fallback. Confirm every rarity includes its intended effect, even when Common only has a quiet mist.
2. Exercise far, carried and reduced detail modes separately. Drop secondary strokes first. Recheck the active cap around a crowded plot. Test changing the rank, scale and appearance while active.
3. Remove the clones from the watched collection. Verify the original surface identities and values, no surviving temporary attachments and no active events. Repeat twice to catch stacking.
4. Sample the material strength over time and verify each skin emitter uses multiple distinct local points. Test several copies side by side for at least twelve seconds. Shoot fixed-camera comparisons on real terrain. Check frame-by-frame for a visible connection at the exact instant a particle leaves the animal. A passing count cannot prove that a pin touches the visible mesh.
