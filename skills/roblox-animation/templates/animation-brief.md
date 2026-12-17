# Animation brief — <name>

Fill before opening Blender. Where something is missing but not critical, **choose a sensible
default, write it down, and continue** — do not stall on questions that do not change the work.

## What

| | |
| --- | --- |
| Clip name | `Speargun_Fire_v001` |
| Rig | R6 / R15 / custom — which, and where the master lives |
| View | first person / third person / both |
| Type | one-shot / loop |
| Duration | seconds (and the frame count at the chosen fps) |
| fps | 30 unless there is a reason (Blender defaults to 24 here — set it) |
| Gameplay FOV | for first person; judge at this, not the default lens |
| Weapon / prop | model, and where the hands contact it |
| Priority | Core / Idle / Movement / Action / Action2-4 |

## Personality

One line. Heavy · snappy · cartoony · realistic · frantic · relaxed · deliberate · desperate.

Then the two numbers that carry it: **impulse frames** and **settle frames**.

## Beats

Name them and give each a frame. This is the animation; the rest is inbetweens.

| Beat | Frame | What reads |
| --- | --- | --- |
| Ready | | |
| Anticipation | | |
| Action | | |
| Impact | | |
| Overshoot | | |
| Recovery | | |
| Settle | | |

**Strongest silhouette:** which frame, and what makes it readable in solid black.

## Contacts

Which hand touches what, and over which frames it must not slip.

| Contact | Frames | IK? |
| --- | --- | --- |
| | | |

## Markers

| Marker | Frame | Gameplay reaction |
| --- | --- | --- |
| | | |

Standard names: `Fire` `SpearReleased` `ReloadStart` `SpearRemoved` `SpearInserted`
`ReloadComplete` `Footstep` `Splash` `Impact`

## Runtime split

What this clip does **not** do, because code does it: camera kick · idle sway · aim offset ·
walk bob · look direction.

## Loops only

- First and last pose identical? (or Cyclic modifier doing it)
- Velocities match across the seam, not just positions?
- Any visible pause at the seam?

## Defaults chosen

Anything assumed rather than specified, so the user can correct it in one read.
