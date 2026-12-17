--[[
	sample_motion.lua -- measure a running rig instead of just watching it.

	Run through execute_luau with datamodel_type = "Client" WHILE the game is
	playing and the test animation is running.

	Prints each section's lateral offset from Root's centre line, in Root's own
	frame. Signs disagreeing down the chain at a single instant IS the S-curve; a
	rigid swing has every column share a sign and scale together. maxGap and Root
	drift ride along in the same table so one glance covers both "it bends" and
	"it did not come apart".

	This is what lets you report a verified result rather than an impression --
	useful in general, and essential when screenshots are unavailable (see
	references/gotchas.md on magenta captures).
]]

-- ============================================================
local FOLDER_NAME = "_TEMP_RigTest_MyCreature"
local MODEL_NAME  = "MyCreature"
local CHAIN       = {"Head", "Body01", "Tail01"}   -- front to back
local SAMPLES     = 12
local INTERVAL    = 0.09
-- ============================================================

local holder = workspace:WaitForChild(FOLDER_NAME, 10)
local m = holder:WaitForChild(MODEL_NAME, 10)
local root = m.PrimaryPart

local motors = {}
local deadline = os.clock() + 15
repeat
	motors = {}
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("Motor6D") then motors[d.Name] = d end
	end
	if next(motors) then break end
	task.wait(0.1)
until os.clock() > deadline

local out = {}
local header = string.format("%-7s", "sample")
for _, name in ipairs(CHAIN) do header ..= string.format("%9s", name) end
table.insert(out, header .. string.format("%10s%10s", "maxGap", "rootMove"))

local rootStart = root.Position
local minv, maxv = {}, {}

for i = 1, SAMPLES do
	local inv = root.CFrame:Inverse()
	local row = string.format("%-7d", i)
	for idx, name in ipairs(CHAIN) do
		local p = m:FindFirstChild(name)
		assert(p, "Missing rig section " .. name)
		local v = (inv * p.CFrame).Position.X
		row ..= string.format("%9.2f", v)
		minv[idx] = math.min(minv[idx] or v, v)
		maxv[idx] = math.max(maxv[idx] or v, v)
	end

	local maxGap = 0
	for _, j in pairs(motors) do
		local a = (j.Part0.CFrame * j.C0 * j.Transform).Position
		local b = (j.Part1.CFrame * j.C1).Position
		local g = (a - b).Magnitude
		if g > maxGap then maxGap = g end
	end

	table.insert(out, row .. string.format("%10.5f%10.4f",
		maxGap, (root.Position - rootStart).Magnitude))
	task.wait(INTERVAL)
end

table.insert(out, "")
table.insert(out, "SWING TRAVEL (should grow toward the tail):")
for idx, name in ipairs(CHAIN) do
	table.insert(out, string.format("  %-9s %6.2f -> %6.2f   travel %.2f studs",
		name, minv[idx], maxv[idx], maxv[idx] - minv[idx]))
end

local live = 0
for _, j in pairs(motors) do if j.Transform ~= CFrame.identity then live += 1 end end
table.insert(out, "")
table.insert(out, string.format("Joints driven: %d   Root anchored: %s   Root drift: %.5f studs",
	live, tostring(root.Anchored), (root.Position - rootStart).Magnitude))
return table.concat(out, "\n")
