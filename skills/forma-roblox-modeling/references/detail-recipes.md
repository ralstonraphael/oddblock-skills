# Detail recipes

What turns a block-out into something that looks made. Each recipe is a separate small part sitting on the big one, so the strict build stays clean and each piece can get its own colour in Roblox. Every block here builds on forma 0.4.5.

Rule of thumb from building toy weapons for Roblox: three sizes of detail. Big shapes (the silhouette), medium bands and plates (break up long surfaces every ~1/4 of their length), and small bits (bolts, rivets, a decal) in clusters, not sprinkled evenly. Leave calm areas so the detail reads.

## Material macros (start every file with these)

```forma
def plastic(p) = p | mat("toy_yellow", color=(0.97, 0.73, 0.09), metallic=0.2, roughness=0.55) | smooth(angle=40)
def iron(p)    = p | mat("dark_iron", color=(0.29, 0.28, 0.27), metallic=0.6, roughness=0.5) | smooth(angle=40)
def steel(p)   = p | mat("steel_grey", color=(0.55, 0.56, 0.58), metallic=0.85, roughness=0.3) | smooth(angle=40)
def rubber(p)  = p | mat("grip_rubber", color=(0.08, 0.08, 0.09), roughness=0.9) | smooth(angle=40)
def glow(p)    = p | mat("neon_green", color=(0.55, 1, 0.1), emissive=(0.55, 1, 0.1)) | smooth(angle=40)
body = plastic(box(2, 0.5, 0.5) | bevel(vertical, 0.08, segs=3))
```

## Rounded blocks

`bevel(vertical, w, segs=2..3)` rounds the four edges that run along Z (for a part long in X, build it along Z, bevel, then `rot(0, 90, 0)`); `bevel(top_rim, w)` chamfers the top. A width of 10 to 20% of the smallest side reads as "toy" in Roblox; under 5% looks like a sharp CAD part.

## Rim rings on tubes and barrels

Bevel segments do not round the end of a cylinder. Sit a torus on the lip instead: same radius as the tube, minor radius 8 to 12% of it.

```forma
barrel = cyl(0.25, 2, axis=x, at=(1, 0, 0.5))
_lip   = torus(0.25, 0.03) | rot(0, 90, 0) | move(2, 0, 0.5)
muzzle_ring = _lip
bands  = cyl(0.27, 0.08, axis=x) | array(3, (0.5, 0, 0)) | move(0.4, 0, 0.5)
```

## Muzzle or bell made by turning

```forma
muzzle = revolve([(0.18,0),(0.32,0),(0.34,0.05),(0.30,0.35),(0.24,0.40),(0.18,0.40)], segs=32)
  | rot(0, 90, 0) | move(2, 0, 0.5)
```

## Rivets and bolts in rows

Instances cost one mesh no matter how many. Hex bolts are `cyl(..., segs=6)`.

```forma
_rivet = sphere(0.03, segs=10) | scale(1, 1, 0.5)
rivets = inst(_rivet, at=[(i*0.25 - 0.75, 0.26, 0.15) for i in range(7)], name="rivet")
_bolt  = cyl(0.05, 0.03, segs=6, axis=y)
bolts  = inst(_bolt, at=[(-0.8, 0.27, 0), (0.8, 0.27, 0)], name="bolt")
```

## Panel seams and recesses

A seam is a thin dark box sunk slightly into the surface; it sells "this is made of panels". A recess is `inset` with negative depth.

```forma
panel = box(1.2, 0.5, 0.4, at=(0, 0, 0)) | bevel(vertical, 0.04, segs=2)
seam  = box(0.012, 0.52, 0.42, at=(0.2, 0, 0)) | mat("seam_dark", color=(0.1, 0.1, 0.1), roughness=0.9)
hatch = box(0.4, 0.3, 0.2, at=(0, 0, 0.15)) | inset(top, 0.04, depth=-0.02)
```

## Glow strips

Thin boxes or tubes just proud of the surface, with an emissive material. In Roblox, set those parts to `Material = Neon` (the importer does not read emissive).

```forma
strip = box(1.0, 0.02, 0.05, at=(0, 0.255, 0.1)) | mirror(y) | mat("neon_green", color=(0.55,1,0.1), emissive=(0.55,1,0.1))
coil  = tube(bezier([(0.3,0.26,0.0),(0.5,0.4,0.2),(0.7,0.26,0.0)]), r=0.02) | mat("neon_green", color=(0.55,1,0.1), emissive=(0.55,1,0.1))
```

## Hazard stripes

Alternating slanted plates, one part per colour so Roblox gets two materials.

```forma
_stripe = box(0.08, 0.02, 0.3) | rot(0, 30, 0)
stripes_black  = box(0.08, 0.02, 0.3) | rot(0, 30, 0) | array(4, (0.2, 0, 0)) | move(-0.3, 0.26, 0) | mat("hazard_black", color=(0.05,0.05,0.05))
stripes_yellow = box(0.08, 0.02, 0.3) | rot(0, 30, 0) | array(4, (0.2, 0, 0)) | move(-0.2, 0.26, 0) | mat("hazard_yellow", color=(1,0.8,0.05))
```

## Grips and handles

Grip: a bevelled box tilted 10 to 20° back (`rot(0, -15, 0)`) with ridges from `array`. Handles and trigger guards: `arc_tube`. Carry handles: `arc_tube` with two small post cylinders.

```forma
grip    = box(0.22, 0.2, 0.75) | bevel(vertical, 0.06, segs=2) | rot(0, -15, 0) | move(-0.9, 0, -0.45)
ridges  = box(0.03, 0.22, 0.04) | array(5, (0, 0, -0.12)) | rot(0, -15, 0) | move(-0.8, 0, -0.2)
guard   = arc_tube(center=(-0.45, 0, -0.14), rx=0.2, rz=0.2, start=-180, end=0, r=0.03)
```

## Side-profile plates (stocks, blades, fins)

Draw the outline as points traced off the reference, extrude it to thickness, centre it on Y. Holes come free with `holes=`.

```forma
stock = extrude2d([(-2,0),(-0.6,0),(-0.6,0.3),(-1.6,0.25),(-2,0.45)], -0.1, 0.1) | bevel(vertical, 0.04, segs=3) | bevel(top_rim, 0.03, segs=2) | bevel(bottom_rim, 0.03, segs=2) | rot(90, 0, 0)
# bevel before the rot: vertical = the outline corners, top/bottom_rim = the side faces' edges (skip the rims if it has holes=)
```

## Bow limbs and other curved arms

```forma
limbs = tube(bezier([(1.6, -1.2, 0.2), (2.1, -0.6, 0.2), (2.2, 0, 0.2), (2.1, 0.6, 0.2), (1.6, 1.2, 0.2)]), r=0.06)
string = tube([(1.6, -1.2, 0.2), (0.9, 0, 0.2), (1.6, 1.2, 0.2)], r=0.012)
```

## Text and logos

`text3d("OB", height=0.2, depth=0.02)` then `rot(90, 0, 0)` to stand it on a side face. Keep it to a few characters; long text reads as noise at Roblox camera distances.

## Exploded views

Keep every piece a named part and give it a natural direction away from the body (barrel forward, magazine down, scope up). `scripts/render_studded.py model.glb out.png --explode 0.6` pushes every part outward from the centre for a parts-breakdown render.
