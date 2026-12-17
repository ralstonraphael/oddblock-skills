---
name: forma-roblox-modeling
description: Build a hard-surface Roblox prop, tool or vehicle from a reference or brief with Forma. Generate a numbered series of GLB models, compare side views and optionally finish the model in Blender for Studio.
---

# Forma for Roblox models

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Use the local Forma CLI for fast modeling and viewport checks. Keep the form editable. Use an existing reference when available. Start with one shape pass, compare it with the brief, and refine the largest visible issues first. Stop once the model passes the requested checks or the work budget is reached.

After setup, run the bundled example from this skill folder.

```bash
python3 scripts/iterate.py examples/gen_blaster.py --out runs/ --ref examples/blaster_turnaround.png
```

Open `runs/v01_cmp.jpg` on the first run. Each successive run saves a numbered GLB and comparison sheet. Use a trusted generator or pass a `.forma` file directly. Use `--watch` only during an interactive session.

Before using an external image service, get permission for the cost and for sending any reference images. For a local run, skip generation and work from the brief, the bundled examples or images supplied by the user. Never include an API key in a prompt.

**Forma builds. Blender finishes.** Forma does the shapes, materials, normals, UVs, LODs and the GLB. Blender (headless, optional) adds what Forma has no tool for: the Roblox stud texture, studio lighting renders, exploded-view renders, and the FBX that Roblox imports. Sculpted creatures, rigging, animation and VFX stay in Blender or Studio.

## 0. Set up (once)

Build from source; it is the fast path and the one this skill is tested on.

```bash
git clone https://github.com/wrong-nebula/forma.git ~/src/forma
cd ~/src/forma && git checkout 5cecae8   # 0.4.5, the version this skill is tested on
cargo build --release --locked
~/src/forma/target/release/forma --version   # forma 0.4.x
```

- Put `forma` on PATH, or set `FORMA=/abs/path/to/forma` for the bundled scripts.
- Avoid `npx forma-3d` for real work. Node startup eats the speed (about 1.3x faster than Blender instead of 100x+), and it runs a package you have not read. Ask the person before using it.
- MCP (optional, Claude Code): `claude mcp add forma -- ~/src/forma/target/release/forma-mcp`. Ask before changing anyone's agent config.
- Use Python 3.9 or newer with NumPy and Pillow. The optional finishing scripts run inside Blender. Substitute the executable’s full path if `blender` is unavailable on PATH. Always use a fresh background process and choose new output filenames.
- **Reference images.** Use the bundled examples, your own images or the [design prompts](references/prompts.md). The [optional OpenRouter setup](references/model-routing.md) requires a private environment variable and may incur charges.
- **Real Roblox studs (once):** `python3 scripts/roblox_studs.py assets/` copies the stud texture out of your own Roblox Studio install. After that, `render_studded.py` uses it automatically. The folder is gitignored: it is Roblox's texture, not ours to share.

Forma is GPL-3.0. This skill only calls the binary, it ships none of its code.

## 1. The loop

1. **Read the spec once per session**: `forma spec` (about 1 KB). Read a topic only when you need it: `forma spec --topic deform|curves|uv|remesh|scene`. `references/language.md` has the whole language with working examples.
2. **Pin down the target.** With a picture, list the parts you can see and measure each one off the side view in pixels at one scale (longest dimension = your model length). With only an idea, do the design stage below first; do not start typing boxes.
3. **Block out** the silhouette parts at the right size and place, colours on, no detail. Build along **+X (front), Z up**. Render the side view and squint: it should read as the thing from its outline alone. Fix the outline before any detail.
4. **Score the silhouette** against the reference (pictures only):
   `python3 scripts/forma_match.py ref.png model.forma --view front` produces a sheet and a silhouette score. Red highlights missing areas and blue highlights extras. Fix the largest mismatch within budget. A side-view IoU of 0.85 is a useful target when the reference and model face the same direction.
5. **Refine the model** with the [detail recipes](references/detail-recipes.md). Inspect the four views and fix the most visible issues first. Keep raised parts on the surface and cut recessed trim and vents into it. Stop when the requested checks pass or the work budget is reached. Report remaining differences.
6. **Strict build** for the final: `forma eval --strict --critique --scene --out model.glb model.forma`. Exit code 3 = a part is not watertight; the message names it. Fix the cause (see Gotchas); never drop `--strict` to make it pass.
7. **Look at it** from four sides: `forma eval --scene --render quad.png --view quad --size 1024 model.forma`. Open the PNG and check it the way a player would: does it read at a glance, is anything floating, clipping, or missing?
8. **Finish in Blender** (optional): `blender -b --factory-startup --python-exit-code 1 -P scripts/render_studded.py -- model.glb hero.png` for a studded studio render, `--explode 0.6` for an exploded view, and `scripts/glb_to_fbx.py` for the Roblox FBX. For a firing effect, layer 3D mesh effects with drawn flipbook sprites so they read as one effect:
   - Mesh layer: an open cone at the muzzle, shock rings, a bolt with a trail, droplets on ballistic arcs, and a wet mark left on what it hits.
   - Flipbook layer: on top, with the cards turned to face the camera and pointed along the shot.
   - Shoot it from a 3/4 camera; side-on, the rings read as flat lines.
9. **Studio import** is a separate step when requested. Follow the [import guide](references/roblox-pipeline.md) for size, orientation, colors, collisions and pivots. Do not upload or publish anything without permission.

## 1b. Reference pack first, then build round parts that match every view

A model traced only from a side picture gets the outline right and everything else wrong: flat slabs, a grip that makes no physical sense, sharp corners where the toy is rounded. Compare several views before adding detail.

1. **Plan the views.** Use supplied views first. When a new reference pack is requested, show the side, top, front, back and three-quarter views together. A separate exploded diagram can show how the parts connect. See the [example sheet](examples/blaster_turnaround.png).

   - **Preview a prompt locally** with `python3 scripts/gen_reference.py turnaround --idea "toy water blaster" --dry-run`. Review the prompt and current rates before authorizing a paid call.
   - **Before writing code:** `describe --ref ...` turns the pack into a written build brief.
   - **Every few versions:** `critique --ref sheet --ref runs/vNN_quad.png` gets a second opinion.
   - **No key?** Paste the same prompts (`references/prompts.md`) into any image chat app.
   - See the [model guide](references/model-routing.md) for optional services and current pricing links.

   Use whichever image tool the person already has. Ask before spending money or credits on a new one, and never ask anyone to paste an API key into chat.
2. **Measure each view in pixels.** The side view gives each part's heights along its length. The top and front views give its widths, each at its own scale. Write them as rows of `(x, top, bottom, width)`.
3. **Build bodies as lofts of rounded sections** (`scripts/shapes.py`: `superellipse` rings through `Station`s, `hull()`). Every section is round, so the part is round from every angle. Grips are vertical lofts, tilted. Frames, loops and hoses are swept rounded tubes (`loop_tube`; `resample()` the path or tight turns fail).
4. **Indents are cuts.** Trim lines and vents that sit IN the surface are `cut()` grooves with the strip at the bottom of the channel (`strip_px(..., groove=(hull, depth))` in `examples/gen_blaster.py`). Centre the cutter about 1.5 px outside the surface or the boolean fails as non-manifold.
5. **Compare against every panel.** `scripts/render_views.py` renders orthographic side, top, front and back views plus a hero view on white; put them next to the reference panels and fix the biggest difference. Also score the side view with `forma_match.py`.
6. **Add more detail than the reference.** A low-poly game model looks cheap when large smooth faces have nothing on them. Add parts a real moulded toy could have, on the empty areas only: an accessory rail, access hatches with screws, a charge meter, a gauge, a feed hose, cooling fins, a sling loop. Section 9 of `gen_blaster.py` does this.
7. **Optics are hollow tubes, never boxes.** A box with a lens face reads as "a blue square". Revolve a hollow profile (eyepiece, body, flared objective bell), put glass discs at both ends and a small glowing reticle behind the front glass, and hold it with rings on posts.
8. **Choose a surface finish.** The renderer creates round studs locally by default. Use `--no-studs` for a smooth finish or `--tile` for a texture you have permission to use. Keep any Studio materials local.

**Critique list (every round):**
- Does it make physical sense? Ask where the hand goes, whether the finger reaches the lever, what feeds what, and whether anything is floating.
- Is it round in the top and front views, or is it a plank?
- Are corners and edges rounded the way the reference shows them?
- Are indents cut in, rather than painted on or sticking out?
- Is there any big empty face left?
- Does it still read from the side at thumbnail size?

Show the person the compare sheet after the first build, after the views match, and at the end. They judge taste; you judge fit.

## 2. CLI or MCP

Both run the same engine. Pick by how you work:

- **CLI + a `.forma` file** (or a Python generator that writes one): best when the model is long, you want git diffs, or you want to rebuild with `scripts/bench.sh`. Every run rebuilds the whole file in milliseconds.
- **MCP (`forma-mcp`)**: four tools, under 800 tokens. Best for a live session where you add parts a few at a time.
  - `eval({code, strict})` runs code against the live scene and answers with only what changed (`WT` watertight, `NM` non-manifold edges, `g` genus, volume, bbox). Add `out:["a.glb","q.png"]` to build, render and export in one call.
  - `inspect({part?, topic?, lint?})` for one part's facts, a spec topic, or a lint of the scene.
  - `tx({action})`: `checkpoint` before a risky change, `rollback`/`undo` if it goes wrong, `reset` to start over.
  - `export({path|paths, part?, scene:true, view, size})`: `.glb .obj .stl .3mf .step .svg .png`, and `.blend` through a local Blender. PNGs come back inline so you can see them.

## 3. Writing good Forma code

- **One named part per real piece.** `grip = ...`, `barrel = ...`. Named parts become separate meshes (separate colours, collisions and animation pivots in Roblox). Prefix helpers with `_` so they stay out of the export.
- **Macros for repeats.** `def metal(p) = p | mat("gunmetal", color=(0.3,0.32,0.35), metallic=0.85, roughness=0.35) | smooth(angle=40)` and then `barrel = metal(cyl(...))` keeps materials consistent and the code short. Same for rivet rows and stripe sets: `inst(_rivet, at=[(i*0.2, 0, 0.3) for i in range(6)])`. Macros wrap a part, `metal(box(...))`; they cannot be used as a `|` step.
- **Prefer building to cutting.** `extrude2d(outline, z0, z1, holes=[...])` makes a plate with holes without any boolean. `revolve` makes any round turned part (muzzle, knob, bottle). `loft` makes a shape that changes along its length. `sweep`/`tube` make anything that follows a path. Booleans (`cut`, `intersect`) are fine for simple subtractions but are the usual source of strict-mode failures.
- **Round it.** Hard 90° edges look cheap in a render and in Roblox. Bevel boxes (`bevel(vertical, w, segs=2)`), give round parts 24 to 32 segments, and finish with `smooth(angle=35..40)`.
- **Generators for big models.** Past ~40 parts, write a short Python (or any language) script that prints the `.forma` file from a parts table. It makes symmetric sides, rivet grids and colour swaps one-line changes. `examples/gen_blaster.py` shows the pattern.

## 4. Gotchas (each cost real time)

- Without `--scene` (CLI) or `scene:true` (MCP), only the **last** part exports or renders. A "missing" model is usually this.
- `bevel(vertical, ...)` rounds the edges that run along **Z**. To round the long edges of a part that is long in X (a rail, a barrel housing), build it long in Z, bevel, then `rot(0, 90, 0)`. For side-profile parts, bevel the `extrude2d` before its `rot(90, 0, 0)`.
- `bevel(..., segs=N)` rounds only prism side edges and rims. On other edges it falls back to a 1-segment chamfer and prints a `bevel-segs-fallback` warning. For a round lip on a tube, add a `torus` ring instead.
- `--strict` rejects a boolean that leaves holes or a sliver. Keep the tricky bit as its own part that overlaps, instead of welding it in.
- Rotation is in degrees, `rot(rx, ry, rz)`. A `cone` and `cyl` point up Z by default; `axis=x` or `rot(0, 90, 0)` lays them along the barrel.
- Colours are sRGB 0..1. Emissive colours make a part glow in the GLB; Roblox ignores that, so glow strips need `Material = Neon` in Studio.
- Forma defaults to metres. Choose one reference dimension in studs and verify the imported size before [adjusting its scale](references/roblox-pipeline.md).
- Exit code 3 is the strict failure; read the message, it names the part and the reason.
- `--critique` lint warnings are advice, not failures. `FLOATING_SHELL` on a part made with `mirror`/`array` (several pieces in one part) and `PART_INTERSECTION` between pieces that overlap on purpose are normal for game models. Act when a part really floats in the air or two parts that should touch do not (`clearance(a, b)`).
- Macros wrap a part (`metal(box(...))`); they are not `|` steps, and they cannot reuse a built-in name (`def shell(p)` fails: name it `body`).
- Loops: one `for i in range(n)` per list, no nested loops, no `+` on lists. For two sides, write two `inst` lines or generate the list in a script.
- An `extrude2d` with `holes=` plus `top_rim`/`bottom_rim`/`outer_rim` bevels fails strict (self-intersection at the hole). Bevel holed parts with `vertical` only.
- `sphere(r)` is 960 triangles; pass `segs=10..16` for rivets and small caps or a held weapon blows the triangle budget.
- `arc_tube` lies in the XZ plane; angle 0 points to +X, so `start=-90, end=90` bulges forward and `start=-180, end=0` hangs below.
- Render views: `front` looks along Y and shows the **side profile** of a +X model (use it for silhouette matching); `right` looks down the barrel; `quad` = front, right, top, iso.
- `--critique` prints a `PART_INTERSECTION` line for every overlap; `forma eval --strict --critique --scene m.forma 2>&1 | grep -v PART_INTERSECTION` shows the rest.

## 5. Blender habits, mapped

Most of what you do with Blender modifiers has a direct Forma op. Full table with code in `references/blender-to-forma.md`. The short version:

| In Blender | In Forma |
|---|---|
| Bevel modifier | `bevel(vertical/top_rim/outer_rim/sharp/all, w, segs)` |
| Mirror modifier | `mirror(y)` |
| Array / radial array | `array(n, step)` / `radial(n, r=)`, or `inst()` for many copies |
| Subdivision surface | `subsurf(levels, crease=true)` |
| Solidify | `solidify(t)` or `shell(t)` |
| Boolean | `add` / `cut` / `intersect`, or better `extrude2d(holes=)` |
| Screw / spin | `revolve(profile)`, `thread(...)` |
| Curve with bevel | `tube(points, r)`, `sweep(profile, path)`, `bezier()`/`nurbs()` |
| Simple deform | `deform("bend"/"twist"/"taper")`, `deform("lattice")` |
| Weighted normals + auto smooth | `smooth(angle, weighted=true)` |
| Smart UV project | `unwrap()` |
| Decimate (LOD) | `decimate(ratio)` |
| Remesh (voxel) | `remesh(voxel_size)` |
| Bisect | `bisect(normal, offset)` |
| Collections + linked duplicates | `group("a/b")` + `inst()` |
| Measure / check | `clearance(a,b)`, `section(part,z)`, `features(part)`, `inspect` |

Stays in Blender: stud texture and other image textures, lighting and hero renders, exploded-view renders, FBX export, sculpting, rigging, animation, particles.

## 6. Done means

- `forma eval --strict --scene` passes with no errors (warnings read and understood).
- The quad render was opened and checked; nothing floats, clips through, or is missing.
- With a reference: side-view IoU reported (0.85+ is good), and the overlay sheet shown.
- The GLB (and FBX if it is going to Roblox) exist, with part names that say what each piece is.
- The build time is known: `scripts/bench.sh model.forma` prints it, worth bragging about.

## Files

- `references/model-routing.md`: which image and vision model does which job, OpenRouter setup, costs, and the no-API-key path.
- `references/prompts.md`: prompt templates for the turnaround sheet, exploded diagram, close-ups, build brief, critique, and the prompt a person types to start a build.
- `references/textures.md`: 8 starter textures we ship (CC0), free texture libraries (Poly Haven, ambientCG, Kenney...), and how to apply textures in Blender and Roblox.
- `references/language.md`: every primitive, op and topic with a working line of code. Read when writing anything past a block-out.
- `references/detail-recipes.md`: rounded edges, rim rings, rivets, panel seams, glow strips, hazard stripes, grips, text. Read for the detail pass.
- `references/blender-to-forma.md`: the Blender modifier habits above, with code, and what to leave in Blender.
- `references/roblox-pipeline.md`: GLB → FBX → Studio, scale, axes, colours, collisions, pivots, stud look.
- `scripts/gen_reference.py`: OpenRouter reference pack and vision checks (turnaround, exploded, describe, critique), several variants at once, `--dry-run` to see the prompt.
- `scripts/roblox_studs.py`: copies the real stud texture from your Roblox Studio install into `assets/`.
- `scripts/make_textures.py`: redraws the starter textures (`examples/textures/`) at any size.
- `scripts/iterate.py`: the speed loop: numbered versions, a 4-view render and a reference sheet per save (`--watch`), optional IoU (`--match`).
- `scripts/forma_match.py`: silhouette IoU sheet against a reference picture.
- `scripts/render_studded.py`: Blender, studded Roblox-plastic studio render, optional exploded view. `--tile` takes the real Roblox stud tile.
- `scripts/shapes.py`: round parts: superellipse sections, `Station`/`hull` lofts, `loop_tube` sweeps, `resample` for sweeps that fail on tight turns.
- `scripts/render_views.py`: Blender, orthographic side/top/front/back + hero on white, for comparing against a turnaround sheet.
- `scripts/glb_to_fbx.py`: Blender, Forma GLB → Roblox-ready FBX.
- `scripts/curves.py`: rounds and bends traced outlines (fillets every corner, bulges long edges). Import it in generators.
- `scripts/bench.sh`: build timer (median of N runs).
- `examples/speargun.forma`: an 8-part gun, plain `.forma`. `examples/gen_blaster.py` + `blaster_turnaround.png`: the reference-pack method end to end (round lofts, cut grooves, extra detail, scope). `examples/v1_traced/` keeps the older side-trace version for comparison.
