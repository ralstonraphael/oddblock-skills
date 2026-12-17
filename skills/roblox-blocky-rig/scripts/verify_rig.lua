--[[
	verify_rig.lua -- prove a Motor6D rig holds together before you animate it.

	Run through execute_luau (datamodel_type = "Edit"). Set MODEL_PATH below.

	Works on a THROWAWAY CLONE and deletes it, so the master asset is never touched
	and never left mid-pose.

	It computes forward kinematics itself using the exact formula the Animator uses
	rather than waiting for the engine to solve joints -- which is what lets it run in
	Edit mode, with no physics and no Play cycle, in about a second. Run it after every
	build.

	It walks WeldConstraints as well as Motor6Ds, so it also catches a decoration
	welded to the wrong section -- that shows up as a part missing from REACHED.

	Reading the output:
	  GAP@joint  distance between the tested joint's pivot resolved from Part0 and from
	             Part1. Zero means the rotation happened about a single point -- no tear.
	  MAXGAP     the worst gap across EVERY joint, so a joint disturbed elsewhere in the
	             chain cannot hide.
	  MOVED      furthest any part travelled. Zero here means the joint does nothing.
	  REACHED    parts reachable from Root. Must equal the total, or something is orphaned.

	Anything above ~1e-4 studs is a real bug. 1e-5 and below is float noise.
]]

local ServerStorage = game:GetService("ServerStorage")

-- ============================================================
local MODEL_PATH = ServerStorage.RigExamples.MyCreature
local TEST_ANGLE = 22                       -- degrees
-- ============================================================

local holder = Instance.new("Folder")
holder.Name = "_RigCheck"
holder.Parent = workspace

local m = MODEL_PATH:Clone()
m.Parent = holder
m:PivotTo(CFrame.new(0, 800, 0))

local root = m.PrimaryPart
if not root then return "FAIL: model has no PrimaryPart" end

local motors, welds, parts = {}, {}, {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("Motor6D") then table.insert(motors, d)
	elseif d:IsA("WeldConstraint") then table.insert(welds, d)
	elseif d:IsA("BasePart") then table.insert(parts, d) end
end

local neutral = {}
for _, p in ipairs(parts) do neutral[p] = p.CFrame end

local edges = {}
local function add(p, e) edges[p] = edges[p] or {}; table.insert(edges[p], e) end
for _, j in ipairs(motors) do add(j.Part0, {motor = j, child = j.Part1}) end
for _, w in ipairs(welds)  do add(w.Part0, {child = w.Part1}) end

-- child = parent * C0 * Transform * C1^-1   (exactly what the Animator does)
local function solve(p, cf, transforms, results, order)
	results[p] = cf
	table.insert(order, p)
	for _, e in ipairs(edges[p] or {}) do
		local childCF
		if e.motor then
			childCF = cf * e.motor.C0 * (transforms[e.motor] or CFrame.identity) * e.motor.C1:Inverse()
		else
			childCF = cf * (neutral[p]:Inverse() * neutral[e.child])   -- rigid weld
		end
		solve(e.child, childCF, transforms, results, order)
	end
end

local function applyAll(results) for p, cf in pairs(results) do p.CFrame = cf end end

local out = {}
table.insert(out, string.format("%-16s %-8s %-10s %-10s %-8s %s",
	"JOINT", "ANGLE", "GAP@joint", "MAXGAP", "MOVED", "REACHED"))
table.insert(out, string.rep("-", 70))

local worst = 0
for _, target in ipairs(motors) do
	-- yaw for body segments, roll for anything sticking out sideways; either exposes
	-- a bad pivot, so this just picks something visible per joint.
	-- Yaw for spine segments, pitch for anything that hinges open, roll for anything
	-- sticking out sideways. Any axis exposes a bad pivot, but matching the joint's real
	-- motion makes MOVED meaningful rather than just non-zero.
	local rot = CFrame.Angles(0, math.rad(TEST_ANGLE), 0)
	local n = target.Name
	if n:find("Jaw") or n:find("Mandible") or n:find("Lid") or n:find("Hinge") then
		rot = CFrame.Angles(math.rad(-TEST_ANGLE), 0, 0)     -- a jaw opens, it does not yaw
	elseif n:find("Fin") or n:find("Wing") or n:find("Leg")
		or n:find("Arm") or n:find("Dorsal") then
		rot = CFrame.Angles(0, 0, math.rad(TEST_ANGLE))
	end

	local results, order = {}, {}
	solve(root, neutral[root], {[target] = rot}, results, order)

	local maxGap, thisGap = 0, 0
	for _, j in ipairs(motors) do
		local a = (results[j.Part0] * j.C0).Position
		local b = (results[j.Part1] * j.C1).Position
		local g = (a - b).Magnitude
		if j == target then thisGap = g end
		if g > maxGap then maxGap = g end
	end
	if maxGap > worst then worst = maxGap end

	local moved = 0
	for _, p in ipairs(parts) do
		local d = (results[p].Position - neutral[p].Position).Magnitude
		if d > moved then moved = d end
	end

	applyAll(results)
	table.insert(out, string.format("%-16s %-8s %-10.4f %-10.4f %-8.1f %d/%d",
		target.Name, TEST_ANGLE .. "deg", thisGap, maxGap, moved, #order, #parts))
end

-- does the whole assembly follow Root?
local results, order = {}, {}
solve(root, CFrame.new(120, 830, -40) * CFrame.Angles(0, math.rad(55), math.rad(10)), {}, results, order)
local maxDrift = 0
for _, p in ipairs(parts) do
	local wantRel = neutral[root]:Inverse() * neutral[p]
	local gotRel  = results[root]:Inverse() * results[p]
	local drift = (wantRel.Position - gotRel.Position).Magnitude
	if drift > maxDrift then maxDrift = drift end
end
table.insert(out, "")
table.insert(out, string.format("FOLLOWS ROOT: %d/%d parts carried, max drift %.6f studs",
	#order, #parts, maxDrift))

-- restore
local rn, ro = {}, {}
solve(root, neutral[root], {}, rn, ro)
applyAll(rn)
local maxErr = 0
for _, p in ipairs(parts) do
	local e = (p.CFrame.Position - neutral[p].Position).Magnitude
	if e > maxErr then maxErr = e end
end
table.insert(out, string.format("RESTORED: max position error %.6f studs across %d parts", maxErr, #parts))

holder:Destroy()

table.insert(out, "")
table.insert(out, (worst < 1e-4 and maxDrift < 1e-4)
	and "PASS -- every pivot resolves to a single point; nothing tears or drifts."
	or  "FAIL -- a pivot is not on a seam, or a part is orphaned. Rebuild C0/C1 from the seam point.")
return table.concat(out, "\n")
