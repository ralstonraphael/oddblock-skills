# Principles, as they actually apply to Roblox

The classical principles, filtered for a blocky low-poly rig seen mostly in first person on a
phone. Several of them invert here.

## Pose-to-pose, always

Straight-ahead animation produces mush on a rig with this few controls. Block the storytelling
poses on **constant** interpolation, scrub, and fix the poses before a single curve is smoothed.

The test: pause on any major pose. Can you name the action from the silhouette alone, with the
model in solid black? If not, the pose is wrong and polish will not rescue it.

## Timing vs spacing — the distinction that fixes "floaty"

- **Timing** is *when* something happens: how many frames the action occupies.
- **Spacing** is *how the velocity is distributed* across those frames.

Floaty motion is almost always a spacing fault, not a timing one. The action lasts the right
length but the frames are evenly distributed, so nothing accelerates. The fix is to crowd frames
at the slow ends and leave a near-empty gap through the fast middle — not to shorten the action.

A recoil that travels its full distance in 2 frames and recovers over 14 reads as force. The
same recoil spread evenly over 16 frames reads as a lift being lowered.

## Anticipation

Prepare the eye before anything large. A wind-up in the opposite direction of the main action
buys readability cheaply. On a 30 fps clip, 2–4 frames is usually enough; more starts to look
like hesitation.

Exception: an impulse the character does not control (recoil, an impact landing on them) has
**no anticipation** — that is what makes it read as something happening *to* them.

## Impact and the asymmetry rule

**Fast in, slow out.** Impulse and recovery must not share a duration. If a recoil takes as long
to punch as to settle, it reads as mechanical. Aim for recovery ≈ 4–8× the impulse.

## Arcs

Hands, heads, weapons and hips travel on arcs. Straight-line translation is the single most
common tell of a computer-generated pose sequence. Check by tracking one control's path across
the action; if it is a polyline, add a breakdown that bows it.

## Overlap and follow-through

Nothing in a body starts or stops simultaneously. Offset the start of each part by 1–3 frames
down the chain (hips → torso → shoulder → hand → weapon tip → accessories), and offset the
settle by more. **If every curve ends on the same frame, the animation is dead** — this is the
fastest thing to check in the Graph Editor and the fastest to fix.

## Overshoot and settle

Heavy or energetic motion passes its target and comes back. Light or precise motion does not.
Overshoot applied uniformly is as wrong as none: it makes everything feel rubbery.

Delete *accidental* overshoot (Blender's auto-clamped curves inventing a bounce on a hold), add
*intentional* overshoot where inertia demands it.

## Asymmetry

Mirrored poses read as dead. Break symmetry in at least one of: hand height, elbow flare,
shoulder rotation, head tilt, timing offset between limbs.

## Contrast

Alternate stillness with movement. A hold before an action makes the action read faster than any
amount of extra speed. A clip with constant motion everywhere reads as noise.

## Readability beats realism — the Roblox inversion

The rig is blocky, low-poly, and often seen at phone size. Subtle, anatomically-correct
adjustments are invisible. **Rotations must be larger than feels right in the viewport**, and
silhouette changes must be bold.

This is doubly true for R6, which has no elbows or knees — everything is shoulder and hip
rotation, so the whole performance rides on four joints and the torso.

## Contact

Anything a hand is holding must not slip. The eye catches a 2-stud hand slide instantly even
when it misses a badly-timed recoil. Use IK for grips (`rbxanims_genik`) and verify from at
least two angles, because a hand can look locked from the gameplay camera and be floating from
the side.

## First-person specifics

- Judge at **gameplay FOV**, not the default 50mm cinematic lens. A clip tuned at 40° will feel
  wildly exaggerated at 70°.
- The camera is roughly at the character's eyes: most of the body is out of frame. The
  performance lives in the hands, the weapon, and the near arm.
- Motion toward and away from the camera reads far more strongly than lateral motion. Push and
  pull along the view axis for weight.
- Never let anything cross the near clip plane. Check the closest approach of every part.
