# Weapon animation

## The shape of a firing clip

```
Ready ──▸ Anticipation ──▸ IMPULSE ──▸ Recoil extreme ──▸ Secondary ──▸ Overshoot ──▸ Recovery ──▸ Settle
          1-2 frames        1-2 frames                     hand/arm                    the long tail
```

**The impulse must be violent and short.** One or two frames, no easing in. Everything after it
is the weapon and body absorbing that energy. A recoil animated as a smooth out-and-back lerp
reads as a prop being waved, which is the single most common reason a gun feels weak.

Rules of thumb at 30 fps:

| Beat | Frames | Notes |
| --- | --- | --- |
| Anticipation | 0–2 | omit entirely for a light, fast weapon |
| Impulse | 1–2 | no ease-in; this is where the force lives |
| Recoil extreme | 1 | the strongest silhouette in the clip |
| Recovery | 8–20 | eased, overlapping, never symmetric with the impulse |
| Settle | 2–4 | a small counter-move, not a dead stop |

Recovery should be roughly **4–8×** the impulse. If it is not, the weapon feels like a toy.

Author the *weapon and hands*. Leave **camera** kick to a runtime spring
(`reference/roblox-runtime.md`) — baking camera shake into the clip makes it un-tunable and
double-applies against the code that already does it.

## Reloads

1. **Find every contact pose first.** Where does the hand meet the magazine, the slide, the
   spear, the breech? Those poses are the animation; everything else is travel between them.
2. **IK the contacts** (`rbxanims_genik`) so hands stay locked while the weapon moves.
3. **Exaggerate.** In first person most of the body is off-screen, so a realistic-sized motion
   is nearly invisible. Push the travel further than looks right in the viewport.
4. **One coordinated performance.** The weapon is not a static prop the hands visit — it dips,
   tilts and recovers with them.
5. **Markers at the mechanical events**, not at pretty frames.

A reload that reads is usually: a decisive grab, a **hold** while the hand does the work, then a
fast return. The hold is what sells it — constant motion throughout reads as fidgeting.

### Muzzle-loading (the Harpoon Rifle pattern)

Beats: **Fetch** (hand leaves the forestock, drops out of frame) → **Present** (rises with the
spear, high and drawn back clear of the muzzle) → **Seat** (down onto the rail and shoved home —
the longest beat, and the one that must feel committed) → **Return** (hand back to the
forestock, spear left in the gun).

The shove wants a hard stop, not an ease-out: it ends against metal.

## Per-weapon personality

Distinct **shapes**, not one recoil with different magnitudes. If two weapons differ only by a
multiplier, players read them as the same gun.

| Weapon | Anticipation | Impulse | Travel | Recovery | Character |
| --- | --- | --- | --- | --- | --- |
| **Hunting** | small | medium | medium | medium | the baseline everything else is judged against |
| **Shotgun** | small dip | very hard | large, upward | strong, slow | a punch that moves the whole torso |
| **AR / Battle** | none | small | short | fast, incomplete | recoil stacks between shots; never fully settles |
| **Bullpup** | none | medium | **short** | quick | compact and handy; travel is what says "short weapon" |
| **Sniper** | pronounced settle before | extremely sharp | large back into shoulder | slow, deliberate | one committed shot; the recovery is a re-aim |
| **Heavy** | slow, visible wind-up | enormous | huge, whole-body | long follow-through | the weapon nearly wins |

Two dials do most of this work: **how long the impulse takes** and **how long the settle takes**.
Distance is third.

## First-person checks specific to weapons

- Judge at **gameplay FOV**. A recoil tuned at 40° is comic at 70°.
- Push and pull along the **view axis** — it reads far more strongly than lateral motion.
- Watch the near clip plane at the recoil extreme: that is where the stock enters the camera.
- The off hand is usually the more expressive one; the trigger hand is anchored.
- Check the **weapon tip** arc, not just the hands. It is the longest lever and exaggerates
  every error.
