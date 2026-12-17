---
name: depth-method
description: Generate local Depth Anything V2 maps from a reference image and use visible depth, traced outlines, and colours to build and check editable Blender props or original Roblox assets. Use when asked for the Depth Method, a reference depth map, or a depth-guided Blender match.
---

# Depth Method

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Use the colour reference for contours, landmarks, and materials. Use relative depth for the ordering and relief of visible surfaces. A single view leaves thickness, hidden surfaces, scale, and sometimes camera angle ambiguous.

## Start in the chat

1. Locate the user's attached image as a readable local file. If this session exposes the attachment only to vision, ask for its local path. Keep the original intact. For a contact sheet, select a single view per estimation run and record any crop. Keep extra views for modeling and validation.
2. Run the [local depth workflow](references/depth.md) with the bundled script. It downloads the official Small checkpoint on first use and runs inference on the machine executing the agent. A depth-only request ends once you show the aligned original and preview with the near/far legend. If the user supplies an existing depth map, verify its alignment and convention before using it.
3. For a model, follow [the Blender workflow](references/blender.md). Inspect the reference and depth together, make a parts plan, match the camera, build editable volume, and then iterate using rendered comparisons.

## Read the map before building

- In the bundled map, lighter means the model predicts a nearer visible surface. Sample several interior patches per part using `depth.py sample`. Prefer consistent ordering across patches and overlap cues over any one pixel. Treat overlapping ranges and contradictions as uncertain.
- Trace the outer contour and key internal boundaries in the same pixel coordinate frame. Record each major part's bounds, depth ordering, shape, base colour, and its connection to neighbouring geometry. Measure straight from the colour reference. Use material swatches as estimates because lighting shifts sampled colours.
- Check whether depth edges agree with visible occlusions. Reflections, transparent areas, stylized shadows, very thin parts, and busy backgrounds can mislead the estimator. If a prediction conflicts with a clear contour or another provided view, use the stronger evidence and record the discrepancy.
- Treat each map as its own relative scale. Carry depth order into modeling decisions such as a cap sitting ahead of its mount or a panel being recessed. Use side views or known dimensions for thickness and scale when available.

## Verify and deliver

- Lock camera framing after fitting it. Render at the aligned reference resolution. Run the bundled comparator to produce the overlay and, when both masks are available, intersection over union (IoU) and a silhouette diff. Review internal landmarks and part relationships alongside the silhouette.
- Preserve each useful iteration. Fix the largest visible mismatch, rerender, and keep the best build supported by the evidence. Inspect side, rear, and three-quarter views for thickness, floating parts, bad intersections, and implausible hidden geometry.
- Deliver the aligned reference, depth preview, editable `.blend`, final comparison, and off-angle views for a full build. Provide a full rotation if requested. Include the highest-impact assumptions and any unresolved mismatch. For a Roblox deliverable, export the requested format locally and report whether Studio import was actually checked.
- If local inference fails, name the blocker and give the user the option to supply an aligned depth map or proceed using the colour reference alone. If Blender is unavailable after the map is made, deliver the map and parts plan with the build marked pending.
