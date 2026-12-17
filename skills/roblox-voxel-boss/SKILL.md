---
name: roblox-voxel-boss
description: Design original voxel creatures and bosses for Roblox. Use for sharp grid silhouettes, recessed glow, voxel eyes, greedy meshing, weighted limb chains and export checks. Includes Python helpers for sampling the shape.
---

# Build a voxel creature

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Pick the construction method from the silhouette. For armor plates or feathers that each need their own size, use individually dimensioned boxes. For an organic head or long curling arm, sample a continuous shape on one grid. Keep corners square. Save the unmerged design so changes to the silhouette remain easy.

## Make the shape

1. Choose a facing direction and one grid pitch. The [field helpers](scripts/voxel_common.py) use studs, negative Y forward and positive Z up. For an 80-stud creature, try a 1-stud pitch and compare against a coarser version at the actual gameplay distance.
2. Start from a side and front silhouette. Use ellipsoids for the body and eye bulges, boxes for plates, and tapered chains for appendages. Keep a label for the nearest body region, the segment, and the distance down each limb. These drive both coloring and rigging.
3. Combine fields before sampling. Cut into a solid volume for glowing seams. Light only cells that were interior before the cut and now touch it. Keep the walls dark. For the eye, stamp a ring, iris, slit pupil and a sloping lid onto forward-facing exposed cells. Leave the center of the iris unobstructed.
4. Preview in silhouette before texturing. Separate overlapping limbs. Use three close values of the main hue, a lighter underside and a few darker tips. Keep glow texels separate so the face stays readable without bloom.

## Try a field in Python

This example requires NumPy. Run it from the skill folder. It makes a rounded shell and cuts a stripe across the visible surface. The output is a pair of occupancy masks for a mesh generator. The helper does not export a finished model.

```python
from scripts.voxel_common import make_grid, recessed_glow, sd_ellipsoid, surface

origin, nx, ny, nz, cells = make_grid((-10, -10, -10), (10, 10, 10), 1)
shape = nx, ny, nz
body = sd_ellipsoid(cells, (0, 0, 0), (8, 6, 9)) <= 0
skin = surface(body.reshape(shape)).ravel()
cut = skin & (abs(cells[:, 2]) < 1) & (cells[:, 1] < -3)
solid, glow = recessed_glow(body, cut, shape)
assert glow.any() and not (glow & skin).any()
assert (solid & glow).sum() == glow.sum()
print(int(solid.sum()), "solid cells,", int(glow.sum()), "glowing")
```

## Mesh, rig and check

Discard hidden faces. For each axis and sign, scan a slice for adjacent exposed faces that can share one plane, bone assignment and material. Expand a rectangle across compatible cells and mark them consumed. Preserve color variation with a texture atlas and gutter pixels. Keep cuts and moving seams distinct. Measure triangle count on the exported mesh and compare against the target import budget.

Bind the torso to a root and give each long limb a chain following its centerline. Blend weights near a bend and keep rigid details on one bone. Delay motion toward the tip. Inspect a looping idle, the fastest turn and the widest reach at normal speed and frame by frame. A joint that looks solid at rest can open a hole halfway through a curl.

Save a working scene before export. Reimport the result and check scale, orientation, textures, bone names and two extreme poses. Report measured dimensions and triangle count, then show a face close-up and a gameplay-distance view. Distinguish a local preview from a Studio test.
