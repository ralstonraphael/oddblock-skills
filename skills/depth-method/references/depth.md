# Generate and inspect depth locally

The bundled script uses the [official Depth Anything V2 Small checkpoint](https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf) through Transformers. It downloads model files on the first run, caches them, and processes images locally on CPU. A Git clone of the upstream model repository, API key, browser upload, or GPU is unnecessary. The checkpoint is distributed separately under Apache 2.0. [Upstream project](https://github.com/DepthAnything/Depth-Anything-V2).

## Set up and estimate

Stay in the user's working directory. Resolve the skill directory from `SKILL.md` and use its scripts by absolute path. Reuse a working dedicated environment if it has the packages in `scripts/requirements.txt`. Otherwise use Python 3.10 to 3.13 and create a virtual environment in a writable project or task folder. The following examples assume `SKILL_DIR` points to this skill and commands run in a shell.

```sh
python3 -m venv .depth-method-venv
.depth-method-venv/bin/python -m pip install -r "$SKILL_DIR/scripts/requirements.txt"
.depth-method-venv/bin/python "$SKILL_DIR/scripts/depth.py" estimate \
  "path/to/reference.png" --out "depth-run"
```

On Windows use `.depth-method-venv\Scripts\python.exe`. On platforms where PyPI tries to install CUDA packages for this CPU workflow, use the [official PyTorch CPU wheel selector](https://pytorch.org/get-started/locally/) to install the pinned torch version into that environment first, then install the requirements. On systems without a compatible wheel for the pinned torch release, try a supported native Python version or use an existing aligned map. Use the current app's normal tool permissions. If a download fails, distinguish unavailable network, certificate errors, and unsupported packages before retrying. `--offline` uses the cached model files.

The output directory must be new. Give each view its own run folder.

| File | Use |
| --- | --- |
| `reference.png` | Canonical image with EXIF orientation applied. Trace and compare using this copy. |
| `depth.png` | 8-bit preview for chat and annotation. Lighter is relatively nearer. |
| `depth-16.png` | Higher precision visualization using the same contrast mapping. |
| `depth.npy` | Unscaled relative predictions aligned to `reference.png`. Use for programmatic sampling. |
| `depth.json` | Model revision, image size, and preview mapping. |

Transparent references are composited on uniform grey for inference. The saved colour reference preserves transparency. The preview stretches the subject's 2nd to 98th percentiles when alpha supplies a subject mask, or the whole frame otherwise. Saturated whites and blacks in the preview can hide differences, so use raw samples when deciding which surface is ahead.

## Compare part interiors

Use a few visible rectangles inside each surface. Coordinates are in pixels from the upper left. Left and top are inclusive, and right and bottom are exclusive. These example coordinates are placeholders for the viewer's asset.

```sh
.depth-method-venv/bin/python "$SKILL_DIR/scripts/depth.py" sample "depth-run" \
  --region "front panel" 80 100 115 132 --region "rear shell" 200 120 230 151
```

Compare medians within the same view and note substantial overlap in the middle 50% ranges. Keep patches away from occluding edges, backgrounds, and highlights. Save a short parts table with the conclusion for each surface. For an outside depth map, check documentation and known overlaps for its polarity. If unknown, mark the order unverified until it can be established. Different image crops and lens corrections must be applied identically to both sources.
