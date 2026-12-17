---
name: roblox-stud-ui
description: Design chunky stud-pattern Roblox menus, shops and HUDs in Figma or a layered editor. Use for reusable buttons, touch layouts, transparent exports and 9-slice handoff to Studio.
---

# Design a studded interface

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Start with one button and the smallest viewport it must survive. Ask what changes in play before deciding which layers to bake. A currency count, price, player name or translated action belongs in a live text layer.

## Build a reusable control

1. List each control and its job. Give the primary action a clear size or color advantage. Reserve one treatment for disabled items. Include a focus state that remains visible without color.
2. Build the base from bottom to top. Put a dark outline under a colored lower lip. Add a brighter face with an inner highlight. Clip the shine and stud pattern to that face, then put the icon and label above them. Keep a separate editable master.
3. Create a small repeat tile with a raised square, a lighter top edge and a darker bottom edge, or use a texture you have permission to use. Keep its on-screen spacing constant between adjacent controls. For example, a 128 px tile with two studs per side shown at 40% spaces the centers 25.6 px apart. Lower the opacity if the pattern interferes with a label.
4. On press, move the face, art and type together toward the lip. The outline should still enclose the button. Check normal, pressed, disabled and focused states over a bright play scene and a dark one.
5. Compare against your approved sketch. Match the crop and framing, then inspect silhouette, relative label size, spacing, lip depth and edge seams. The [comparison helper](scripts/side_by_side.py) needs Python and Pillow.

```sh
python3 scripts/side_by_side.py comparison.jpg --a sketch.png --a-label Sketch --b button.png --b-label Button
```

This layering workflow draws on [Kek and Hammody’s GUI tutorial](https://www.youtube.com/watch?v=gnIKtS3nUqo). Bring your own art, type and layout.

## Fit a phone

Try 844 × 390 landscape as one example. A 1080 px tall layout scaled uniformly to that height reduces a 64 px control to 23 px. Anchor the header, side stack and balance separately. Move secondary actions into a menu before shrinking the main action. Aim for at least 44 × 44 screen pixels of touch area with clear gaps and room for system controls. Test actual hit areas, long labels, safe insets and the open shop, including any overlays. For a small price label, consider making the whole card tappable.

## Export and verify

Hide changing text, currency icons and swappable item art. Keep the lip, stroke and clipped surface decoration in the shape export. Export transparent PNGs. If a flat export loses translucent edges, export the same crop twice against solid black and solid white. Recover the approximate alpha using [alpha_from_bw.py](scripts/alpha_from_bw.py) with Python, NumPy and Pillow.

```sh
python3 scripts/alpha_from_bw.py black.png white.png shape.png --trim
```

Record the trim offset. For a resizable shape, measure the fixed borders through the corner radius and include the bottom lip. On a 240 × 80 PNG with 12 px left and right, 10 px top and 16 px bottom, the slice starts at (12, 10) and ends at (228, 64). A stretched middle also stretches its studs. For wide size changes, tile the surface separately or export a second aspect ratio.

Preview a short and a long label in Studio when available. Verify the clickable bounds, clipping and 9-slice corners at the actual rendered size. Hand off the editable master, shape PNGs, slice coordinates and tested sizes. Keep uploads and sharing separate from the design pass.
