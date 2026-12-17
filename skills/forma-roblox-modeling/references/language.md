# Forma-Pipe language, every tool with a working line

Tested on forma 0.4.5. `forma spec` and `forma spec --topic <t>` are the source of truth if a newer version differs.

## Contents

1. Files and statements
2. Placement rules
3. Primitives
4. Ops (the `|` pipeline)
5. Topics: deform, curves, UV/normals, remesh, scene
6. Materials
7. Queries and checks
8. CLI commands and flags

## 1. Files and statements

```forma
# comment
units("m")                      # m (default) | cm | mm | um | in | ft. Check final dimensions in Studio.
body = box(2.6, 0.22, 0.28)     # a named part: exported as its own mesh
  | bevel(vertical, 0.05, segs=2)   # a pipeline can continue on the next line with |
_tip = cone(0.07, 0, 0.3)       # leading _ = helper, never exported
w = 0.2                         # scalars persist and can be used anywhere below
def metal(p) = p | mat("gunmetal", color=(0.3,0.32,0.35), metallic=0.85, roughness=0.35)
barrel = metal(cyl(0.09, 3.2, axis=x))         # macros wrap a part; they are not | steps
holes = body | cut(cyl(0.03, 0.5), at=[(i*0.2 - 0.6, 0, 0) for i in range(6)])  # loops build at= lists
del("holes")                    # remove a part
```

Loops (`[e for i in range(n)]`, one `for` per list, no `+` joining lists) build point lists for `at=`, `inst`, `tube` and friends; a bare list of parts is not a part.

Math: `+ - * /`, `sqrt sin cos tan asin acos atan atan2 abs pi`.

## 2. Placement rules

- **Z is up. Point weapons and vehicles down +X.** Y is left/right, so `mirror(y)` makes the other side.
- `at=(x,y,z)` puts the **centre** of a box, cylinder, sphere or cone there. `z0=Z` puts the **bottom** at height Z.
- `at=[(x,y,z), ...]` on a primitive makes one part with a copy at each point: four feet, a row of bolts, `box(3.6, 3.6, 0.9, at=[(-8,-7,0.45), (-8,7,0.45), (8,-7,0.45), (8,7,0.45)])`.
- `cyl` and `cone` stand along Z by default. Lay one along the barrel with `axis=x`, or `rot(0, 90, 0)` for a cone.
- `revolve`, `loft`, `extrude2d` build up from z=0 at the origin; `move` them into place after.
- `rot(rx, ry, rz)` is in degrees, around the world origin. A part built at the origin and then `move(x,y,z)`d ends up with its centre at (x,y,z) (cones included).
- `bevel(vertical, ...)` rounds edges that run along Z; build long parts along Z, bevel, then rotate.
- `arc_tube` is in the XZ plane with angle 0 at +X: `start=-180, end=0` hangs below (a trigger guard), `start=-90, end=90` bulges forward. To spin a part in place, build it at the origin, `rot`, then `move`.
- `on(base)` only sets height (sits the part on top of `base`); it does not move it in X or Y.
- `align(x|y|z, min|center|max, value)` snaps one side of the bounding box to a value. `align_z0(z)` puts the bottom at z.

## 3. Primitives

| Call | Makes | Notes |
|---|---|---|
| `box(sx, sy, sz)` | block | the workhorse; bevel it |
| `cyl(r, h, segs=32, axis=z)` | cylinder | `segs=6` makes a hex prism (nuts, bolt heads) |
| `cone(r0, r1, h)` | cone / frustum | `r1=0` for a point |
| `sphere(r, segs=)` | sphere | default is ~960 triangles; `segs=10..16` for small parts |
| `torus(R, r)` | ring | best way to round the lip of a tube |
| `pipe(ro, ri, h)` | hollow tube | barrels, sleeves |
| `revolve([(r,z),...], segs=32)` | lathe shape | muzzles, knobs, bottles, grenades |
| `extrude2d([(x,y),...], z0, z1, holes=[[...]])` | flat plate from an outline | holes with no booleans; side profiles of stocks and blades |
| `loft([(z, [(x,y),...]), ...], t=0)` | shape that changes along its length | noses, tapered housings |
| `sheet([[(x,y,z),...],...], t=0.02, closed=false)` | thin surface from point rows | fins, cloth, canopies |
| `gear(z, m=, h=, bore=)` | spur gear | `z` teeth, module `m` |
| `thread(r_minor, r_major, pitch, turns)` | screw thread | note the order: minor radius first |
| `arc_tube(center=, rx=, rz=, start=, end=, r=)` | bent tube on an arc | trigger guards, handles |
| `tube([(x,y,z),...], r=)` | tube along points | cables, bands, hoses |
| `sweep(profile2d, path3d, scale_end=1, twist=0, closed=false)` | profile pulled along a path | rails, mouldings, horns |
| `text3d("TEXT", height=, depth=)` | solid letters | logos, ammo counts |
| `load("file.glb")` | imports a mesh | for kitbashing or checking someone else's model |

```forma
knob  = revolve([(0,0),(0.3,0),(0.32,0.05),(0.25,0.3),(0.12,0.35),(0,0.35)], segs=32)
plate = extrude2d([(0,0),(1,0),(1,0.6),(0,0.6)], 0, 0.05, holes=[[(0.2,0.2),(0.4,0.2),(0.4,0.4),(0.2,0.4)]])
nose  = loft([(0,[(-0.2,-0.2),(0.2,-0.2),(0.2,0.2),(-0.2,0.2)]), (0.5,[(-0.1,-0.1),(0.1,-0.1),(0.1,0.1),(-0.1,0.1)])])
guard = arc_tube(center=(-0.45,0,-0.14), rx=0.2, rz=0.2, start=-180, end=0, r=0.03)
band  = tube([(2.1,0.14,0.18), (1.2,0,0.36), (2.1,-0.14,0.18)], r=0.025)
screw = thread(0.08, 0.1, 0.05, 6)
cog   = gear(12, m=0.05, h=0.1, bore=0.05)
label = text3d("OB", height=0.3, depth=0.05)
```

## 4. Ops (the `|` pipeline)

| Op | Does | Notes |
|---|---|---|
| `add(b, at=)` / `cut(b, at=)` / `intersect(b)` | boolean union / subtract / keep overlap | `at=` can be a list to cut many holes in one call |
| `mirror(x\|y\|z)` | keeps the part and adds a mirrored copy | like Blender's Mirror modifier |
| `array(n, (dx,dy,dz))` | n copies in a row | rivet rows, vents, ladder rungs |
| `radial(n, r=, axis=z)` | n copies on a circle of radius r around the axis through the origin | build at the origin, then `move` |
| `bevel(edges, w, segs=1)` | rounds edges | edges: `vertical top_rim bottom_rim outer_rim sharp all`. `segs>1` only on prism sides and rims |
| `extrude(faces, d)` | pushes faces out | faces: `top bottom sides all` |
| `inset(faces, amt, depth=0)` | insets faces, negative depth = recess | panel recesses, screen bezels. After a bevel the face is smaller, so keep `amt` under the bevel-shrunk size (the error says the limit) |
| `shell(t, open_top=true)` | hollows a solid | cups, crates, housings |
| `subsurf(levels=1, crease=false)` | smooth subdivision | soft toy shapes; `crease=true` keeps hard edges |
| `move rot scale align on align_z0` | placement | see section 2 |
| `smooth(angle=35, weighted=true)` / `flat()` | normals | smooth everything round, flat for crisp blocks |
| `mat(...)` / `color(r,g,b)` | material | see section 6 |
| `decimate(ratio)` | fewer triangles, stays watertight | LODs, phone budgets |
| `group("a/b")` | puts the part in a hierarchy | exported as glTF parents |

```forma
wheels = cyl(0.3, 0.2, axis=y, at=(1, 0.6, 0.3)) | mirror(y)
vents  = box(0.05, 0.3, 0.02, at=(0, 0, 0.5)) | array(6, (0.1, 0, 0))
bolts  = cyl(0.04, 0.03, segs=6) | radial(8, r=0.4) | move(2, 0, 0.6)
crate  = box(1, 1, 1) | bevel(vertical, 0.06, segs=2) | inset(top, 0.05, depth=-0.04)
cup    = cyl(0.3, 0.5, segs=32) | shell(0.03, open_top=true)
```

## 5. Topics

### Deform (`forma spec --topic deform`)

```forma
bent = box(1, 0.1, 0.1) | deform("bend", axis=x, angle=60)       # also "twist" (angle) and "taper" (factor)
tp   = box(1, 0.3, 0.3) | deform("taper", axis=x, factor=0.5)
flow = box(2, 0.1, 0.1) | deform("curve", path=bezier([(0,0,0),(1,0,0.5),(2,0,0)]), axis=x)
cage = box(1, 1, 1) | deform("lattice", corners=[(0,0,0),(1,0,0),(0,1,0),(1,1,0),(0.2,0.2,1),(0.8,0.2,1),(0.2,0.8,1),(0.8,0.8,1)])
skin = sphere(0.3) | bisect(normal=(0,0,1), offset=0) | solidify(0.03)  # true offset shell, safe on curves
```

### Curves (`--topic curves`)

`bezier(points, segs=24)` and `nurbs(points, degree=3, segs=32, weights=)` return a smooth path for `tube`, `sweep` and `deform("curve")`. A raw point list gives straight segments; wrap it in `bezier()` for a smooth bend.

```forma
hose = tube(bezier([(0,1,0),(0.5,1.5,0.5),(1,1,1)]), r=0.04)
rail = sweep([(-0.05,-0.02),(0.05,-0.02),(0.05,0.02),(-0.05,0.02)], bezier([(0,2,0),(1,2,0.2),(2,2,0)]), scale_end=0.5)
```

### UVs and normals (`--topic uv`)

`smooth(angle, weighted=true)` gives weighted normals (the clean hard-surface look). `unwrap(angle=45, margin=0.01)` makes real UVs (LSCM + packing) when a part will get an image texture in Roblox or Blender. `decimate(ratio)` for LODs.

### Remesh (`--topic remesh`)

`remesh(voxel_size)` heals a messy or multi-shell mesh into one watertight skin (0 = auto). `bisect(normal, offset, clear_inner=false)` cuts with a plane and caps it: cutaways and half models. `load("x.glb")` imports.

### Scene (`--topic scene`)

```forma
a = box(1, 0.4, 0.3) | group("gun/body")
_r = cyl(0.03, 0.02, segs=12)
rivets = inst(_r, at=[(0,0.2,0.1),(0.2,0.2,0.1),(0.4,0.2,0.1)], name="rivet", group="gun/body")
```

`inst()` is a statement, not a pipeline step. Instances share one mesh, so 200 rivets cost one. Identical parts are deduplicated in the GLB automatically.

## 6. Materials

```forma
mat("name", color=(r,g,b[,a]), metallic=0, roughness=0.5, alpha=1, emissive=(r,g,b), transmission=0, double_sided=false)
```

- Colours are sRGB 0..1. Name materials by what they are (`gunmetal`, `grip_rubber`, `neon_green`); the names survive into Blender and Roblox.
- Roblox toy look: metallic 0 to 0.35, roughness 0.3 to 0.6. Fully metallic parts go dark in Roblox without reflections around them.
- `emissive` shows in Blender renders; in Roblox set that part's `Material = Neon`.

## 7. Queries and checks

```forma
clearance(a, b)      # CONTACT / INTERSECTING / gap distance
section(a, 0.0)      # slice at z: area, loops, size
features(a)          # planes, bores/bosses, symmetry, wall thickness
```

Overlapping parts are fine in a game model (lint warns `PART_INTERSECTION`); use `clearance` when two parts must touch or must not, e.g. a magazine that slides out.

## 8. CLI

```bash
forma spec [--topic deform|curves|uv|remesh|scene] [--gbnf]
forma eval model.forma                          # build + per-part report (WT, NM, genus, vol, bbox)
forma eval --scene --out model.glb model.forma  # all parts (also .obj .stl .3mf .step .blend)
forma eval --scene --render q.png --view quad --size 1024 model.forma   # quad|front|back|left|right|top|iso
forma eval --scene --draw lines.svg model.forma # line drawing
forma eval --strict --critique --scene model.forma   # final check; exit 3 = not watertight
forma eval --json model.forma                   # machine-readable report
forma lint model.forma                          # overlaps, contacts, smells
forma inspect model.glb                         # facts about any glb/obj/stl
```
