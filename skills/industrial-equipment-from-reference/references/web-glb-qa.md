# Web GLB delivery verification

Use the existing export and optimization skills for production mechanics. This reference owns the final-file evidence boundary.

## Contract before export

Confirm format, coordinate system, units, origin/grounding, node naming, required clips/endpoints, geometry/byte budgets, texture limits, allowed compression, and decoder support from the requested integration. For a glTF web equipment deliverable, use meters and Y-up; identify which physical footprint defines the root center. Preserve semantic nodes used for labels/hotspots even when merging static meshes would be smaller.

Keep a recoverable source and raw GLB. Bake unsupported constraints/drivers into exportable object transforms while preserving rigid members, articulation pivots, and independent clips. Query the installed exporter's supported options rather than assuming an old API or action/NLA recipe works unchanged.

Use supported PBR metallic-roughness factors or embedded textures. Procedural Blender shaders are not automatically portable. Verify baked maps and actual embedded image dimensions; no external URIs when a self-contained binary is required.

## Compression

Use the requested compression and a destination decoder that supports the actual extension variant. Record the compressor/version/flags. A requested meshopt pipeline does not authorize substituting Draco.

With gltfpack, confirm the installed flags for preserving semantic names, needed extras, and constant animation tracks; optimization may otherwise remove tracks that keep a non-active mechanism in its intended clip pose. Bound texture size and include a compatible texture transcoder only if the final file actually contains that texture format. Check decoded bounds and trajectories after quantization. Do not assume the source file's precision or triangle count describes the packed result.

## Three independent gates

1. **Structure and budgets:** run the Khronos glTF validator on raw and final files, then inspect final byte size, scene-instance triangle count, allowed extensions, embedded resources, image dimensions, PBR materials, node-name uniqueness, hierarchy, and required clips. Record errors, warnings, unsupported extensions, and tool versions. Zero errors with an unsupported extension is not exhaustive validation of its compressed payload.
2. **Decoded runtime behavior:** load the exact final bytes using the intended viewer engine and its real meshopt/texture decoders. Missing decoders, HTTP-only asset assumptions, or loader failures are delivery defects. Measure decoded vertex bounds, role-specific dimensions, equipment root, floor, clip endpoints, and the connection/motion invariants in `joint-audit.md`. Reset state between clips and inspect switching order. A source-scene test cannot replace this gate.
3. **Visual/source fidelity:** compare the decoded result and/or matched source render against the official photograph at the same angle, plus diagnostic front/side views when available. Measure the requested key ratios and state method/perspective limitations. Inspect connected geometry in motion. A runtime test does not prove photo accuracy, and an attractive screenshot does not prove correct motion.

For textureless plain PBR models, UV/bake checks may be not applicable rather than automatically failing; state that scope. Conversely, do not use a material-only pass to excuse unsupported parts or wrong section proportions.

When checking clipping in a supplied viewer, distinguish intersecting parts from camera near-plane cuts, viewport cropping, back-face visibility, and stale cached assets. Inspect the exact new binary at collapsed, extended and worst intermediate poses; fit the full motion bounds at the actual panel aspect ratio and test resizing/zoom limits. Use a content hash or equivalent cache invalidation after rebuilding. Camera changes cannot repair intersecting geometry.

## Reproducible evidence

Each report should identify the final file's SHA-256, tool versions, tested clip names/durations, sample times or sampling method, units/tolerances, measured extrema, failures, and unsupported checks. Mark old reports stale after any rebuild or recompression. Preserve raw-vs-packed comparisons when investigating export drift.

Keep separate statuses such as `technical_pass`, `mechanism_pass_with_limits`, `reference_partial`, or `unverified`; use definitions in the report, not an undifferentiated “PASS.” A demo can be technically correct while intentionally approximate. A strict manufacturer-grade asset remains blocked when its required fidelity evidence is absent.

The short per-product handoff should include product/configuration, source images, every applied dimension with unit/source, assumptions, endpoint values and timing status, triangle count, file size, tested binary hash, and links to relevant evidence. Do not claim a percentage match unless measured, “no intersections” from bounding boxes alone, or engineering certification from visualization checks.
