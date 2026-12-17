---
name: industrial-equipment-from-reference
description: Build or refine industrial equipment from manufacturer photos and specifications into web-ready animated GLB assets, with source provenance, rigid-mechanism checks, and final runtime verification. Use for reference-matched machinery and product configurator assets, not general sci-fi props or engineering certification.
---

# Industrial equipment from reference

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Deliver recognizable, source-traceable equipment whose visible assembly remains coherent through motion. Separate technical validity, mechanical consistency, and fidelity to manufacturer evidence; none proves the others.

## Scope and routing

Use the existing `blender-workflow-router` and its operating standard when available, then the phase specialists below. Read their instructions when that phase begins; do not load the entire stack at once. If absent in another environment, discover the available modeling/export tools and retain this workflow's evidence and verification gates. Do not assume machine-specific helper paths or MCP names.

| Phase | Existing owner |
|---|---|
| Manufactured geometry and source-angle blockout | `blender-hard-surface-modeling` |
| Moving assemblies and baked motion | `blender-rigging`, then `blender-animation` |
| Materials and visual comparison, when needed | `blender-material-authoring`, `blender-look-development` |
| Runtime budgets, GLB export, and visual verdict | `blender-asset-optimization`, `blender-export`, `blender-asset-qa` |

Preserve the open Blender file and dirty state; work in a recoverable copy or isolated scene. Asset work does not authorize installing tools, changing global skills, publishing a website, contacting a manufacturer, or submitting a quote. Reuse a supplied viewer only to the extent requested.

## Establish what the asset represents

Read [the evidence contract](references/evidence-contract.md) before collecting dimensions or building geometry. Adapt [the artifact manifest template](assets/artifact-manifest.template.json) into the task's deliverables; unknown values remain unknown, not zero or guessed.

Identify the exact product/configuration when possible, label each applied dimension by its physical role, and preserve source units and citations. Do not turn a family hero image into proof of an exact SKU. Generated breakdown images can help plan visible parts but cannot supply measurements, hidden mechanisms, options, or branding.

Respect the requested fidelity mode:

- **Strict:** missing required dimensions or conflicting identity stop the affected work for clarification. Continue safe research and independent, fully supported portions.
- **Authorized demo approximation:** proceed only after the user permits approximation; enumerate inferred geometry and illustrative timing. Label the model, manifest, and viewer accordingly. Do not silently downgrade a strict request.

## Build assembly before detail

Lock the published envelope and frame convention, then block all source-visible primary forms and intended connections. Compare the source angle and diagnostic front/side views before adding detail. Similar products may share generators, not unverified geometry or options.

Before rigging, read [the joint and motion audit](references/joint-audit.md). Define the rigid groups, pin/slider anchors, axes, section orientation, actuator endpoints, and allowed degrees of freedom. Derive connected components from shared anchors instead of separately placed approximations.

Prioritize source-supported structural information—leg profiles, channel rails, captured rollers, pivot bosses, pin ends, and clevises—over tiny fasteners or cosmetic seams. Do not add absent features to make a mechanism seem more plausible. If an essential connection is hidden and unresolved, use the fidelity gate above.

Plain supported PBR materials are acceptable for a small web asset. Project dimensions, naming, compression, and visible-material requirements take precedence over generic examples such as fixed bevel widths, greebles, prefixed node names, procedural wear, or Draco. Bake only the detail the requested asset actually needs.

## Animate and prove the mechanism

Use documented travel/angles for the endpoints. Keep observed behavior separate from assumed speed and control timing. A manually pumped or pushed product must not appear self-powered; a decorative pedal motion is not proof of a coupled lift mechanism.

Run the joint audit through endpoints, intermediate frames, and subframes, then inspect the views that expose the joins. Check coupled degrees of freedom in combination where relevant. A file validator and correct platform endpoint heights are not a mechanical pass. Fix the cause of disconnected, colliding, or incorrectly oriented members before surface polish.

## Verify the deliverable, not just Blender

Read [web GLB verification](references/web-glb-qa.md) for delivery. Preserve a source export, then test the exact final compressed binary in the intended runtime with its real decoder. Re-run dimensional, motion, joint, and floor checks after compression; hash-link the reports to the tested files.

Finish with the requested GLBs and a concise per-product README/manifest: product/configuration, images used, every applied dimension and source, assumptions, motion limits and timing status, triangles/bytes, and scoped verification results. Include same-angle comparison evidence and unresolved gaps. Claim a numerical photo-agreement threshold only when actually measured; do not describe an approved demo as manufacturer CAD or engineering-certified.
