# Textures: a starter set, where to get more free, and how to put them on

Forma gives every part a flat colour. That is the right start, because colour blocking (main, frame, trim, glow) does most of the work. A little surface texture on top is what makes a model read as plastic, metal or rubber instead of clay. Keep it subtle: if you notice the texture before the shape, it is too strong.

## Starter set (ours, free for anything)

`examples/textures/` ships 8 seamless 512 px tiles that we drew with code, so they are free to use in any game, CC0 (`_contact_sheet.png` shows them all). To redraw them at another size, run `python3 scripts/make_textures.py --size 1024`.

| File | Use it on |
|---|---|
| `plastic_speckle.png` | Main toy-plastic shells. Very faint mottling, so big faces stop looking like flat colour |
| `brushed_metal.png` | Barrels, rails, steel bits; run the brushing along the part's length |
| `rubber_knurl.png` | Grips, pads, handles |
| `carbon_weave.png` | Stocks, frames, sci-fi panels |
| `panel_lines.png` | Large sci-fi surfaces: seams and corner rivets, 2x2 panels per tile |
| `hazard_stripes.png` | Colour map for warning trims, launch rails, heavy weapons |
| `voxel_noise.png` | Voxel or blocky models: each voxel gets a slightly different shade, 16x16 per tile |
| `scratches.png` | Mostly white. Multiply it on top for a used or battle-worn look |

All except `hazard_stripes` are mid-grey around 0.5. They shade the part's own colour instead of replacing it, the same way the stud tile does.

**The Roblox stud tile** is the exception: it is Roblox's own texture, so it is not in the repo. Copy it once from your own Studio install with `python3 scripts/roblox_studs.py assets/`.

## Free texture libraries (CC0 or free for games)

Check each texture's licence page before you ship; these were the terms when we wrote this.

- **[Poly Haven](https://polyhaven.com/textures)**: CC0. High-quality PBR sets (colour, normal, roughness, displacement). The best place to start.
- **[ambientCG](https://ambientcg.com)**: CC0. Huge PBR library: metals, plastics, fabric, ground, tiles. Downloads come as ready-made zips.
- **[Kenney](https://kenney.nl/assets)**: CC0. Game-ready stylised textures, prototype grids and UI. Great for a toy or cartoon look.
- **[cgbookcase](https://www.cgbookcase.com/textures)**: CC0. Clean PBR materials.
- **[ShareTextures](https://www.sharetextures.com)**: CC0. PBR textures and some models.
- **[3D Textures](https://3dtextures.me)**: CC0. Stylised and realistic PBR sets.
- **Roblox Creator Store and built-in Materials**: free inside Roblox. Studio's own materials (SmoothPlastic, Metal, DiamondPlate, Fabric...) plus `MaterialVariant` often beat an image texture for blocky games, and they cost no texture memory.

For a toy or Roblox look, you usually want only the roughness or normal map, at low strength, over flat colours. The full photoreal colour map fights the style.

## Putting them on

**Blender render** (studded or not): `render_studded.py --tile examples/textures/voxel_noise.png --studs 16` box-projects any grey tile over every part, the same way it does studs. `--studs` sets how many tiles fit along the model's length.

**In Roblox:**
- **MeshPart**: add a `SurfaceAppearance` with `ColorMap` (bake the part colour × texture into one image), and optionally `NormalMap`, `RoughnessMap` and `MetalnessMap`. SurfaceAppearance needs the mesh's UVs; Forma writes UVs, and box projection is fine for blocky props.
- **Cheaper option**: set `MeshPart.Material` to a built-in material or a `MaterialVariant` made from a tiling texture (Studio's Material Manager). It tiles in world space, so you don't need UVs.
- **Size budget**: Roblox stores textures at up to 1024 px. 512 px is plenty for a hand-held weapon; reuse one tile across parts instead of one texture per part.
- Upload images through Creator Hub or Studio's Asset Manager, then use the Image id (not a Decal id) in `ColorMap` or the MaterialVariant.

**Stylised rule of thumb**:
- flat colour blocking first;
- then one texture per material type (plastic, metal, rubber);
- then wear (`scratches`) only on edges that would really get hit.

Studs, voxel noise and panel lines are a style choice: use one, not all three.
