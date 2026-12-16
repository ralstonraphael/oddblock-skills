# From a Blender scene to a Roblox Home preview

Use this route with a creator's models or a prepared scene. With finished images, go straight to the [simulator](simulator.md). The render helper grades an existing shot. Stage the action and set the camera before running it.

## Compose the shot

1. Work on a copy of the creator's scene. For exported models, bring the texture folders with the geometry. OBJ works for static scenery. For posing, use the approved rigged asset. Verify the face, clothing, accessories and a shoulder rotation before committing to the pose.
2. Pick one action. For a pet rescue, put the pet and the reaching hand on opposite sides of a gap. Turn the face toward the pet, leave clear sky around the fingertips and check the gap at 160 pixels wide. Keep the background quieter than the gesture.
3. Set the active camera to the target framing. For wide covers use 16:9. Recompose icons in a square. Check the whole silhouette in camera view and keep critical details away from bottom overlays.
4. Light the face with a broad key and soften the darkest shadows with fill. Add an edge light only where the silhouette blends into the set. Render the scene together to keep contact shadows. Use a quick preview to catch missing textures, glossy skin and floating objects.
5. Give related meshes a common prefix such as `Hero_` or `Pet_`. Lock the camera and pose when comparing lighting. Preserve editable source materials and work from a copy if the scene already has a compositor.

## Run the tools

The helpers use Blender 5.x (tested on 5.2.1) and Python with Pillow 10.1 or newer for export. The simulator alone needs only Python 3.9+. Run from a fresh project folder **outside** this skill. Set `SKILL` to the installed skill folder. Use a trusted scene and review the scripts first.

Try the commands with Blender's factory cube to check the workflow without game assets. The sample uses the cube's object name. For real art, replace `Cube` in your copy of `shot.json` with the mesh names or patterns from your shot, and add your own reference games to `brief.json`.

```sh
SKILL="/path/to/roblox-thumbnail-lab"
cp "$SKILL/examples/shot.json" "$SKILL/examples/brief.json" .
python3 -m venv .venv
.venv/bin/python -m pip install "Pillow>=10.1"
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python "$SKILL/scripts/render.py" -- shot.json out --save-blend
.venv/bin/python "$SKILL/scripts/export.py" out/graded.png out --compare out/beauty.png
python3 "$SKILL/scripts/build.py" brief.json Home.html
```

For your own scene, use the following Blender command in place of the factory example. Run the export and simulator commands above after rendering.

```sh
blender --background --disable-autoexec prepared.blend --python-exit-code 1 \
  --python "$SKILL/scripts/render.py" -- shot.json out --save-blend
```

Use a fresh folder per run. On Windows use the path to blender.exe and the virtual environment's Scripts/python.exe. For icon exports, choose a square resolution, add `--kind icon` to the export command and put the resulting `out/icon.jpg` under the icon field in [the simulator brief](simulator.md).

## Grade and compare

- The renderer writes `beauty.png` and `graded.png`. The optional `--save-blend` saves an editable `thumbnail.blend` with a new compositor. It packs available resources. Inspect that file for private assets and paths before sharing it.
- The base grade applies to the background. Each group uses a Cryptomatte mask from renderable object names. Patterns such as `Hero_*` are case sensitive. Match each mesh once. Empty and overlapping groups stop the render. Exposure is in stops, saturation is neutral at 1 and hue is neutral at 0.5.
- Optional `light_energy` pairs light object names with multipliers. Optional `relink` pairs image names with texture paths relative to the shot file.
- Open `out/review.png` to compare the JPG with the ungraded render at several reduced sizes. Then open `Home.html`, press **V** to switch between versions and **S** to shuffle. Supply at least one peer cover for the glance test. Use an existing published thumbnail as the control when comparing against a live design.

For a visual walkthrough of posing, camera and compositing, see [gfxrhino's Studio to Blender workflow](https://youtu.be/GyoA8dHKdZw).
