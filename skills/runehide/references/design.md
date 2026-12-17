# Runehide art direction

Start with [Cinderwing and six of its pixel tiles](anatomy.jpg). Keep the angular planes, expressive eyes and stepped color changes. Give each creature its own stance and anatomy.

## 1. Draw the outline in words

Look at [ten silhouettes beside their renders](silhouettes.jpg) and [eight working body plans](outlines.jpg). Describe the new species in a sentence without naming a color. For example, “A low hunter carries three tails that flare like a fan.” Decide which feet take its weight, what leads when it moves, and where the outline needs empty space.

- Block out the skull, rib cage, hips and load-bearing limbs. Turn the head slightly toward the viewer. Offset paired feet so the far toes show.
- Build one identifying shape at full size. Check the gap inside a hooked tail, the forks between antlers, or the break between the crown and a wing.
- Run a preview with `--views` and inspect the flat 96 px `outline.png`. If two species look interchangeable, change their stance, proportions or outer profile first.

## 2. Make the gaze survive a small screen

Use the shared skull for a dragon-like gaze. For a calmer expression, try [the snail’s round pupils](../recipes/snail.py) or [the ray’s inset eyes](../recipes/ray.py). Do the cheeks need a muzzle, a pair of mouth lobes, or an exposed beak? Decide before placing the eyes.

The shared skull in [parts.py](../scripts/parts.py) gives these starting measurements in local Blender units. Scale them together when changing head size.

| Feature | Starting geometry | Visual check |
| --- | --- | --- |
| Skull | 2.28 wide and 1.43 high before attachments | The broad cheek planes turn toward the viewer. |
| Eye | Center near X ±0.80, Y −0.61, Z 0.01. Nominal plate 0.94 × 0.78 | Both eyes show in front view. Keep the slit, warm or cool iris and square catchlight distinct. |
| Brow | Rise from Z 0.25 near the nose to 0.53 at the temple | Slide the ridge above the iris. Lowering the inner end adds intensity. |
| Muzzle | Try 62% of the base width for a stag, 86% for a lion | A thin dark line separates the muzzle and chin. Preserve the inner eye corners. |

A bird can take a shorter, hooked upper bill and rounder skull. A broad-faced animal needs room for its nose. Move the sockets with the cheek planes when the skull changes. Check the profile for detached brows.

## 3. Decide what earns geometry

**Model the outer contour.** Taper horns, vanes and claws through two or more changes of direction or width. Bury roots inside the supporting surface. Overlap feathers in rows, stagger the tips and give the bottom row a darker edge. Leave clearance around a joint in its bent pose.

**Paint internal detail.** Use [the tile sheet](tiles.png) to choose surfaces. Repeat scales across a flank, crop a quiet patch for a narrow bevel, and map an entire eye or shield to a single broad face. Split a long segment if square pixels stretch into stripes. Inspect UV orientation on both sides of the head.

| Color role | Cinderwing example | Placement |
| --- | --- | --- |
| Recess | `#102039` | Eye rim, jaw line, under overlapping parts |
| Main ramp | `#155068` → `#12928C` → `#3CC5A5` | Lower planes, body, upper ridges |
| Accent | `#F55D27` → `#F8A52F` | Wing markings and small repeated motifs |
| Light | `#FFFADD` | Iris glint and select tips |

Choose new hues by role. Keep the strongest local contrast at the eye. Repeat a forehead emblem at smaller scale on a shoulder or wrist. Leave adjacent surfaces quiet enough to frame it.

## 4. Compare a fixed view

Study [three actual revisions](revisions.jpg). The stag needed fewer plates, the griffin needed a change of angle, and the wolf needed new tail paths. Match camera, scale and light across passes so the effect of each edit is visible.

Start with an orthographic view from `(0.8, −1, 0.4)` relative to the subject, a warm high key, cool fill and a matte surface. Check the silhouette and eyes at thumbnail size. Then inspect the front, profile, rear and a bent pose at full size. Record the defect, the affected part and the result of the next render.
