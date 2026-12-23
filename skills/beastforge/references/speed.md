# Speed

## Faster builds on your computer

`forge.py` already does the first five.

1. **Draft while shaping.** A draft bakes with few samples, renders small pictures and skips the export. Run `--final` once the shape is right.
2. **Unchanged work is skipped.** The launcher compares the recipe, scripts, Blender version and finished files. `--force` builds anyway.
3. **One Blender at a time.** We once had eleven running on a 24 GB Mac. It ran out of memory and builds of 8 seconds took over 4 minutes. The launcher queues builds. With plenty of free memory, try `FORGE_SLOTS=2`.
4. **Two cores stay free** so the computer remains usable. Change that with `FORGE_THREADS`.
5. **All forms share one bake.** They stand far apart during it, so they do not shade each other.
6. **Use the smallest texture that fits.** Bake and paint time follow the pixel count. Our example went from 1024 to 512 without losing a pixel of detail, because the larger picture was 90% empty. The report warns about this.
7. **Do not open Blender's window for each build.** Background builds start faster and leave your open scene alone.
8. **Close other programs that use the graphics card** before rendering, above all a second Blender or a game client.

`report.json` lists the seconds for each step. Look there before changing anything. On an Apple computer with 14 cores the example took about 3 seconds as a draft and 6 seconds as a final build. Expect more on the first run and on older machines.

## Lighter creatures in the game

A pet is cheap on its own. Work out the worst case: players on a server times pets each. Ours was 120 fully evolved pets on a phone.

| | Target |
| --- | --- |
| Triangles per form | 6,500. Go to 8,000 only when a form visibly breaks |
| Meshes and materials | One skinned mesh and one material per creature |
| Texture | One for all three forms, 512 when it fits, 1024 at most |
| Bone weights | Four or fewer per point |

Set `BUDGET` in the recipe to have it checked.

Where to save triangles, in this order:

1. Anything inside the body or under another part
2. Sides on small tubes. A claw needs five or six, not twelve
3. Rings on straight stretches. Spend them where a limb bends
4. Fur tufts. Fewer, larger ones often look better

Avoid Blender's Decimate on finished creatures. It moves points across texture borders and tears thin plates and fur. An outline can match 98% and still have holes, so look at close-ups after any reduction.
