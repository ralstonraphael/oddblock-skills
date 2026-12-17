--[[
	audit_rig.lua -- full structural audit of a rigged model.

	Run through execute_luau (datamodel_type = "Edit"). Set MODEL_PATH below.
	Read-only: it works on a throwaway clone and deletes it.

	Answers, in one pass:
	  1  Part / MeshPart counts          6  AnimationController + Animator
	  2  Motor6D count                   7  CanCollide / Massless / Anchored
	  3  Complete hierarchy              8  Pivot sanity
	  4  Welded vs Motor6D               9  Seam gaps at +-20 degrees
	  5  PrimaryPart                    10  Unions / merged geometry

	WHY THIS EXISTS. Writing the gap test ad hoc gets it wrong. Three specific traps,
	each of which produced confident nonsense before being caught:

	  * Rotating every joint on all three axes. A caudal fin pitching, or a spine
	    segment rolling, are motions the rig never performs. Testing them reported
	    +3.33 studs on seams that measure -1.28 under the yaw actually used.
	  * Measuring how far the child pokes outside the parent's box on ANY axis. That
	    counts a segment simply being longer than its parent as a "gap".
	  * Treating every joint the same. A body seam must stay continuous; a JAW is
	    SUPPOSED to swing clear of the skull. A growing gap there is the animation.

	So: rotate on the axis the animator drives, measure only along the seam axis, and
	report structural seams separately from appendages.
]]

local ServerStorage = game:GetService("ServerStorage")

-- ============================================================
local MODEL_PATH = ServerStorage.RigExamples.MyCreature
local TEST_ANGLE = 20
-- ============================================================

-- joint name -> { rotation axis the animator drives, axis the seam lies on }
local AXIS = {
	HeadJoint      = {"Y","Z"}, NeckJoint       = {"Y","Z"},
	Body01Joint    = {"Y","Z"}, Body02Joint     = {"Y","Z"}, Body03Joint = {"Y","Z"},
	Body04Joint    = {"Y","Z"}, Body05Joint     = {"Y","Z"}, Body06Joint = {"Y","Z"},
	Tail01Joint    = {"Y","Z"}, Tail02Joint     = {"Y","Z"}, Tail03Joint = {"Y","Z"},
	TailUpperJoint = {"Y","Z"}, TailLowerJoint  = {"Y","Z"},
	Dorsal01Joint  = {"X","Y"}, Dorsal02Joint   = {"X","Y"}, Dorsal03Joint = {"X","Y"},
	LowerFin01Joint= {"X","Y"}, LowerFin02Joint = {"X","Y"},
	TopFinJoint    = {"Z","Y"}, BottomFinJoint  = {"Z","Y"},
	JawJoint       = {"X","Z"}, UpperJawJoint   = {"X","Z"}, LowerJawJoint = {"X","Z"},
	LeftFinJoint   = {"Z","X"}, RightFinJoint   = {"Z","X"},
	LeftWhiskerJoint = {"Z","Y"}, RightWhiskerJoint = {"Z","Y"},
	RearFinJoint   = {"Y","Z"}, BillJoint       = {"Y","Z"},
}
-- these are meant to swing clear of the body: a growing gap IS the motion, not a fault
local APPENDAGE = {
	JawJoint=1, UpperJawJoint=1, LowerJawJoint=1, LeftFinJoint=1, RightFinJoint=1,
	LeftWhiskerJoint=1, RightWhiskerJoint=1, RearFinJoint=1, BillJoint=1,
	TopFinJoint=1, BottomFinJoint=1,
}

local m = MODEL_PATH
local out = {}
local function say(...) table.insert(out, string.format(...)) end

-- ---------- 1, 2, 7, 10 ----------
local parts, meshes, motors, welds, unions = 0, 0, 0, 0, 0
local collide, notMassless, anchored, dupes, seen = {}, {}, {}, {}, {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("UnionOperation") or d:IsA("NegateOperation") then unions += 1
	elseif d:IsA("MeshPart") then meshes += 1
	elseif d:IsA("BasePart") then parts += 1
	elseif d:IsA("Motor6D") then motors += 1
	elseif d:IsA("WeldConstraint") or d:IsA("Weld") then welds += 1 end
	if d:IsA("BasePart") then
		if d.CanCollide then table.insert(collide, d.Name) end
		if not d.Massless then table.insert(notMassless, d.Name) end
		if d.Anchored then table.insert(anchored, d.Name) end
		if seen[d.Name] then dupes[d.Name] = true end
		seen[d.Name] = true
	end
end
local ac = m:FindFirstChildOfClass("AnimationController")
local an = ac and ac:FindFirstChildOfClass("Animator")
say("=== %s ===", m.Name)
say("1  Parts %d   MeshParts %d   (total %d)", parts, meshes, parts + meshes)
say("2  Motor6D %d   WeldConstraint %d", motors, welds)
say("5  PrimaryPart: %s", m.PrimaryPart and m.PrimaryPart.Name or "!! NOT SET")
say("6  AnimationController %s  Animator %s  Humanoid %s%s",
	tostring(ac ~= nil), tostring(an ~= nil),
	tostring(m:FindFirstChildOfClass("Humanoid") ~= nil),
	m:FindFirstChildOfClass("Humanoid") and "  !! a Humanoid OUTRANKS the AnimationController" or "")
say("7  CanCollide=true: %s", #collide == 0 and "none" or table.concat(collide, ", "))
say("   non-Massless:   %s%s", #notMassless == 0 and "none" or table.concat(notMassless, ", "),
	(#notMassless == 1 and notMassless[1] == "Root") and "  (correct: Root carries the mass)" or "")
say("   Anchored:       %s", #anchored == 0 and "none" or table.concat(anchored, ", "))
local dl = {}
for k in pairs(dupes) do table.insert(dl, k) end
say("   duplicate names: %s", #dl == 0 and "none" or table.concat(dl, ", "))
say("10 Unions %d  MeshParts %d  -> %s", unions, meshes,
	(unions == 0 and meshes == 0) and "CLEAN, primitive Parts only" or "!! merged geometry present")

-- ---------- 3, 4 ----------
local jointOf, weldOf, kids = {}, {}, {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("Motor6D") then jointOf[d.Part1] = d
	elseif d:IsA("WeldConstraint") then weldOf[d.Part1] = d end
end
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("BasePart") then
		local p = (jointOf[d] and jointOf[d].Part0) or (weldOf[d] and weldOf[d].Part0)
		if p then kids[p] = kids[p] or {}; table.insert(kids[p], d) end
	end
end
say("")
say("3,4  HIERARCHY  ([M]=Motor6D, [w]=weld)")
local reached = {}
local function walk(p, depth)
	reached[p] = true
	local list = kids[p] or {}
	table.sort(list, function(a, b)
		local aj, bj = jointOf[a] ~= nil, jointOf[b] ~= nil
		if aj ~= bj then return aj end
		return a.Name < b.Name
	end)
	for _, c in ipairs(list) do
		say("%s%-17s %-16s %s", string.rep("  ", depth), c.Name,
			string.format("%.1fx%.1fx%.1f", c.Size.X, c.Size.Y, c.Size.Z),
			jointOf[c] and ("[M] " .. jointOf[c].Name) or "[w]")
		walk(c, depth + 1)
	end
end
say("  %-17s %-16s [PrimaryPart]", m.PrimaryPart.Name,
	string.format("%.1fx%.1fx%.1f", m.PrimaryPart.Size.X, m.PrimaryPart.Size.Y, m.PrimaryPart.Size.Z))
walk(m.PrimaryPart, 2)
local orphans = {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("BasePart") and d ~= m.PrimaryPart and not reached[d] then table.insert(orphans, d.Name) end
end
say("  orphans (no joint or weld path to Root): %s", #orphans == 0 and "none" or table.concat(orphans, ", "))

-- ---------- 8: pivots ----------
local function dominant(v)
	local ax, av = "X", math.abs(v.X)
	if math.abs(v.Y) > av then ax, av = "Y", math.abs(v.Y) end
	if math.abs(v.Z) > av then ax, av = "Z", math.abs(v.Z) end
	return ax
end
say("")
say("8  PIVOTS  (a hinge belongs on a seam, well off the child's centre)")
local pivotBad = {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("Motor6D") and d.Name ~= "RootJoint" then
		local pv = (d.Part0.CFrame * d.C0).Position
		local lp = d.Part1.CFrame:PointToObjectSpace(pv)
		local ax = dominant(lp)
		local off, half = math.abs(lp[ax]), d.Part1.Size[ax] / 2
		if off < half * 0.35 then
			table.insert(pivotBad, string.format("%s (%.1f of %.1f from centre on %s)", d.Name, off, half, ax))
		end
	end
end
say("   %s", #pivotBad == 0 and "all pivots off-centre on a real seam"
	or ("!! " .. table.concat(pivotBad, "; ")))

-- ---------- 9: seams ----------
local holder = Instance.new("Folder"); holder.Name = "_AuditTmp"; holder.Parent = workspace
local t = m:Clone(); t.Parent = holder
for _, d in ipairs(t:GetDescendants()) do
	if d:IsA("BasePart") then d.Anchored = true; d.CFrame = d.CFrame + Vector3.new(0, 600, 0) end
end
local tm, tw, tp = {}, {}, {}
for _, d in ipairs(t:GetDescendants()) do
	if d:IsA("Motor6D") then table.insert(tm, d)
	elseif d:IsA("WeldConstraint") then table.insert(tw, d)
	elseif d:IsA("BasePart") then table.insert(tp, d) end
end
local neutral = {}
for _, p in ipairs(tp) do neutral[p] = p.CFrame end
local edges = {}
local function add(p, e) edges[p] = edges[p] or {}; table.insert(edges[p], e) end
for _, j in ipairs(tm) do add(j.Part0, {motor = j, child = j.Part1}) end
for _, w in ipairs(tw) do add(w.Part0, {child = w.Part1}) end
local function solve(tr)
	local res = {}
	local function go(p, cf)
		res[p] = cf
		for _, e in ipairs(edges[p] or {}) do
			local c
			if e.motor then c = cf * e.motor.C0 * (tr[e.motor] or CFrame.identity) * e.motor.C1:Inverse()
			else c = cf * (neutral[p]:Inverse() * neutral[e.child]) end
			go(e.child, c)
		end
	end
	go(t.PrimaryPart, neutral[t.PrimaryPart])
	return res
end
say("")
say("9  SEAMS at +-%d deg on each joint's REAL animated axis", TEST_ANGLE)
say("   exposure = how far the child's near face slides past the parent's far face")
say("   negative = still overlapped = no hole")
local structural, appendage = {}, {}
for _, j in ipairs(tm) do
	local spec = AXIS[j.Name]
	if spec and j.Name ~= "RootJoint" then
		local rotAx, seamAx = spec[1], spec[2]
		local a, c = j.Part0, j.Part1
		local sgn = (c.Position[seamAx] > a.Position[seamAx]) and -1 or 1
		local worst = -1e9
		for _, deg in ipairs({-TEST_ANGLE, TEST_ANGLE}) do
			local rot = rotAx == "X" and CFrame.Angles(math.rad(deg), 0, 0)
				or rotAx == "Y" and CFrame.Angles(0, math.rad(deg), 0)
				or CFrame.Angles(0, 0, math.rad(deg))
			local res = solve({[j] = rot})
			local hc = c.Size * 0.5
			for s1 = -1, 1, 2 do for s2 = -1, 1, 2 do
				local o = (seamAx == "Z") and CFrame.new(s1*hc.X, s2*hc.Y, sgn*hc.Z)
					or (seamAx == "Y") and CFrame.new(s1*hc.X, sgn*hc.Y, s2*hc.Z)
					or CFrame.new(sgn*hc.X, s1*hc.Y, s2*hc.Z)
				local l = res[a]:PointToObjectSpace((res[c] * o).Position)
				worst = math.max(worst, -sgn * l[seamAx] - a.Size[seamAx] / 2)
			end end
		end
		local row = string.format("%s %+.2f", j.Name, worst)
		if APPENDAGE[j.Name] then table.insert(appendage, row)
		elseif worst > 0.25 then table.insert(structural, row) end
	end
end
say("   STRUCTURAL: %s", #structural == 0 and "no seam opens" or ("!! " .. table.concat(structural, ", ")))
say("   appendages (swinging clear is expected): %s", table.concat(appendage, ", "))

-- ---------- clipping between parts on DIFFERENT sections ----------
local function sectionOf(p)
	if jointOf[p] then return p end
	local h = weldOf[p] and weldOf[p].Part0
	while h and weldOf[h] do h = weldOf[h].Part0 end
	return h or p
end
local directly = {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("Motor6D") then
		directly[d.Part0.Name .. "|" .. d.Part1.Name] = true
		directly[d.Part1.Name .. "|" .. d.Part0.Name] = true
	end
end
local list = {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("BasePart") and d.Name ~= "Hitbox" and d ~= m.PrimaryPart then table.insert(list, d) end
end
local clips = {}
for i = 1, #list do
	for k = i + 1, #list do
		local a, b = list[i], list[k]
		local sa, sb = sectionOf(a), sectionOf(b)
		-- directly jointed sections are SUPPOSED to overlap: that is the seam
		if sa ~= sb and not directly[sa.Name .. "|" .. sb.Name] then
			local ha, hb = a.Size * 0.5, b.Size * 0.5
			local ox = math.min(a.Position.X+ha.X, b.Position.X+hb.X) - math.max(a.Position.X-ha.X, b.Position.X-hb.X)
			local oy = math.min(a.Position.Y+ha.Y, b.Position.Y+hb.Y) - math.max(a.Position.Y-ha.Y, b.Position.Y-hb.Y)
			local oz = math.min(a.Position.Z+ha.Z, b.Position.Z+hb.Z) - math.max(a.Position.Z-ha.Z, b.Position.Z-hb.Z)
			if ox > 0.05 and oy > 0.05 and oz > 0.05 then
				table.insert(clips, {a.Name, b.Name, sa.Name, sb.Name, ox*oy*oz})
			end
		end
	end
end
table.sort(clips, function(x, y) return x[5] > y[5] end)
say("")
say("   CLIPPING between parts on different, non-adjacent sections")
say("   (parts sharing a section may overlap freely -- they never move apart)")
if #clips == 0 then say("   none")
else
	for i = 1, math.min(#clips, 10) do
		local c = clips[i]
		say("   %-16s (%s) vs %-16s (%s)  %.1f cu", c[1], c[3], c[2], c[4], c[5])
	end
	if #clips > 10 then say("   ... and %d more", #clips - 10) end
end
holder:Destroy()

say("")
say("VERDICT: %s", (#pivotBad == 0 and #structural == 0 and unions == 0 and meshes == 0
	and #collide == 0 and m.PrimaryPart and an) and "PASS" or "issues listed above")
return table.concat(out, "\n")
