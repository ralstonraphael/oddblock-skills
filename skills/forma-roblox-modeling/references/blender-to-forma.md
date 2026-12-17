# Blender habits in Forma

If you (or your agent) already model hard-surface props in Blender with modifiers and bpy scripts, almost all of it has a one-line Forma equivalent. The difference is the cost of trying: a Forma rebuild is milliseconds, a Blender script run is a second or more before it even starts modelling, and the Forma script is about a quarter of the length.

## Modelling

| Blender habit | Forma | Notes |
|---|---|---|
| Add cube / cylinder / UV sphere / cone / torus | `box cyl sphere cone torus` | `at=` is the centre, `z0=` the bottom |
| Cylinder with 6 verts (hex nut) | `cyl(r, h, segs=6)` | |
| Bevel modifier (width, segments, limit by angle) | `bevel(vertical\|top_rim\|bottom_rim\|outer_rim\|sharp\|all, w, segs=)` | `segs>1` only rounds prism sides and rims; use a `torus` for tube lips |
| Mirror modifier | `mirror(y)` | keeps the original, adds the mirrored copy |
| Array modifier (relative offset) | `array(n, (dx,dy,dz))` | |
| Array with empty rotation (radial array) | `radial(n, r=, axis=z)` | build the piece at the origin |
| Linked duplicates (Alt+D) | `inst(proto, at=[...])` | shared mesh, also auto-dedup in the GLB |
| Subdivision surface + edge creases | `subsurf(levels, crease=true)` | |
| Solidify | `solidify(t)` (true offset) or `shell(t)` | |
| Boolean difference / union / intersect | `cut` / `add` / `intersect` | `at=` takes a list: many holes in one call |
| Boolean holes in a plate | `extrude2d(outline, z0, z1, holes=[...])` | no boolean at all, never fails strict |
| Extrude / inset faces (E, I) | `extrude(top\|bottom\|sides\|all, d)`, `inset(faces, amt, depth=)` | |
| Screw modifier, Spin | `revolve(profile)`, `thread(r_minor, r_major, pitch, turns)` | |
| Curve object with bevel depth | `tube(points, r=)` | wrap points in `bezier()` for smooth bends |
| Curve with a bevel object (profile) | `sweep(profile2d, path3d, scale_end=, twist=)` | |
| Bezier / NURBS curves | `bezier(points)`, `nurbs(points, degree=, weights=)` | |
| Loft / skin between profiles | `loft([(z, outline), ...])` | |
| Simple Deform (bend, twist, taper) | `deform("bend"\|"twist"\|"taper", axis=, angle=/factor=)` | |
| Curve modifier | `deform("curve", path=bezier([...]), axis=x)` | |
| Lattice modifier | `deform("lattice", corners=[8 points])` | |
| Bisect (knife plane) | `bisect(normal=, offset=, clear_inner=)` | capped and watertight |
| Remesh (voxel) | `remesh(voxel_size)` | heals messy kitbashed meshes |
| Decimate | `decimate(ratio)` | stays watertight; use for phone LODs |
| Shade auto smooth + Weighted Normal modifier | `smooth(angle=35..40, weighted=true)` | |
| Shade flat | `flat()` | |
| Smart UV Project | `unwrap(angle=45, margin=0.01)` | LSCM + packing |
| Collections / parenting | `group("gun/body")` | becomes glTF hierarchy |
| Text object | `text3d("TXT", height=, depth=)` | |
| Gear add-on | `gear(teeth, m=, h=, bore=)` | |
| Snap to surface / drop to floor | `on(base)` (height only), `align_z0(0)`, `align(axis, min\|center\|max, v)` | |
| Principled BSDF basics | `mat(name, color=, metallic=, roughness=, alpha=, emissive=, transmission=)` | |
| Import GLB / OBJ / STL | `load("file.glb")` | |
| Measure tool, 3D-Print toolbox checks | `clearance(a,b)`, `section(part,z)`, `features(part)`, `forma lint`, `--strict` | |
| Viewport screenshots from 4 sides | `--render q.png --view quad` | no GPU needed |
| Save .blend | `--out model.blend` or MCP `export` to `.blend` | needs Blender installed |

## Workflow habits that carry over

- **Block out, check, then detail.** Same as in Blender, but the check is a 4 ms render instead of a viewport screenshot.
- **One object per real piece, named.** Exports as separate meshes; in Roblox that means separate colours, collisions, and pivots for animation.
- **Reference overlay.** Instead of a background image in the viewport, `scripts/forma_match.py` scores the side view against the picture and shows red/blue where it differs.
- **Script generators.** If you used Python + bpy to place repeated parts, write the same loop to print a `.forma` file instead (see `examples/gen_blaster.py`). Shorter and no Blender needed to run it.
- **Exploded views.** Keep pieces separate and named in Forma; `scripts/render_studded.py --explode` renders the breakdown.

## What stays in Blender

Forma has no tool for these. Keep them in Blender (or Studio) and pass the Forma GLB in:

- Image textures, including the **Roblox stud** look (`scripts/render_studded.py` adds it procedurally at render time).
- **Lighting and hero renders** for thumbnails, slides and store pages (Cycles/Eevee).
- **FBX export** for Roblox (`scripts/glb_to_fbx.py`).
- Sculpting, organic creatures and characters, retopology.
- Rigging, weight painting, animation, shape keys.
- Particles, simulations and VFX.
