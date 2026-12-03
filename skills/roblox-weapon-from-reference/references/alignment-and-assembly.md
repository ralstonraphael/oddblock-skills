# Alignment and connected assembly

Read for reference matching, floating components, straight barrels, seated projectiles, or clearance during motion.

## Use an explicit local frame

Represent each bore or guide by origin `o` and normalized forward axis `a`. Express the centers of its shaft, collars, muzzle opening, and barrel segments in the same weapon-local frame. Parent or construct dependent elements from these anchors.

For a center point `p`:

```
axial_position = dot(p - o, a)
radial_error = length((p - o) - a * axial_position)
angular_error = acos(clamp(dot(normalize(component_axis), a), -1, 1))
```

Choose positional and angular tolerances from asset scale and target screen size, and record them. Intended shared axes should be numerically identical where generated from the same anchor. Do not conceal a measurable tilt using a favorable camera.

Evaluate mesh endpoints and vertices transformed into the common frame. Object origins can be unrelated to a visible shaft's center. A bounding-box long axis is only a diagnostic; asymmetric spearheads and decorative fins can move the bounding-box center away from the shaft.

For multiple bores, define a separate centerline for each. Shafts should be parallel and occupy their own channels; do not force all of them onto the weapon body's centerline. A cluster's projectile pivot may sit between bores while each mesh retains its own local offset.

## Check seating and clearance

Project shaft endpoints and the barrel/guide interval onto the bore axis. Confirm the intended part of the shaft actually enters its matching guide, rather than merely stopping near the muzzle. For a circular opening, shaft radius plus radial error must fit the bore radius minus intended clearance. For a stylized polygonal opening, inspect its cross-section or mesh distance instead of assuming a circular fit.

The shaft passes through the opening; the wider spearhead may correctly remain outside it. If a concept uses an exposed rail, check the rail and retaining guides rather than inventing a closed bore.

Check the projectile's exit path, not only its loaded pose. Preserve enough clearance for tips, fins, or prongs to leave as intended. If the concept is ambiguous, choose a coherent stylized assembly rather than mechanically impossible interpenetration.

## Check intended contacts

For every intended contact pair, inspect the join in side and top views; use front or underside views where occlusion hides it. Modest concealed overlap is useful for static stylized assemblies, especially at stock/receiver and grip/receiver joins. Moving parts need deliberate clearance.

Bounding-box overlap is a cheap candidate check, not proof of mesh contact. Confirm suspect joins using actual transformed vertices, surface distance, cross-section, or an unobstructed view. Pay particular attention to:

- Both feet of a carry handle meeting the same rail plane.
- Grip top embedded in the receiver, with the trigger guard connected at its ends.
- Stock struts meeting the receiver and butt plate.
- Continuous barrel geometry between receiver and muzzle.
- Collars centered on the barrel instead of floating beside it.
- Pump supported by a guide tube along its full travel.
- Scope mounts touching the rail and supporting the scope.

Treat missing structure as missing structure. Increasing a decorative sleeve or adding bolts will not repair a missing barrel.

## Check motion in the same frame

Sample rest, maximum travel, and return poses. Compare the moving group's transform relative to the handle/body, so camera sway does not appear as alignment error. Confirm translation follows the intended rail and returns to the exact authored rest transform without accumulating offsets.

Check clearance at intermediate poses when a group rotates or follows a curved path. A valid start and end do not guarantee a collision-free transition.

## Compare without hiding defects

Use a consistent reference crop and camera framing. For a silhouette comparison, normalize scale and translation deliberately and note perspective differences; a raw pixel similarity percentage is not evidence of geometric correctness.

Useful views:

- Reference-like three-quarter: silhouette, color regions, distinctive details.
- Orthographic side: length ratios, missing structure, handle contact.
- Orthographic top: lateral offsets, stock/barrel straightness.
- Front along the bore: shaft centering, collar shape, channel spacing.
- Gameplay camera: clipping, apparent size, hand placement, readable motion.

For a family, use a labeled contact sheet for overall consistency and individual views for defects. Keep a short pass log with the mismatch, corrective change, and resulting inspection. Finish when the requested features match and the relevant checks pass; do not keep adding detail after acceptance.
