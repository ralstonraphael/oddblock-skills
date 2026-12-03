# Example: shared build spec for three new legendary guns (decisions are made; do not re-decide)

Example spec: three legendary-tier guns for an underwater spear-gun game on Roblox. Copy the structure, swap in your own guns.
Style: LOW POLY, chunky and readable, flat colours, bevelled hard edges, but every real part in the
right place. No textures, no UVs, no bake. Better attention to placement than any gun in the game:
nothing floating, nothing clipping through, every part where a real weapon would have it.

## Frame
- Blender units = studs. +Z up, muzzle toward **+Y**, gun's right = +X. Barrel axis at x = 0.
- Origin (0,0,0) sits INSIDE the pistol grip at trigger height (this becomes the Roblox Handle).
- All objects: transforms applied, at the origin, no parents, no modifiers left unapplied.
- Headless only: `blender -b --factory-startup --python <script>`.
  Do NOT use the Blender MCP / GUI instance (another lane may be using it).

## Objects (exact names; `<G>` = the gun's code name below)
Every object carries custom properties: `material` (one of `SmoothPlastic`, `Metal`, `Neon`, `Glass`,
`Foil`), `color` ("r,g,b" 0-255), `role` (below). Roles:
- `SM_<G>_Body` role Body: the receiver/main shell (may be 2-3 objects: `SM_<G>_Body`, `SM_<G>_BodyTrim`, ...).
- `SM_<G>_Barrel` role Barrel (or the barrel cluster), concentric with the bore.
- `SM_<G>_Grip` role Grip: pistol grip containing the origin, with trigger + trigger guard (`SM_<G>_Trigger`).
- `SM_<G>_Stock` role Stock (if the design has one).
- `SM_<G>_Magazine` role Magazine: THE reload part. It leaves along a straight `ReloadVector` and must
  not intersect anything when moved 0.2/0.4/0.6/0.8 studs along it (BVH overlap test).
- `SM_<G>_Projectile` role Projectile: the loaded spear/bolt, ONE object, coaxial with the bore
  (error < 0.01), tip 0.6-1.2 past the muzzle plane. It is the only thing past the muzzle near the axis.
- `SM_<G>_Energy_<Name>` role Energy, material Neon: glowing strips/lenses (each its own object).
- `SM_<G>_Core` role Core, material Neon (or Glass shell `SM_<G>_CoreShell` + Neon core): the LIVING
  part, visible from the left side AND from first person (camera behind/above the grip looking +Y).
- `SM_<G>_AmmoPip1..4` role AmmoPip, Neon cubes 0.08-0.1, in a row along Y on the LEFT flank (-X), set
  in small bezels. Same Neon colour as the main energy colour.
- Mechanisms (what moves): role Mechanism plus custom props `mech_mode` (`Spin` | `Snap`), `mech_axis`
  "x,y,z", `mech_pivot` "x,y,z", `mech_angle` (degrees, Snap only). Spin = turns about its axis while
  firing (barrel cluster). Snap = swings open on reload and back (claws, covers).
- Anything else: role Trim / Detail (sights, carry handle, rails, vents, fins, bolts, rivets).

## Rules
- Triangle budget: <= 5,000 total, no object > 2,000. Bevel hard edges (1 segment, ~0.02-0.04).
  Cylinders 8-16 sides. Flat shading.
- No floating parts: every object touches or overlaps a neighbour (min distance < 0.015).
- Two-tone body + one trim metal + the energy colours (legendary tier look: two-tone + a living part).
- Silhouette must read from the side at 256 px: distinct front, receiver, grip, stock/back.
- Keep the area 0.25 studs above the receiver top over the grip clear-ish (first-person sightline)
  unless the design calls for a carry handle (Solarflare only).

## Export (copy exactly)
`bpy.ops.export_scene.fbx(filepath=..., use_selection=True, object_types={'MESH'}, global_scale=0.01,
apply_unit_scale=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', use_custom_props=True)`
(FACE, not OFF: OFF ships every surface faceted. See reference-match-loop.md section 4.)
-> `<work>/<G>/export/<G>.fbx`.

`<work>/<G>/export/manifest.json` (Blender coordinates):
```
{ "gun": "<Display Name>", "code": "<G>", "tris_total": n, "bbox": {"min":[..],"max":[..],"size":[..]},
  "parts": { "<object name>": {"center":[x,y,z] (world bbox centre), "size":[x,y,z], "tris": n,
             "material": "...", "color": [r,g,b], "role": "...", "mech": {mode, axis, pivot, angle}?} },
  "points": { "Muzzle":[..], "Bore1":[..], ..., "OffHand":[..], "MagazineSeat":[..], "ReloadVector":[..],
              "CoreFX":[..], "ProjectileFX":[..] (projectile tip), "EyeFX":[..]? },
  "checks": { ...each rule above: value + pass bool... }, "problems": [] }
```

## Previews (Workbench engine, flat colour from the object's `color`, cavity + shadow + outline on,
1400x900 PNG, transparent off, mid-grey background) into `<work>/<G>/prev/`:
`side.png` (from -X, the left flank), `front34.png`, `rear34_top.png`, `fp.png` (first person: camera
0.25 behind and 0.45 above the grip looking +Y down the gun). Then one `sheet.png` (2x2) of those.

## Report back (keep it short, under 25 lines)
Paths, tris total, bbox, points, any check that did not pass and why. Do not paste code.
Token target: under 150k. No simulations, no test harnesses beyond the checks above.

---------------------------------------------------------------------------------------------------
## The three guns

### 1. Solarflare (code `Solarflare`) - plasma ray minigun
Bbox target: 1.55 (X) x 6.0 (Y) x 1.95 (Z). Heavy, front-heavy, held at the hip.
- Rear: boxy chamfered **reactor housing** (charcoal) behind the grip; on top of it a horizontal
  cylindrical **plasma reactor** (the Core): a Glass shell cylinder (axis along Y, r 0.26, len 0.9) with a
  white-hot Neon inner core (255,245,230) and two orange Neon rings (255,120,30) around it, gold clamp
  bands at both ends. Visible from the side and from first person.
- Middle: receiver block with orange painted side panels, heat-sink fins on top (5 thin plates), a
  big **carry handle** (charcoal, gold bolts) bridging the receiver top.
- Front: **six-barrel accelerator cluster** (role Mechanism, `mech_mode` Spin about the bore axis) from
  y ~1.0 to 4.6: six barrels r 0.07 on a circle of r 0.27 around the axis, three clamp rings, and in
  the centre an **emitter tube** ending in a Neon lens ring at the muzzle (the ray comes out of the
  centre). Make the barrels + clamps ONE object `SM_Solarflare_Barrels` (the spinning part); the
  centre emitter is `SM_Solarflare_Barrel` (static). Orange Neon heat glow inside the last 0.4 of each
  barrel as one object `SM_Solarflare_Energy_HeatTips`.
- **Shroud** around the rear half of the cluster with vent slots showing orange Neon underneath.
- **Front vertical grip** under the shroud (OffHand point there).
- **Magazine** = a plasma CELL: a chunky box on the LEFT side of the receiver with a Neon window
  (orange), ReloadVector (-1,0,-0.3) normalised.
- Projectile `SM_Solarflare_Projectile`: a plasma slug, capsule-ish, 0.16 thick x 1.4 long, Neon orange
  (255,110,30), sitting in the emitter, tip 0.8 past the muzzle. Plus `SM_Solarflare_Energy_SlugCore`
  thin white Neon core inside the slug's front half.
- Colours: charcoal (44,46,54), gunmetal (88,92,104), burnt orange paint (226,92,28), brass/gold trim
  (255,186,72). Neon: white-hot (255,245,230), plasma orange (255,120,30), red (255,48,40) used on the
  reactor ring ends and the heat tips' outer band.
- Points: Muzzle = centre of the lens; Bore1..6 = the six barrel tips; OffHand; MagazineSeat;
  ReloadVector; CoreFX = reactor centre; ProjectileFX = slug tip.

### 2. Tempest Rail (code `TempestRail`) - storm railgun
Bbox target: 1.05 x 6.2 x 1.65. Long, sleek, sniper-like.
- Two parallel **rails** (top and bottom, silver steel (196,204,216)) running y 1.0 -> 5.8 with a 0.18
  gap between them on the bore axis; inside faces carry cyan Neon strips (`SM_TempestRail_Energy_Rails`,
  (90,220,255)). Four **capacitor coil rings** (navy with gold edge) clamp the rails along their length.
- Receiver: navy (24,40,72) angular shell, silver trim, a **storm cell** on top-rear (the Core): a
  cyan Neon sphere r 0.16 inside a 4-bar gold cage (cage = `SM_TempestRail_CoreCage`, Metal), with a
  violet Neon ring (160,110,255) around its equator.
- Skeleton **stock** (navy + silver) with a cheek pad.
- **Magazine** = a capacitor battery inserted from below in front of the grip, with three violet Neon
  charge bars on its side, ReloadVector (0,0,-1).
- Two small **rail-tip prongs** at the very front of each rail (forked like a tuning fork), silver.
- A low **optic** (short tube, navy, cyan Neon lens on the back) on the receiver top.
- Projectile `SM_TempestRail_Projectile`: a long slim spear (shaft 0.05 thick, length 2.2, silver)
  with a cyan Neon three-blade head; it rides in the rail gap, tip 1.0 past the muzzle (the rail tips).
- Points: Muzzle (between the rail tips on the axis), OffHand (under the front coils), MagazineSeat,
  ReloadVector, CoreFX (storm cell), ProjectileFX.

### 3. Krakenhook (code `Krakenhook`) - abyssal tentacle launcher
Bbox target: 1.45 x 5.4 x 1.75. Organic-mechanical: a squid's mantle turned into a speargun.
- Body: a tapered **mantle** shell (deep purple (62,30,92) over a plum underside (118,58,146)),
  with ridged armour plates along the top and three **bioluminescent spots** per side (teal Neon
  (40,255,200), `SM_Krakenhook_Energy_Spots`).
- Muzzle: **four curling tentacle claws** around the bore (top, bottom, left, right), each 3 tapered
  segments curling slightly inward, suction-cup bumps on the inner faces (simple flattened cylinders).
  Each claw is its own object `SM_Krakenhook_Claw_T/B/L/R`, role Mechanism, `mech_mode` Snap,
  pivot at its root ring, axis perpendicular to the bore, angle 28 (they open outward on reload).
  The claws stay clear of the bore line (the projectile passes between them).
- **Ink sac** (the Core): a Glass bulb (plum, translucent) under the barrel in front of the trigger,
  with a magenta Neon (255,60,200) inner core. It is ALSO the magazine? No: it is the Core only.
- **Magazine** = a coiled-tentacle **drum** on the right side (a torus-like coil, plum with teal Neon
  rim), ReloadVector (1,0,-0.2) normalised.
- Grip wrapped with three ridged rings (plum), trigger + guard dark (40,30,50). Short organic stock that
  ends in a fin.
- Projectile `SM_Krakenhook_Projectile`: a barbed hook spear: dark shaft (40,30,50) 0.06 thick, a
  three-barb head in teal Neon, tip 0.7 past the muzzle plane (the claw roots).
- Colours: deep purple, plum, bone-white trim (232,224,210) on claw tips and plate edges.
  Neon: teal (40,255,200), magenta (255,60,200).
- Points: Muzzle (centre of the claw ring), OffHand, MagazineSeat, ReloadVector, CoreFX (ink sac),
  ProjectileFX.
