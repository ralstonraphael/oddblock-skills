# Rigid connection and motion audit

Read before rigging rigid industrial mechanisms and again when validating motion. This is visual-mechanism consistency, not a structural, hydraulic, or safety certification.

## Declare the graph and local frames

List each rigid member, its parent, mesh-local length/broad/thin axes, and intended attachments. For every joint record both owning parts, local anchor points, axis, joint type, permitted motion, limits, and evidence/assumption status. Resolve all intended connections to a static or explicitly moving equipment root; do not leave a decorative pin or actuator endpoint unattached.

Classify pairs as pinned, sliding/rolling contact, telescoping, rigidly attached, intentional clearance, or unrelated. This is a closed accounting of intended connections, not a demand that every part touch every neighbor. Give each physical roller/pin one owner; shared stage junctions must not acquire coincident duplicates from independently generated stages.

For a local anchor `a` on member `A`, evaluate `world_a = world_matrix(A) * a`. Compare it with the corresponding anchor on `B`, not their object origins or bounding-box centers. Use the evaluated world transforms, including parents. Transform axes without translation and normalize them; check expected parallel/opposed direction as appropriate.

Rigid-member orientation needs a complete basis, not only a vector between endpoints. Record the length direction, axle/thin-section direction, and broad-section direction, then verify those mesh axes after the transform. A correct centerline with a 90-degree roll can put the broad plate sideways across neighboring layers. Check basis orthogonality/handedness and actual transformed primitive geometry; a quaternion that “tracks X” does not establish which face is broad.

## Mechanical invariants

| Assembly | Check over the full requested motion |
|---|---|
| Pin/hinge | Both pivot centers coincide within declared tolerance; axes align; visible pin spans the intended bearings/eyes without floating or crossing unrelated parts. Bosses/clevises belong to the appropriate rigid member. |
| Rigid leg/link | Anchor-to-anchor length and section scale remain constant. Mesh endpoints match declared anchors. No animated scaling to fake a rigid member's travel. |
| Scissor stage | Fixed ends remain fixed; roller/slider ends follow their assigned rail. Center hinge is shared; platform stays in the intended plane. Stage-to-stage couplings use the actual hinge structure, not duplicated loose rollers. |
| Layered/multistage scissors | Laterally staggered plates, bosses, pins, and adjacent stages retain clearance at the folded endpoint and throughout travel. Correcting section roll can reveal collisions that a sideways plate concealed. |
| Rail/roller | Wheel surface is tangent to the bearing surface and captured within the supported channel. Center-on-rail is not enough: a solid rail occupying the roller volume is a collision. Check track ends, flanges, roller width, and motion direction. |
| Hydraulic assembly | Barrel and rod remain rigid, coaxial, pinned at their declared ends; rod insertion remains positive and within the represented stroke. Check rod eye/clevis and barrel mounts, not only cylinder centerlines. |
| Wheel/caster | Axle and fork stay attached, wheel is tangent to floor, and roll follows signed travel around the declared axle. Caster swivel and wheel spin are separate degrees of freedom. |
| Pedal/control linkage | Pivot and contact arc match the observed mechanism. The operator's press direction must be down in the world frame for a downward foot stroke, not reversed by export axes. Pumping lift is coupled to strokes when shown; descent uses its own supported control behavior. |
| Hose/cable | Supported endpoints remain attached; represented length, bend/clearance, and routing stay plausible across travel. Do not stretch a rigid hose mesh between changing anchors. Use a verified deforming path or omit unresolved routing under the fidelity contract. |

Use a single mechanism parameter or consistent solver for dependent motion rather than unrelated easing curves. A pedal pumping beside a continuously rising platform may imply an unsupported lift law. If the actual displacement per stroke is unknown, label a coherent coupled demonstration as illustrative only when authorized, or omit that coupled animation.

For actuator-driven rotation, sample the full angle range before sizing the barrel/rod: the shortest or longest pin-to-pin distance may occur between endpoints. Verify positive insertion, available stroke, and the signed moment arm about the driven hinge. Reject an unintended dead-center or over-center reversal; where the intended mechanism calls for monotonic extension, check monotonicity rather than merely fitting both extreme poses. Use denser samples around extrema and record any intentional toggle behavior with its source.

For no-slip wheel roll, choose a signed axle unit vector `a`, outward ground normal `n`, and center velocity `v`. The tangential contact velocity `v + omega * cross(a, -radius*n)` should vanish in the rolling direction within tolerance. This checks **direction** as well as angle magnitude. Maintain quaternion hemisphere continuity between keys; test more than one revolution to expose sign-wrap pauses/reversals.

## Stable sampling procedure

1. Save or reconstruct the neutral transform state. For each clip, stop prior actions, clear their influence, restore the neutral state, evaluate time zero, and update the dependency/world matrices. Do not let one clip's ending pose become the next clip's unrecorded initial condition.
2. Sample clip endpoints, authored keys, a regular grid of intermediate frames, and **subframes between keys**. Include transitions around reversals and near minimum clearances. Increase density or use swept/narrow-phase tests where samples alone could miss a fast contact event.
3. Evaluate the entire intended connection graph at each sample, including both sides of a symmetric mechanism and every stage/cylinder. Measure position, axis, section orientation, rigid length/scale, contact/clearance, and floor errors. Tolerances must be declared in physical units and tied to scale, evidence, and compression precision—not enlarged just to make a defect pass.
4. Check independent degrees of freedom in relevant combinations, such as lift-low/lift-high at tilt-level/tilt-maximum, plus intermediate combination poses. Do not combine states forbidden by the source.
5. Repeat on the actual exported/compressed asset through its destination loader. Test isolated clips and switching order. Compare runtime endpoints and sampled trajectories with the source evaluation.

Bounding boxes are useful broad-phase candidates, not proof of contact or collision. Check suspect pairs using transformed primitives, closest surface distance, mesh intersections, cross-sections, or unobstructed diagnostic views. Distinguish a pin inside a bore and an intended clearance from unwanted penetration; avoid blanket parent-child exclusions that hide defects.

## Evidence and repair

Record each failed joint/pair, clip, time, measurement, tolerance, and an exposing view. Include the worst intermediate pose, not only attractive endpoint renders. Inspect side/front/underside and close-ups of rails, stage junctions, and cylinder mounts.

Repair the anchor graph, section basis, ownership, profile, or kinematic relationship causing the failure. Do not cover a gap with a larger sleeve or add unsupported hardware. Re-run all affected clips and combination poses after changes. A sampled audit must report its sample coverage and limitations; do not describe finite samples as a mathematical proof of collision-free continuous motion.

Report separate verdicts for connection consistency, clearance, motion semantics, and source fidelity. Correct endpoints and a zero-error file validator cannot substitute for any of these.
