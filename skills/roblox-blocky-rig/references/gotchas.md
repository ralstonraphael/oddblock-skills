# Traps that cost real time

Every one of these was hit for real. What they have in common is that they fail
*silently* or present as a broken model rather than as a tooling problem, so the
natural reaction is to go rewrite correct geometry.

## Rigging and animation

### `Motor6D.Transform` does not replicate

Set it from a server Script and the joints move on the server while every client sees
a rigid model. Nothing errors.

Drive rig tests from the **client** — a `Script` with `RunContext = Enum.RunContext.Client`
works anywhere including Workspace, where a LocalScript would not run at all. Real
animations avoid this entirely by going through an `Animator`, which replicates as
animation state rather than as raw Transform.

### Joints have not replicated when the client's first frame runs

A Motor6D lives *inside* a Part, so the client receives the Model before its joints.
`model:GetDescendants()` on frame one finds the model present and empty, every joint
resolves to `nil`, and the animation silently does nothing.

`WaitForChild` on the model is not enough — it returns as soon as the model exists.

**But do not reach for a per-joint helper with its own timeout.** That is the obvious
fix and it is a trap: every joint the rig does NOT have costs a full timeout, and they
run in series. A generic animator naming 11 optional joints, dropped onto a boss missing
4 of them, sat **40 seconds** before connecting its render loop — looking completely
dead, with nothing in the output. The boss missing only one joint animated fine, which
made it look like a problem with that particular model rather than with the lookup.

Scan once for everything and stop when the joint count stops growing:

```lua
local J = {}
do
	local deadline = os.clock() + 5
	local lastCount = -1
	repeat
		local count = 0
		J = {}
		for _, d in ipairs(model:GetDescendants()) do
			if d:IsA("Motor6D") then J[d.Name] = d; count += 1 end
		end
		if count > 0 and count == lastCount then break end   -- replication settled
		lastCount = count
		task.wait(0.1)
	until os.clock() > deadline
end
```

That settles in about 0.2s however many optional joints are absent. If you want a
per-name warning, emit it after this scan — never as a timeout.

### StreamingEnabled deletes the rig out from under a cached joint list

The single most expensive miss so far. With `workspace.StreamingEnabled` on, a model
more than a few hundred studs from the player is removed from that client entirely --
parts, joints and all -- and restored when they come back. Any controller that scanned
for joints ONCE at startup then holds references into a rig the client no longer has,
and silently animates nothing. It presents exactly like a dead script: no error, no
warning, and it only affects the creatures that happen to be far away, so it looks like
a per-model problem rather than a systemic one.

Two things fix it, and do both:

```lua
-- 1. bind lazily and re-bind whenever a joint appears or disappears
model.DescendantAdded:Connect(function(d)
    if d:IsA("Motor6D") then self.dirty = true end
end)
model.DescendantRemoving:Connect(function(d)
    if d:IsA("Motor6D") then self.dirty = true end
end)
-- then, at the top of the per-frame step:
if self.dirty then self:rebind() end
if not self.jointCount or self.jointCount == 0 then return end
```

```lua
-- 2. a boss is a set piece, not scenery: keep the whole model on every client, and
--    never let it stream in as loose parts without their joints
model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
```

**Check `workspace.StreamingEnabled` before designing anything that caches instances.**

### Creatures swim level: cap the pitch

Steering straight at a target that is well above or below tips the heading toward
vertical, and a fish standing on its tail reads as a bug even when the maths is right.
Cap the vertical component of the heading -- twenty degrees changes depth convincingly
and never looks wrong:

```lua
if math.abs(heading.Y) > MAX_PITCH_SIN then
    local flat = Vector3.new(heading.X, 0, heading.Z).Unit
    local sign = (heading.Y >= 0) and 1 or -1
    heading = (flat * math.sqrt(1 - MAX_PITCH_SIN^2) + Vector3.new(0, sign * MAX_PITCH_SIN, 0)).Unit
end
```

### A Humanoid silently outranks AnimationController

If a model contains a `Humanoid`, Roblox routes animation through the **Humanoid's**
Animator and ignores an `AnimationController` entirely. A model carrying both, with the
Animator parented under the AnimationController, will not animate.

Pick one. For a non-character NPC, `AnimationController > Animator` and no Humanoid is
right — but check whether the game's code expects a Humanoid for anything else first
(death handling, health, ragdoll) before removing one.

Worth checking on the existing template too: a rig with a Humanoid *and* an
AnimationController and an Animator under **neither** is not animated at all, whatever
its joint count implies.

### Upper and lower fins fold on OPPOSITE signs

A dorsal fin points +Y and an anal fin points -Y, so the same pitch rotation sweeps
them in opposite directions. Folding both "backward" needs opposite signs:

```lua
Dorsal01Joint   = CFrame.Angles(math.rad( 38), 0, 0)   -- upper: POSITIVE sweeps back
LowerFin01Joint = CFrame.Angles(math.rad(-36), 0, 0)   -- lower: NEGATIVE sweeps back
```

Feed both the same sign and one fin folds back while the other swings forward into the
throat. It looks like a rigging error but the rig is fine -- verify_rig reports gap 0.0000
either way, because the pivot is still correct. Measure `dZ` on the fin TIP and check the
sign is what you meant; that is the only thing that catches it.

### Mirrored parts almost always need mirrored signs

This keeps coming back in different costumes, and it is the same fact each time: two
parts that point opposite ways respond to a shared rotation by moving in opposite
directions. So whether you want them to move TOGETHER or APART decides the sign, and
the answer flips depending on which you want:

| Pair | Want | Signs |
| --- | --- | --- |
| upper + lower fins folding back | same direction | opposite |
| dorsal + anal paddles sculling | same direction | opposite |
| split tail lobes flaring | apart | opposite |
| pectorals tucking toward the tail | same direction | opposite |
| pectorals rowing (one forward, one back) | apart | same |

The rig is correct either way and every gap still measures zero, so nothing errors —
only the direction is wrong. The check is always the same: measure the two parts'
displacement along the axis you care about and compare the signs.

### Auditing seams: test the axis the joint actually animates on

A naive gap detector that rotates every joint on all three axes and measures overshoot
on any axis produces confident nonsense. Two failures, both of which I shipped into a
report before catching them:

- **Wrong axis.** A caudal fin pitching, or a spine segment rolling, are motions the rig
  never performs. Testing them flagged +3.33 studs on seams that measure -1.28 under the
  yaw they actually use.
- **Wrong quantity.** Measuring how far the child pokes outside the parent's box on ANY
  axis counts a segment simply being longer than its parent as a "gap".

The seam has one axis: the direction from the child's centre toward the pivot. Rotate on
the axes the animator drives, and measure only how far the child's face on that side
slides past the parent's corresponding face.

And separate the two kinds of joint before reporting: a **structural seam** (body chain,
fin root) must stay continuous, while an **appendage** (jaw, pectoral, whisker) is
supposed to swing clear of the body — a growing "gap" there IS the animation.

### Hiding an overlap: extend whichever part is SMALLER

To give a seam overlap without changing the silhouette, extend the part with the smaller
cross-section into the larger one, whichever side of the joint that happens to be. Where
a head is wider than the body behind it, extend the BODY forward into the head, not the
head backward. Where neither part is smaller in every dimension — a tall caudal blade on
a narrow peduncle — no invisible extension exists, and the honest answer is to accept a
sub-stud residual or add a stepped root part.

### Measure poses in the MODEL's frame, not world space

Comparing two poses built at different world heights by their absolute Y is meaningless,
and it produced a nonsense "-10% height shed" on a sail that had actually folded 57%.
Subtract the Root's position first. Related: measuring a rotated panel's height by the
max of its eight corners includes its own DEPTH standing up, which understates a fold.
Measure the feature you actually mean — the centre of the top edge for a sail tip.

### A fin that stands UP sways on ROLL, not yaw

A dorsal or anal fin extends along Y. Yaw it and it spins about its own long axis and
the tip barely moves — the joint looks broken when it is fine. Roll (about Z) is what
sweeps a standing fin side to side. Sideways-sticking fins (pectorals) are the opposite
case and take roll for flap, yaw for row.

### Paired paddles: same sign scissors, opposite sign propels

A sunfish sculls with its dorsal and anal fins. Because they point opposite ways, the
SAME joint sign moves the tips apart — the fish scissors and pushes water both ways at
once. OPPOSITE joint signs move both tips the same way, which is the thrust stroke.
Measured at 26 degrees: same sign gave tips at -11.40 / +11.40, opposite sign gave
-11.40 / -11.40 for a combined 22.8 stud sweep in one direction.

Check it by measuring whether both tips sit on the SAME side of the body's centre line
across a run of frames — 100% same-side is the propulsive pattern, ~50% is a scissor.

### Split tail lobes go in PARALLEL, unlike fin stages

The opposite of the rule below, and both are about what the pieces are meant to do.
`TailUpper` and `TailLower` each hang off `Tail01` directly. Chained, the lower lobe
inherits the upper's rotation and a flare scissors the whole tail to one side instead of
spreading it. Verified: at ±26 degrees the tips move +4.80 and -4.80 studs with `Tail01`
unmoved — perfectly symmetric only because the lobes share a root.

They also flare on OPPOSITE signs, for the same reason upper and lower fins fold on
opposite signs.

### Chain a multi-stage fin off its own base, not off the body

For a fin that folds in stages, parent stage 02 to stage 01 (`Dorsal01 -> Dorsal02`)
rather than both to the body. Chained, rotating the base sweeps the whole sail and the
outer joint adds its own fold on top -- which is what "folds progressively" means.
Parented in parallel to the body, the two halves rotate independently about different
pivots and visibly separate at the seam.

### Default C0/C1 pivot at part centres

Covered in SKILL.md, but restating because it is the single most common cause of a
torn rig: build both `C0` and `C1` from one shared world-space seam point. Verify with
`scripts/verify_rig.lua` rather than by eye — a 2-stud gap at 20 degrees is easy to miss
in a screenshot and obvious in the table.

### Making every part massless

Tempting, since cosmetics should be `Massless = true`. But if *every* part in the
assembly is massless the assembly has no mass, which matters the moment anything
unanchors it and hands it to physics. Leave the Root non-massless.

### `PivotTo` silently leaves parts behind on a part-built model

Hit while previewing a model whose sections were built but **not yet jointed**. A model
with no Motor6Ds is not one assembly, it is N loose assemblies, and `Model:PivotTo` moved
some and not others — the clone's bounding box came back 824 studs tall while the source
measured 31.8. Nothing errored, and the screenshot just looked wrong in a way that reads
as bad geometry.

This bites hardest in exactly the situation you want a preview: geometry finished, rigging
not started. Anchor first, then translate every part explicitly:

```lua
for _, d in ipairs(clone:GetDescendants()) do
	if d:IsA("BasePart") then
		d.Anchored = true
		d.CFrame = d.CFrame + offset
	end
end
```

Once the rig exists, `PivotTo` with only the Root anchored is fine again. When a preview
looks wrong, measure the clone's bounding box against the source before touching the
build table — that one check separates "my geometry is wrong" from "my preview is wrong".

## Studio tooling

### Missing or magenta playtest captures

Use a Studio capture or a local window screenshot. On macOS, the window must be on the current desktop for window capture. If the picture still fails, [measure the motion](../scripts/sample_motion.lua) on the client and report which visual checks remain.

### The game's camera code fights a scripted camera

In a place with a first-person viewmodel, setting `Camera.CFrame` once is immediately
overwritten. Re-assert it after the game's own camera update and hide the viewmodel:

```lua
RunService:BindToRenderStep("_RigShot", Enum.RenderPriority.Camera.Value + 200, function()
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = shot
	-- LocalTransparencyModifier = 1 on viewmodel and character parts
end)
```

### The Edit datamodel is unavailable during Play

Every script edit costs a stop/start cycle, so **batch source changes**. Getting a rig
test script right in one edit rather than three saves real minutes.

Instance tweaks are different: iterate live in the Client datamodel, which is instant,
then persist once at the end.

## Place hygiene

- **Build into ServerStorage, not Workspace.** No physics there, so unanchored parts stay
  put and the stored asset is never mid-build.
- **Preview by cloning to Workspace and anchoring only the Root.** The Motor6Ds and welds
  hold the rest rigid. Delete the preview afterwards.
- **Name temporary things so nobody has to ask.** One folder, `_TEMP_...`, with a header
  comment naming the folder to delete.
