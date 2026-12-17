---
name: roblox-blocky-rig
description: Build articulated Roblox creatures or props from Parts. Set Motor6D pivots, diagnose gaps and stretching, and check a rig on a temporary copy in Roblox Studio.
---

# Blocky Roblox models that actually articulate

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Building a voxel creature is easy. Building one whose joints rotate around the right
places, survive animation without tearing, and stay compatible with the game's existing
spawn/damage code is where the time goes. This skill is about the second part.

## The one idea that makes rigs work

A Motor6D positions its child by solving:

```
Part0.CFrame * C0 * Transform  ==  Part1.CFrame * C1
```

So if you build `C0` and `C1` from **the same world-space pivot point**, both sides
resolve to that point, and a rotation applied at `Transform` is provably a rotation
*about that point* — with zero separation, at any angle:

```lua
local pivotCF = CFrame.new(seamPosition)          -- where the two pieces actually meet
motor.C0 = motor.Part0.CFrame:Inverse() * pivotCF
motor.C1 = motor.Part1.CFrame:Inverse() * pivotCF
```

Almost every "my model tears apart when it animates" bug is this being skipped. The
default `C0`/`C1` of a freshly made Motor6D put the pivot at a part's **centre**, so a
head rotates about the middle of its own skull and swings out of the neck. Put the pivot
on the seam — neck, hip, shoulder, fin base — and the geometry holds automatically.

You do not need to eyeball this. `scripts/verify_rig.lua` measures the gap at every
joint and will print `0.0000` when the pivots are right.

## Structural rules

These exist because a model that violates them cannot be animated or repaired later.

- **Never Union, never ship the creature as a single MeshPart.** Both destroy the
  articulation you are about to build, irreversibly.
- **Anything that might move is its own Part, joined with `Motor6D`.**
- **Anything purely decorative gets a `WeldConstraint`** to the section it rides on
  (an eye to the head, a stripe to the flank). Welds cost nothing to animate and keep
  the joint list short enough to read.
- **Every model gets a `Root` Part and `Model.PrimaryPart = Root`.** Game code almost
  always drives `model.PrimaryPart`, so a named root that is not the PrimaryPart is a
  silent trap.
- **Root is the only non-massless part.** Cosmetics get `Massless = true` and
  `CanCollide = false`; leaving Root massless too gives the assembly no mass, which
  matters the moment anything unanchors it and hands it to physics.
- **Visual geometry and gameplay hitbox are different Parts.** Keep one transparent
  `Hitbox` sized for fair hit registration, and check what the existing code expects it
  to be called before naming it something new.

## Long segmented bodies: size the overlap before you build

A snake, eel or serpent bends at many joints at once, and the failure mode is a hole
opening at a seam. It is worth one line of arithmetic up front.

When a segment yaws by θ about its seam, its outer corner swings **away along the body
axis** by `halfWidth × sin(θ)`. That is the gap. So every segment must reach back into
the one ahead of it by at least that much:

```
overlap ≥ (widestSegmentWidth / 2) × sin(maxBendPerJoint)
```

For a 9.5-stud-wide body bending 35° per joint that is 2.72 studs, so a 3-stud overlap
covers it with margin. Taper the segments toward the tail and the margin grows exactly
where the curve is tightest.

Verify it by measuring the **real geometry**, not the joint. Pivot separation is always
zero by construction and proves nothing about holes. Take the four corners of the rear
segment's front face, express them in the front segment's frame, and check how far past
its back face they reach — negative means still tucked inside:

```lua
local exposure = aCF:PointToObjectSpace(corner).Z - (a.Size.Z / 2)   -- >0 is a hole
```

### Joint angles are the DERIVATIVE of heading

Posing a serpent, the instinct is to feed a sine into the joint angles. That makes every
bend add to the last, so the body scallops off in one direction and never crosses back —
a curve, not an S. Heading is the running sum of the angles, so to get a body that
recrosses its own centre line, make the **heading** the sine and take differences:

```lua
heading[i] = PEAK * math.sin(i * 2 * math.pi * WAVES / n)
angle[i]   = heading[i] - heading[i - 1]
```

For a travelling swim wave the direct sine is correct and this does not apply — the
phase offset between segments is what shapes it there. It only bites on a held pose.

## Naming

Pick a scheme and hold it across every creature in the set — animations, spawn code and
your own future self all index by name.

```
Root  Head  Jaw  Body01 Body02 Body03  Tail01 Tail02  Dorsal01  LeftFin  RightFin
```

Name each joint after **the part it drives**, so `HeadJoint` drives `Head`. The one
inherited exception is `RootJoint`, which by Roblox's own R6 convention connects the
root to the first body segment (`Root -> Body01`), not to anything called Root. Say so
out loud when you use it — it is the one name in the scheme that is not self-evident.

## Build order

| Step | Tool | Saves |
| --- | --- | --- |
| 1. Build with overlaps already in | `scripts/build_scaffold.lua` — use `seam()` | a whole retrofit pass |
| 2. Check proportions BEFORE screenshotting | `scripts/proportion_check.lua` | 1–3 rebuild passes |
| 3. Screenshot only once it passes | Edit mode, profile view | — |
| 4. Rig, then verify | `scripts/verify_rig.lua` | tearing found later |
| 5. Animate | `assets/BossAnimator.lua` — drop in, set attributes | writing an animator |
| 6. Audit before sign-off | `scripts/audit_rig.lua` | the ten-point review by hand |

`assets/BossAnimator.lua` is the finished generic animator: a spine of any length, jaws
single or split, chained or parallel dorsals, split tail lobes, whiskers, sculling
paddles and pectoral tuck. Creatures differ only by attributes (`Tempo`, `Amplitude`,
`BiteScale`, `BodyWaves`, `DorsalFoldScale`). Do not rebuild it channel by channel —
that is what the first seven builds did, and each addition meant surgery on a live script.

## Workflow

### 1. Look at the reference before laying anything out

If the user supplied art, read the image. Silhouette, colour zones and which pieces
overhang which are all much cheaper to get from the picture than from a correction
later. If there is no reference, ask for one — visual direction fixed after the build
costs several passes.

### 2. Learn what the place already expects

Before creating anything, find out where similar models live and what the code
requires of them by name. Grep for the existing template's part names in scripts:
a single `part.Name ~= "Hitbox"` somewhere in a death handler is enough to make a
differently-named hitbox break corpse physics in a way that takes an hour to trace.

Also settle the forward axis. Roblox's `CFrame.lookAt` points **−Z** along the look
direction, so anything driven by it wants its head at negative Z and tail at positive Z.
Check how the game moves its existing creatures rather than assuming.

### 3. Lay out in studs, then build in one script

Write the whole model as a table-driven Luau builder and run it through
`execute_luau`. `scripts/build_scaffold.lua` is the starting point — it has the
`part()` / `motor()` / `weld()` helpers with the pivot math already correct.

Build **directly into ServerStorage** (or wherever the finished model belongs).
ServerStorage runs no physics, so unanchored parts simply stay where you put them and
the stored asset is never in a temporary state. Building in Workspace means either
anchoring everything and unanchoring later, or watching it fall.

The scaffold creates `ServerStorage.RigExamples.MyCreature` and stops on a name collision. Choose a fresh name for later builds. Keep `MODEL_PATH` in the checks in sync with this choice. Work in an isolated test place. Review the scripts and the current place before running them.

### 4. Look at it

Clone into Workspace, anchor **only** the Root — the Motor6Ds and WeldConstraints hold
everything else rigid — and screenshot in **Edit mode**. Take a profile view; a
silhouette tells you more about whether a creature reads than a three-quarter view does.
Then delete the preview so the place stays clean.

Expect to iterate here. Markings and face detail in particular tend to look bold in the
build table and vanish under the game's lighting.

### 5. Verify the rig before animating

Run `scripts/verify_rig.lua` (set `MODEL_PATH` at the top). It drives each joint
one at a time on a throwaway clone using the exact formula the Animator uses, and
reports per joint:

| Column | What it proves |
| --- | --- |
| `GAP@joint` | the pivot resolves to one point from both sides — no tearing |
| `MAXGAP` | no *other* joint was disturbed |
| `MOVED` | the joint actually does something |
| `REACHED` | every part is still connected to Root, welds included |

It also moves and rotates Root to confirm the whole assembly follows it, then restores
neutral and reports the residual error. Anything above ~1e-4 studs is a real bug, not
float noise.

This runs in Edit mode with no physics, because it computes forward kinematics itself
rather than waiting for the engine to solve joints. That is what makes it fast enough to
run after every build.

### 6. Prove it with motion, in a clearly temporary place

For the scaffold, copy the model to a fresh Workspace folder named `_TEMP_RigTest_MyCreature`. Anchor only the root of the copy. Insert [the example animator](assets/BossAnimator.lua) as a Script inside the copy with RunContext set to Client. Run Play locally. Use `AutoCycle` on that copy to test the three swim states.

Use [the sampler](scripts/sample_motion.lua) on the client. Set its folder, model and chain names to the ones on the preview. The basic model has one tail section. The longer example below needs extra linked sections with matching joint names. Stop the test and remove only the temporary copy when finished.

For a swimming/slithering body, drive a **travelling wave**: amplitude grows toward the
tail and each segment lags the one ahead of it. The lag is the entire trick — with every
segment in phase the creature swings as one rigid plank, and it is only because the tail
is still finishing the last beat while the body has begun the next that the spine holds
an S.

```lua
{ joint = Body02Joint, amplitude = 6,  lag = 0.00 },
{ joint = Tail01Joint, amplitude = 15, lag = 0.65 },
{ joint = Tail02Joint, amplitude = 24, lag = 1.35 },
```

Mirrored limbs on opposite sides of the body take the **same** rotation to move in
opposition — as one fin rises the other drops. Negating one makes them flap in sync,
which is usually not what "alternating" meant.

### 7. Measure the motion, do not just watch it

Sample the live model and print each section's lateral offset from Root's centre line,
in Root's own frame. It is the difference between claiming an S-curve and showing one:

```
sample      Head   Body02   Tail01   Tail02    maxGap  rootMove
8           0.00    -0.04     0.21     2.24   0.00000    0.0000
10          0.00    -0.16    -0.29     0.91   0.00000    0.0000
12          0.00    -0.25    -0.75    -0.54   0.00002    0.0000
```

Signs disagreeing down the chain at one instant *is* the S-curve; a rigid swing would
have every column share a sign and scale together. Carry `maxGap` and Root drift in the
same table so one glance covers "it bends" and "it did not come apart".

### 8. Restore and report

Leave every joint at neutral, confirm the master asset is untouched, and tell the user
the exact temporary footprint so removal is one delete. Print the hierarchy and part
count — that is what they will check against next time.

## Reporting

Lead with the hierarchy and the part count, then the measurements, then anything you
could not verify. Be specific about what was tested rather than asserting it works:
a table of measured gaps is worth more than a paragraph of reassurance, and it is the
thing that makes the next creature quick to sign off.

## Gotchas

`references/gotchas.md` collects the traps that cost real time — `Motor6D.Transform`
not replicating, joints not existing yet on the client, magenta screenshots, the
Humanoid/AnimationController conflict, and the Edit-datamodel lockout during Play.
**Read it before writing any client-side rig code or trying to screenshot a playtest.**
Several of these fail silently or look like a broken model rather than a tooling
problem, which is exactly what makes them expensive.
