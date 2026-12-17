# Authoring a new creature

## A worked example

Compare [the hare and the fin-eared remix](remix.jpg). The request was an ember-colored beast with ears that move independently. Start from [runner.py](../recipes/runner.py) and compare [the finished recipe](../recipes/skipper.py). The stance is lower and longer, the tail forks, and each ear opens into four vanes. All four belong to one ear joint so the fin turns as a unit. Use `skipper` as the bundled name to replay it.

## Recipe contract

Use one self-contained trusted Python file. Blender calls `build(m)` once with a new model. `NAME` is an ASCII identifier starting with an uppercase letter, up to 40 letters and digits. `VIEW` points from the subject toward an orthographic camera. Keep reference framing fixed between passes. The worker moves the lowest vertex to Z = 0 before export. The camera centers the evaluated mesh. Design feet on that plane so stray claws never lift the body.

- Blender uses Z up and −Y forward. Positive X is the creature's left. The reference animals use a head about 2.3 units wide. Scale the whole face together.
- Coordinates are absolute within the current frame. Use `with place(m, (x,y,z), (pitch,roll,yaw), scale):` from [parts.py](../scripts/parts.py). Angles are X, Y, Z in degrees. Frames nest. Use a scalar or three-axis scale.
- `for side in m.twins():` creates L then R in reflected frames. Author both sides at **positive X** and put `side` into each joint name. A joint changes ownership, never coordinates. Don't mirror a second time.
- Keep a paw, horn, seam or eye rooted a little inside its supporting piece. The shell test detects disconnected surfaces, including shapes completely swallowed by another shell. Intersecting closed shells are deliberate. Avoid coincident faces.

## Shapes

See [kit.py](../scripts/kit.py) for optional arguments. Start at 6–10 sides per ring. Add sections at bends, around the jaw or between materials. Keep tips finite, usually 0.01–0.03 units. The generator joins all geometry into one flat-shaded skin.

| Call | Meaning |
| --- | --- |
| `m.loft(levels, sides, shape=octa)` | Bottom-to-top rows of (x, y, z, halfWidth, halfDepth) around a convex profile. |
| `m.sweep(path, r, tileset, n=8, axis=(1,0,0))` | One center and positive radius per ring. A radius pair controls two cross-section axes. Start width across the path. Avoid repeated centers or tight reversals. |
| `m.ball(pos, radii, tile, rot=(0,0,0), power=.75, n=12, rings=6)` | Superellipsoid. Three positive half-extents. Use at least 3 sides and 3 rings. Reduce power below 1 for squarer corners. |
| `m.plate(center,right,up,shape,depth,top,edge,back='edge',taper=.92)` | Rear center and two half-axis vectors. Right cross up points toward the painted front. Normalize a convex outline to ±1. |
| `m.leaf(a,b,w,d,tile,normal=(0,-1,0),edge=None)` | Tapered vane from root a to tip b. Set half-width and actual thickness. Normal selects the outward direction. |
| `m.eye(pos,r,yaw=0,kind='eye')` | Full-tile eye, rotated about Z. Sink its rear edge into a cheek and frame it with a brow. |
| `m.rod(a,b,r1,r2,tile,n=8)` | Capped two-ring connector. |
| `m.box(pos,halfsizes,tile,rot=(0,0,0))` | Short block for an intentional square feature. |

Lofts and sweeps accept a tile name for the whole form or a list of length **rings − 1**. Each gap can instead name one tile per edge. For broad markings use a single plate with one centered tile. Large uninterrupted cells stretch across long faces.

## Reuse anatomy

[parts.py](../scripts/parts.py) provides `body`, `feet`, `head`, `greatneck`, `blade`, `ear`, `jewel` and shared palette lists. The runner shows their ordering. Match the `h` and `sep` values for body and feet. Adjust paw scale and stance independently. `head(m, loc, scale, ang, p, style)` creates a Head under Body and leaves it active. Supported face styles include cat, wolf, deer, horse, eagle, sea and wyrm. For another parent use `m.part`, `place` and `mask` as in coil.

Start with a palette from `parts.py`. For example, `from parts import ember` gives you a red and gold range. Replace the palette in the body, feet and head calls, review any tiles named directly in the recipe and remove stale `SWAP` entries. Unused source tiles in a swap cause an error. The shared `body()` helper resets the Body pivot. Override it afterwards if needed.

The nine palette roles in order are shadow, low, mid, highlight, crest, shoulder plate, gem, iris and underside. For example, a water guardian might use

```python
COAT = "navy denim azure surf aether frostPlate azureGem eyeIce foam".split()
```

## Paint in three ways

The supplied base atlas is finished artwork. Its 141 cells use a 16 × 16 grid with 2-pixel borders in a 256 × 256 PNG. Every model embeds a local copy. [Tile names and enlarged art](tiles.png) correspond to [the UV map](../assets/atlas.json). Nearest sampling and intentional UV reuse preserve crisp marks.

1. **Swap an existing tile.** Put `SWAP = {"eye": "eyeIce"}` in a recipe or pass `--swap eye=eyeIce`. Replacements are simultaneous, one step only. Use an original name present in that recipe. For a variant, add `--name Frostback`.
2. **Retint without reshaping the pattern.** Set `RAMPS = {"moon": "223052 38687d 69bdcc c4fbff"}`. Give dark-to-light sRGB hex triplets without #. Existing colors are ranked by brightness and assigned evenly to the ramp. A single-color tile takes the middle color. The outline and pupil benefit from remaining dark.
3. **Author a new mark.** Override an existing cell. The following paints a plus on the `azureGem` tile. A dot preserves existing art. Each row and column contains 16 characters, read top first.

```python
PIXELS = {
    "azureGem": (
        {"x": "ffffda"},
        ["".join("x" if (x in (7, 8) and 4 <= y < 12) or
                 (y in (7, 8) and 4 <= x < 12) else "."
                 for x in range(16)) for y in range(16)],
    )
}
```

The renderer applies ramps before pixel patches, on the destination tile after a swap. Borders refresh automatically. Keep the atlas and exported models together when sharing. A custom texture changes every piece sampling that cell.
