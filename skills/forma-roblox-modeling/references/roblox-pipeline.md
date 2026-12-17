# From Forma to Roblox Studio

## 1. Export

```bash
forma eval --strict --scene --out model.glb model.forma
blender -b --factory-startup --python-exit-code 1 -P scripts/glb_to_fbx.py -- model.glb model.fbx
```

The FBX keeps one mesh per named Forma part, with its material name. `glb_to_fbx.py` exports Y-up, -Z forward (what Roblox expects) with face smoothing from the GLB normals.

## 2. Import

Studio: **Avatar / Home → Import 3D** → pick the FBX → keep "Import as a single model" on → Import. The model lands in Workspace with one MeshPart per Forma part.

Measure a known dimension in Studio. If the scale is wrong, multiply the current model scale by the intended length in studs divided by the measured length. For example, a model measuring 400 studs that should be 4 studs needs a factor of 0.01. Leave a correctly sized import unchanged. Check the result against a player or another known object.

## 3. Colours and materials

The importer does not reliably carry colours. Set them by part name, which is why naming in Forma matters:

```lua
local m = workspace:FindFirstChild("model")  -- Replace with your imported model name.
assert(m and m:IsA("Model"), "Select a valid imported model")
local LOOK = {
	-- name contains = {Color3, Material}
	gunmetal = {Color3.fromRGB(77, 82, 89), Enum.Material.SmoothPlastic},
	grip     = {Color3.fromRGB(20, 20, 23), Enum.Material.SmoothPlastic},
	neon     = {Color3.fromRGB(140, 255, 26), Enum.Material.Neon},
	glow     = {Color3.fromRGB(140, 255, 26), Enum.Material.Neon},
}
for _, p in m:GetDescendants() do
	if p:IsA("MeshPart") then
		for key, look in LOOK do
			if string.find(string.lower(p.Name), key) then
				p.Color, p.Material = look[1], look[2]
			end
		end
	end
end
```

For the studded toy look in game, put a `Texture` on each face of the big parts with a stud image (Roblox's own stud decals in the Toolbox, or your own) at `StudsPerTileU/V` about 1 to 1.5, and `Transparency` around 0.5 so the part colour shows through. Keep it soft: a harsh stud texture fights the shape.

## 4. Make it a tool or prop

- **Weld** every part to one main part (`WeldConstraint`s) and set that as `PrimaryPart`. For a `Tool`, the main part is named `Handle`.
- **Collisions:** weapons held by players: `CanCollide = false`, `Massless = true`, `CollisionFidelity = Box` on small parts. World props: `Hull` for the big shapes, `Box` for the rest. `PreciseConvexDecomposition` only when players must walk inside a shape.
- **Pivots:** set the model's pivot where the hand goes (`m.WorldPivot` / the Pivot tool). For moving parts (a slide, a drum, a lid), keep that piece a separate Forma part and rotate its `Motor6D` or `CFrame` around the hinge point you placed in Forma.
- **Muzzle point:** add an `Attachment` named `Muzzle` at the barrel tip; projectiles and VFX spawn from it, pointing along the part's look direction (Forma +X).

## 5. Budget

Roblox caps a MeshPart at 20,000 triangles; phones want far less per tool (aim under 5,000 for a held weapon). `forma eval` prints faces per part. Use `decimate(0.5)` on high-segment round parts and lower `segs` on things the camera never sees up close.
