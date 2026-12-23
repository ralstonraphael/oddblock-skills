# Shapes and paint

![Left: a random crop of a small tile on every face. Right: one continuous texture per body part.](paint-before-after.jpg)

On the left every face samples a random piece of a tile, which looks like plaid. On the right each body part is unrolled in one piece and painted as a whole, so scales run on across the faces. Beastforge works like the right side.

## Axes

-Y is forward, +X is the creature's left, +Z is up. One unit is one stud. Build the left side and call `mirror(end())` for the right.

## Shapes

Call `begin(name, bone)`, add shapes, then `end()`. Closed shapes only. Let parts overlap a little instead of touching.

| Function | Use it for |
| --- | --- |
| `shell(rings, mat, caps, seam)` | Any body part made of rings. `gores=8` for domes, which look streaky in one piece |
| `tube(path, radii, profile)` | Rings along a path: necks, tails, bodies |
| `stack(levels, profile)` | Horizontal slices, bottom to top: legs, shells, torsos |
| `spike(path, radii, mat)` and `horn(points, radius, mat)` | Claws, teeth, brows, curved horns |
| `crystal(origin, direction, length, radius, mat)` | Spines and crystals |
| `sheet(grid, mat)` | Wings, hoods and curved panels with thickness |
| `lens`, `blade`, `jag` | Feathers, blades and serrated plates |
| `plate(centre, right, up, shape, depth, mat, rim)` | Armour |
| `eye(centre, normal, width, height, tilt)` | Eye plate in its socket |
| `legs(...)` and `leg(...)` | Complete insect legs with bones |

### Recipe settings

| Name | Meaning |
| --- | --- |
| `NAME`, `D`, `SIZE` | File name, texels per stud, texture width and height |
| `BONES` | `name=(start, end, parent)`. One bone should be called `head`: eyes attach to it and `faces.png` looks at it |
| `IKS` | Leg control rows, returned by `legs(...)`. Leave it out without insect legs |
| `MATS` | One material for every name used in `build` |
| `GLOW`, `BUDGET` | Glow strength (1.6) and triangle limit for each form (6500) |

While you block shapes, use `simple('rock', 3)` for every material.

### Insect and crab legs

```python
LEGS = [((2.4, -.2, 1.8), (4.5, -.3, 3.0), (6.0, -.5, 0))]        # hip, knee, foot on the left side
IKS = legs(BONES, LEGS)                                           # once, at the top of the recipe

for i, (hip, bend, sole) in enumerate(LEGS):                      # inside build(k)
    leg(i + 1, hip, bend, sole, r=.4, mats=('leg', 'joint', 'thorn'), foot='blade')
```

`foot=` names the material of the last segment. `leg` calls `begin`, `mirror` and `end` itself. The thorn size `th` and `knee` can grow between forms, but cannot switch between zero and a value, because that adds points.

### One big limb

A crab claw or a giant fist on one side: build it without `mirror()`. `begin(name, bone, matrix)` places the whole part with a matrix, so you can build the claw upright around zero and scale it for each form. Bones do not grow. Scale from the wrist and place the finger hinge for the Medium size, then bend the hinge in Blender on all three forms. The checks do not measure that gap. [Frostclaw](../recipes/frostclaw.py) shows it.

`squircle(12, 2.4)` is a rounded box with 12 points and `oval(8)` an ellipse. `chain(bones, points)` blends weights along a limb.

## Colour ramps

A ramp is six to ten hex colours from dark to light. Shift the hue as it gets lighter: purple shadows and yellow lights look richer than one hue made darker. Add your own with `RAMP['coral'] = hexes('...')`.

A material is a function that receives `q` and returns colours, or colours and glow:

- `q['a']` runs from -1 to 1 around the part and `q['t']` from 0 to 1 along it
- `q['px']` and `q['py']` count texels across and along the part, for pixel patterns
- `q['x']`, `q['y']`, `q['z']` is the place on the body. Use it for patterns that cross several parts.
- `q['shade']` is baked occlusion plus light from above. Add it to nearly everything.
- `q['edge']` marks hard edges, for a lit rim
- `q['pos']`, `q['n']` and `q['c']` are the 3D place, the surface direction and the number of the piece

```python
def m_back(q):
    s, n = scales(q['px'], q['py'], 8, 5)
    stripe = np.sin(q['y'] * 2.2) > .55
    return step('moss', 4 + q['shade'] + .7 * s - 1.5 * stripe, q)
```

Ready-made: `simple`, `furry`, `horned` (growth rings, optional glowing tip), `plated`, `limb`, `gem`, `cracks`, `eye_art`, `lit`, `tiled`.

## Texture pack

![All patterns and palettes.](texture-pack.png)

`textures/` holds 26 patterns in 12 palettes as separate 32 x 32 PNG files, plus one sheet for each palette. Every tile repeats without a seam. Use them in a recipe with your creature's own shading on top:

```python
MATS = dict(hide=tiled('moss', 'scales'), wing=tiled('violet', 'web'))
```

The names `moss`, `gold` and `bone` have slightly different creature colours in recipes. For the exact colours of the pack, set `RAMP['moss'] = hexes(tiles.PALETTES['moss'])` after `import tiles`.

They also work without this skill, on blocks, tools, icons and terrain. Set filtering to nearest or closest, otherwise they blur. Roblox filters textures, so enlarge a tile four or eight times without smoothing before uploading it.

Make the whole set in your own colours (needs numpy and Pillow):

```sh
python3 scripts/tiles.py ./my-tiles --name coral --palette "2a1033 5a1f4a 9c3558 d9605e f79a72 ffcf9a fff2d0"
```
