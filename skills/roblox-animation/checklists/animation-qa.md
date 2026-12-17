# Animation QA gate

Not finished until this passes. A failure here means **iterate**, not ship with a caveat.

Answer from something you actually looked at. "It should read fine" is not an answer.

## Silhouette

- [ ] Each major pose readable in solid black, without motion
- [ ] The action is nameable from the strongest pose alone
- [ ] Poses are asymmetric (not mirrored limbs, not level shoulders)

## Timing and spacing

- [ ] Timing is *interesting* — not uniformly smooth
- [ ] Impulse is fast and hard: 1–2 frames, no ease-in
- [ ] Recovery is clearly slower than impulse (aim 4–8×)
- [ ] There is at least one **hold**; the clip is not in constant motion
- [ ] Floatiness, if present, was fixed by re-spacing — not by shortening

## Arcs and overlap

- [ ] Hand and weapon paths are arcs, not polylines
- [ ] Body parts start at different frames down the chain
- [ ] **Not everything settles on the same frame** (check the Graph Editor)
- [ ] Follow-through exists where the mass warrants it
- [ ] Overshoot is intentional; auto-clamped accidents removed

## Contact

- [ ] Hands do not slip on the weapon unless deliberate
- [ ] Verified from **two or more angles**, not just the gameplay camera
- [ ] IK used for grips; no floating hands at any frame

## First person

- [ ] Previewed at **gameplay FOV**, not the default lens
- [ ] Nothing crosses the near clip plane (check the recoil extreme)
- [ ] Reads at phone size, not just full screen
- [ ] Weapon tip arc is clean

## Loops

- [ ] No visible seam
- [ ] Velocities match across the seam, not only positions
- [ ] No pause at the loop point

## Hygiene

- [ ] No unnecessary keyframes; no all-zero curves
- [ ] Nothing pops unintentionally
- [ ] fps set deliberately (not the 24 default)
- [ ] Master rig untouched; work is in a versioned file

## Export and Studio

- [ ] Correct rig, correct character
- [ ] No flipped axes
- [ ] No scale change
- [ ] Duration matches Blender
- [ ] Loop flag correct
- [ ] Priority correct
- [ ] Blends cleanly into and out of neighbours
- [ ] Markers present, on the mechanical frames, and firing
- [ ] **The exported Roblox version matches what Blender showed**

## Honesty

- [ ] Every "looks right" claim is backed by a preview or a measurement
- [ ] Anything unverified is named as unverified in the report
