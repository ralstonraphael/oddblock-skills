# Build and validate in Blender

## Make an editable model

Use Blender's headless CLI if installed (`blender -b --factory-startup --python-exit-code 1 --python build.py -- …`) or use the user's existing Blender connection. Start with a new file, or use a named collection if the user asked to modify an existing scene. Preserve unsaved work and keep versioned `.blend` snapshots. Use absolute paths when calling Blender from an agent sandbox.

1. Lay out the projected silhouette, cutouts, axes, and named part landmarks from the aligned reference. Pick a provisional scale unless a dimension or target size was supplied. Use multiple views to constrain thickness if available. Record how hidden areas are inferred.
2. Fit a rough camera and blockout together. Use orthographic for true elevation drawings and perspective when parallel lines converge. Match aspect, camera roll, angle, and projected proportions using landmarks spread around the object. Keep pixel aspect square and disable render crop before measuring. Once registered, keep camera and resolution fixed while correcting geometry. If clear evidence warrants a camera change, rerender the previous best build at the new camera before comparing scores.
3. Rebuild the major volumes with named meshes, lofts, revolved profiles, curves, or genuinely thick profiles as appropriate. Put recesses, caps, and layers in the order supported by depth and overlaps. Infer the back from other views, likely construction, or plausible symmetry. Preserve separate objects and usable pivots for moving parts. On organic props, prioritize coherent volume and mesh continuity.
4. Add only details supported by the colour reference and relevant to the intended use. Treat highlights and painted trim as surface appearance unless other evidence shows a geometric edge. Match material colour under neutral light before matching dramatic reference lighting.

## Check the render from the original view

Render the object at the exact reference dimensions to an RGBA PNG with film transparency. Omit floors, environment objects, grids, and shadows from the silhouette pass. For an opaque reference, supply an aligned subject mask when you can isolate the silhouette reliably. Use white foreground and black background. Keep the original frame and any interior holes. The comparator also works without a reliable mask and supplies an overlay with the score omitted.

```sh
.depth-method-venv/bin/python "$SKILL_DIR/scripts/compare.py" \
  "depth-run/reference.png" "renders/v01-match.png" --out "review/v01"
# For an opaque reference append: --reference-mask "reference-mask.png"
```

Read `comparison.png` left to right as reference, render, 50% overlay, and silhouette diff when available. Red is missing from the render, blue is extra, and grey is overlap. `metrics.json` reports silhouette IoU as intersection divided by union. It measures the 2D outline from that camera. It can stay unchanged if an interior feature moves, and says nothing about the hidden side. Compare projected landmark centres and boundaries, colour assignments, and the expected front-to-back order separately. A high score cannot justify claiming exact 3D accuracy.

Inspect a side and a rear view plus a three-quarter view. Check the model's contact surfaces, occlusions, connections, topology, and seams. When a correction improves one angle and worsens another, keep the version supported by the stronger evidence and note the tradeoff. For a turntable, orbit a separate camera or rotate an asset parent around its centre so the comparison camera stays fixed. Check the entire rotation and supply the clip or frame sequence if requested.

If asked for a Roblox export, check part names, transforms, pivots, scale, axes, triangle count, and texture references before export. Reload the export locally to validate it when available. Publish or upload only when the user requests it.
