--[[
	build_scaffold.lua -- starting point for a blocky rigged creature.

	Run in Studio Edit on a test place. Change MODEL_NAME for each version.

    Build into ServerStorage. It runs no physics, so unanchored parts stay exactly
	where you put them and the stored asset is never in a temporary state.

	Replace the CONFIG block and the two geometry tables. The helpers below are the
	reusable part -- particularly motor(), which is where the pivot math lives.
]]

local ServerStorage = game:GetService("ServerStorage")

-- ============================================================
--  CONFIG
-- ============================================================

local MODEL_NAME  = "MyCreature"
local FOLDER_NAME = "RigExamples"          -- created under ServerStorage if missing

local PALETTE = {
	BODY   = Color3.fromRGB(19, 74, 199),
	DARK   = Color3.fromRGB(13, 17, 36),
	ACCENT = Color3.fromRGB(250, 188, 20),
	LIGHT  = Color3.fromRGB(240, 242, 238),
}

-- ============================================================
--  HELPERS  (reusable -- this is the part worth copying)
-- ============================================================

local folder = ServerStorage:FindFirstChild(FOLDER_NAME)
if not folder then
	folder = Instance.new("Folder")
	folder.Name = FOLDER_NAME
	folder.Parent = ServerStorage
end

local existing = folder:FindFirstChild(MODEL_NAME)
assert(not existing, "Choose a new MODEL_NAME to keep the previous rig intact")

local model = Instance.new("Model")
model.Name = MODEL_NAME

--[[ opts: rot (CFrame), transparency (number), massless (boolean, default true) ]]
local function part(name, size, pos, color, opts)
	opts = opts or {}
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = CFrame.new(pos) * (opts.rot or CFrame.identity)
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.Anchored = false
	p.CanCollide = false
	p.Massless = (opts.massless ~= false)
	p.Transparency = opts.transparency or 0
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = model
	return p
end

--[[
	THE IMPORTANT ONE.

	`pivot` is a world-space point where the two pieces physically meet -- a neck, a
	hip, a fin base. Deriving BOTH C0 and C1 from that single point is what makes the
	joint rotate about the seam with no gap at any angle. A Motor6D left at its default
	C0/C1 pivots about a part centre instead, which is what tears rigs apart.
]]
local function motor(name, part0, part1, pivot)
	local pivotCF = CFrame.new(pivot)
	local m = Instance.new("Motor6D")
	m.Name = name
	m.Part0 = part0
	m.Part1 = part1
	m.C0 = part0.CFrame:Inverse() * pivotCF
	m.C1 = part1.CFrame:Inverse() * pivotCF
	m.Parent = part1                      -- convention: joint lives in the driven part
	return m
end

--[[
	SEAM -- place a child segment so it OVERLAPS its parent, and return the pivot.

	This is the single highest-value helper here. Seven of the eight creatures in this
	set were first built with butt-joined segments and every one had to be retrofitted:
	a yawed segment's outer corner swings away along the body by halfWidth*sin(theta),
	so a butt joint opens a real hole at any bend worth animating.

	Direction matters. The extension must be hidden, so it is the SMALLER part that
	reaches into the larger one -- which is not always the child. Where a head is wider
	than the body behind it, the BODY extends forward into the head, never the reverse.

	    local pivot = seam(Body01, Body02, "Z", 3)
	    motor("Body02Joint", Body01, Body02, pivot)

	Returns the pivot at the middle of the overlap, which is where the hinge belongs.
]]
local function seam(parent, child, axis, overlap)
	local function lo(p) return p.Position[axis] - p.Size[axis] / 2 end
	local function hi(p) return p.Position[axis] + p.Size[axis] / 2 end
	local childIsAfter = child.Position[axis] > parent.Position[axis]

	-- grow whichever part is smaller in cross-section, so the extension stays buried
	local cross = (axis == "Z") and "X" or "Z"
	local growChild = child.Size[cross] <= parent.Size[cross]
	local mover = growChild and child or parent
	local toward = growChild == childIsAfter

	local currentFace = toward and lo(mover) or hi(mover)
	local target      = toward and (hi(growChild and parent or child) - overlap)
	                            or (lo(growChild and parent or child) + overlap)
	local grow = toward and (currentFace - target) or (target - currentFace)
	if grow > 0 then
		local newLo = toward and (currentFace - grow) or lo(mover)
		local newHi = toward and hi(mover) or (currentFace + grow)
		local size, pos = mover.Size, mover.Position
		mover.Size = Vector3.new(axis=="X" and newHi-newLo or size.X,
		                         axis=="Y" and newHi-newLo or size.Y,
		                         axis=="Z" and newHi-newLo or size.Z)
		mover.CFrame = CFrame.new(axis=="X" and (newLo+newHi)/2 or pos.X,
		                          axis=="Y" and (newLo+newHi)/2 or pos.Y,
		                          axis=="Z" and (newLo+newHi)/2 or pos.Z)
	end

	local a = childIsAfter and hi(parent) or lo(parent)
	local b = childIsAfter and lo(child)  or hi(child)
	local mid = (a + b) / 2
	local base = child.Position
	return Vector3.new(axis=="X" and mid or base.X,
	                   axis=="Y" and mid or base.Y,
	                   axis=="Z" and mid or base.Z)
end

--[[
	MIRRORED PAIRS -- the sign rule that catches everyone, in one place.

	Two parts pointing opposite ways respond to the SAME rotation by moving in OPPOSITE
	directions. So whether you want them to move together or apart decides the sign, and
	the answer flips depending on which you want:

	    upper + lower fins folding back      same direction  -> OPPOSITE signs
	    dorsal + anal paddles sculling       same direction  -> OPPOSITE signs
	    split tail lobes flaring             apart           -> OPPOSITE signs
	    pectorals tucking toward the tail    same direction  -> OPPOSITE signs
	    pectorals rowing (one fore one aft)  apart           -> SAME sign

	Nothing errors when this is wrong -- every gap still measures zero. Only the
	direction is wrong, which is why it ships by accident. Verify by measuring the two
	parts' displacement along the axis you care about and comparing signs.
]]
local function mirrored(angleRad, moveTogether)
	return angleRad, moveTogether and -angleRad or angleRad
end

local function weld(section, decoration)
	local w = Instance.new("WeldConstraint")
	w.Name = decoration.Name .. "Weld"
	w.Part0 = section
	w.Part1 = decoration
	w.Parent = decoration
	return w
end

-- ============================================================
--  SECTIONS  (each may animate -- joined with Motor6D)
-- ============================================================
--
-- Forward is -Z: CFrame.lookAt points -Z along travel, so head at negative Z,
-- tail at positive Z. Verify against how the place moves its existing creatures.

local Root   = part("Root",   Vector3.new(4, 4, 4),   Vector3.new(0, 0, 0),  PALETTE.BODY,
	{transparency = 1, massless = false})           -- Root carries the assembly mass
local Body01 = part("Body01", Vector3.new(9, 22, 8),  Vector3.new(0, 0, -2), PALETTE.BODY)
local Head   = part("Head",   Vector3.new(8.5, 18, 8),Vector3.new(0, 0.5, -10), PALETTE.BODY)
local Tail01 = part("Tail01", Vector3.new(4.5, 8, 5), Vector3.new(0, 0, 11.5), PALETTE.ACCENT)

model.PrimaryPart = Root

-- seam() gives each joint its overlap AND its pivot in one call. Three studs covers a
-- 35 degree bend on a body this wide; check with scripts/proportion_check.lua.
local headPivot = seam(Body01, Head, "Z", 3)
local tailPivot = seam(Body01, Tail01, "Z", 3)
motor("RootJoint", Root, Body01, Vector3.new(0, 0, 0))
motor("HeadJoint", Body01, Head, headPivot)
motor("Tail01Joint", Body01, Tail01, tailPivot)

-- ============================================================
--  DECORATION  (never animates alone -- WeldConstraint)
-- ============================================================

local deco = {
	{Head, part("Eye", Vector3.new(0.9, 3, 2), Vector3.new(-4.45, 1.8, -12), PALETTE.LIGHT)},
	{Head, part("Eye", Vector3.new(0.9, 3, 2), Vector3.new( 4.45, 1.8, -12), PALETTE.LIGHT)},
}
for _, entry in ipairs(deco) do weld(entry[1], entry[2]) end

-- ============================================================
--  HITBOX  (gameplay volume, separate from visual geometry)
-- ============================================================
--
-- Check what the place's code expects this to be called before renaming it.

local Hitbox = part("Hitbox", Vector3.new(16, 46, 44), Vector3.new(0, 6.6, 1.8),
	Color3.fromRGB(163, 162, 165), {transparency = 1})
weld(Root, Hitbox)

local controller = Instance.new("AnimationController")
controller.Name = "AnimationController"
controller.Parent = model
local animator = Instance.new("Animator")
animator.Name = "Animator"
animator.Parent = controller

model.Parent = folder

local _, size = model:GetBoundingBox()
return string.format("Built %s -- bounding box %.1f x %.1f x %.1f",
	MODEL_NAME, size.X, size.Y, size.Z)
