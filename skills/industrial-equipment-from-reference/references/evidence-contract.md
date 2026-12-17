# Evidence contract

Use this reference to decide what can be modeled and what must remain unresolved. The artifact manifest template is a data scaffold, not a source of dimensions or default authorization.

## Identity and sources

Record manufacturer, product family, chosen SKU/configuration, and confidence that each image depicts that configuration. A parts diagram or photo from a related model supports only the features demonstrably shared; it does not establish matching dimensions or actuator count. Separate application photos, maintenance poses, and normal operating poses.

For each source retain URL or supplied path, title, revision/date when present, retrieval date, PDF page/table row or video timestamp, local artifact path, and preferably SHA-256. Use official published sources or user-supplied evidence. Do not invent download URLs, sign in, buy CAD access, or contact people merely because public geometry is unavailable.

Resolve conflicts explicitly. Prefer the applicable configuration's dimensional specification over apparent photo proportion, but do not silently combine incompatible revisions or choose an arbitrary SKU. Record the competing values, selected source, and reason; ask when the choice materially changes the requested product. A manufacturer-linked CAD file can establish geometry only after its identity, units, and configuration are checked.

## Dimension ledger

Each applied dimension needs:

- Physical role and affected part(s): platform, usable pan, overall footprint, base, lowered platform-top elevation, raised elevation, travel, angle, wheel diameter, section thickness, or pivot offset.
- Original value and unit, converted value and unit, and conversion/derivation where applicable.
- Evidence class: `published`, `supplied_cad`, `photo_inference`, or `demo_assumption`; use `unknown` for a required value not yet established.
- Source IDs and precise locator, or the authorized assumption and its rationale.

Raised elevation, travel, and overall height are not interchangeable. Platform size is not automatically base size or complete footprint. Identify whether a dimension is nominal, usable, external, or configuration-dependent. Capacity/power are product facts, not a license to infer frame thickness or add motors/batteries.

Keep measured envelopes separate from estimated internal construction. A ledger extracted from a generated mesh describes the model; it does not become manufacturer evidence because it has many decimal places. Preserve original precision and avoid false certainty.

## Fidelity mode

**Strict mode:** required missing dimensions, unknown functional joint layout, or unresolved identity remain blockers for the affected geometry. Say exactly what evidence is missing and what can still be completed. Do not guess merely to avoid asking.

**Demo mode:** record the user's authorization and its bounds. State which envelope dimensions remain published and which sections, pivots, actuator strokes, hidden faces, or timings are inferred. Do not label every number “approximate” if some are directly documented; do not label every number “specified” because the overall envelope is documented.

Generated component breakdowns are planning illustrations only. Never use their invented holes, controls, pins, colors, or proportions as manufacturer evidence. Do not substitute generated art for a missing front/side photograph while claiming a measured photo match.

## Motion evidence

Record separately:

- Documented extreme positions and permitted combinations.
- Observed direction, articulation sequence, manual/powered actuation, and portability.
- Documented speed/cycle time, if any.
- Illustrative timing, transport distance, pump-to-height law, or other authorized demo assumptions.

Videos establish only what is actually visible for the identified configuration; cite timestamps. Do not infer a precise hydraulic circuit, pedal ratio, hidden pivot, or operating speed from a family marketing video. A maintenance chock shown engaged should not remain engaged in a normal lift animation; only model a stowed position when supported or explicitly disclosed as a permitted approximation.

## Manifest use

Copy `assets/artifact-manifest.template.json` into the output package and fill or remove illustrative records. Null means unresolved/not measured; it never means zero. Replace empty identifiers with stable product/source/part IDs. Keep paths relative to the manifest and avoid machine-specific paths.

The template records a delivery contract, source-backed dimensions, assumptions, connection graph, clips, and evidence. Adapt it to the requested products rather than forcing a schema onto an existing integration. Do not treat an `unverified` check or absent report as a pass. Set final artifact hashes and verification status only after testing the final bytes.
