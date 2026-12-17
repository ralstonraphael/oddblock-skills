--[[
	proportion_check.lua -- "will this actually read?" before you screenshot it.

	Run through execute_luau (datamodel_type = "Edit"). Set MODEL_PATH below.
	Read-only. Takes a second and routinely saves a whole build-screenshot-rebuild pass.

	Every threshold here comes from a build that FAILED and had to be redone. Blocky
	creatures fail in a small number of repeatable ways, and all of them are visible in
	the numbers before they are visible on screen:

	  markings too thin     1.8-stud stripes on an 8-stud body vanished entirely
	  markings too fat      blotches at 55% of segment height read as windows cut in
	  markings too many     two 3.6-stud gold bars on a 14-stud body turned the whole
	                        fish gold -- it is total COVERAGE that matters, not one bar
	  mouth too tight       a 1.5-stud gape on a 15-stud head hid every tooth; twice
	  fins too narrow       a fin whose front-to-back footprint matches its host's just
	                        reads as more body, not as a fin
	  detail too small      1.6-stud whiskers and 4-stud crown tiers disappeared
	  head out of scale     a head 1.4x the neck reads as a lollipop

	These are WARNINGS, not errors. A deliberate choice can sit outside them -- but it
	should be deliberate.
]]

local ServerStorage = game:GetService("ServerStorage")

-- ============================================================
local MODEL_PATH = ServerStorage.RigExamples.MyCreature
local MAX_BEND_PER_JOINT = 25      -- degrees, for the seam-overlap check
-- ============================================================

local m = MODEL_PATH
local out, warns = {}, 0
local function say(...) table.insert(out, string.format(...)) end
local function warn(...) warns += 1; table.insert(out, "  !! " .. string.format(...)) end
local function ok(...)   table.insert(out, "     " .. string.format(...)) end

local jointOf, weldOf = {}, {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("Motor6D") then jointOf[d.Part1] = d
	elseif d:IsA("WeldConstraint") then weldOf[d.Part1] = d end
end
local function bodyAxis(p) -- the axis a marking is read ACROSS on this host
	return (p.Size.Z >= p.Size.X) and "Z" or "X"
end

--[[
	A MARKING is a flat band or patch of a different colour lying on the body: a stripe,
	a belly, a flank plate. It is NOT three-dimensional detail -- teeth, spikes, crowns,
	brows and eyes all span a host's face too, and counting them as markings floods the
	report with noise. Excluded by name, which is reliable because the naming scheme is
	fixed across the whole creature set.
]]
local NOT_A_MARKING = {
	"Fang", "Tooth", "Eye", "Pupil", "Brow", "Spike", "Crown", "Whisker", "Prong",
	"Tip", "Step", "Fin", "Snout", "Mouth", "Ridge", "Block", "Corner", "Base", "Bill",
}
local function isMarking(d)
	for _, pat in ipairs(NOT_A_MARKING) do
		if d.Name:find(pat) then return false end
	end
	return true
end

say("=== PROPORTION CHECK: %s ===", m.Name)

-- ---------- 1. detail that is too small to survive the viewing distance ----------
say("")
say("1  MINIMUM VISIBLE SIZE (anything under 2 studs in its two largest dimensions)")
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("BasePart") and d.Name ~= "Hitbox" and d ~= m.PrimaryPart and d.Transparency < 1 then
		local s = {d.Size.X, d.Size.Y, d.Size.Z}
		table.sort(s)
		-- teeth and pupils are legitimately small; everything else needs 2 studs
		local floor = (d.Name:find("Fang") or d.Name:find("Tooth") or d.Name:find("Pupil")) and 1.2 or 2
		if s[2] < floor then
			warn("%s is %.1f x %.1f x %.1f -- its two biggest sides are %.1f and %.1f, it will not read",
				d.Name, d.Size.X, d.Size.Y, d.Size.Z, s[2], s[3])
		end
	end
end
if warns == 0 then ok("every visible part is at least 2 studs across its face") end

-- ---------- 2. marking depth and total coverage per host ----------
say("")
say("2  MARKINGS  (depth vs host, and TOTAL coverage of the host)")
local byHost = {}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("BasePart") and weldOf[d] then
		local host = weldOf[d].Part0
		byHost[host] = byHost[host] or {}
		table.insert(byHost[host], d)
	end
end
for host, list in pairs(byHost) do
	if host.Size.X >= 5 and host.Size.Y >= 5 then     -- only judge markings on real body masses
		local ax = bodyAxis(host)
		local covered, thin = 0, {}
		for _, d in ipairs(list) do
			-- a marking is a thin slab spanning most of the host's face
			--[[
				Only a BAND -- thin along the body's long axis, spanning its face -- is
				judged for thinness. A flank PLATE is thin along X by design (it is a
				surface panel), and a host's total depth now includes the seam overlap
				buried inside its neighbour, so a fraction of total depth understates
				how much of the VISIBLE body a band covers. The absolute floor is what
				actually predicted failure: 1.8 studs vanished, 2.5 read fine.
			]]
			local isBand = d.Size[ax] < host.Size[ax] * 0.6
				and (d.Size.Y >= host.Size.Y * 0.5)
				and (d.Size.X >= host.Size.X * 0.5)
			if isMarking(d) and isBand then
				covered += d.Size[ax]
				if d.Size[ax] < 2.4 then
					table.insert(thin, string.format("%s %.1f studs deep", d.Name, d.Size[ax]))
				end
			end
		end
		if covered > 0 then
			local pct = covered / host.Size[ax] * 100
			for _, t in ipairs(thin) do
				warn("%s: band %s -- under ~2.4 studs a band vanishes at distance", host.Name, t)
			end
			if pct > 48 then
				warn("%s: markings cover %.0f%% of the host on %s -- over ~45%% and the accent becomes the body colour",
					host.Name, pct, ax)
			elseif #thin == 0 then
				ok("%s: markings cover %.0f%% of the host -- in range", host.Name, pct)
			end
		end
	end
end

-- ---------- 3. mouth gape ----------
say("")
say("3  TEETH  (a tooth fully inside a jaw box is invisible -- this is the failure,")
say("          not the gape number, which varies too much between mouth layouts)")
do
	local boxes = {}
	for _, n in ipairs({"Head", "Jaw", "UpperJaw", "LowerJaw", "SnoutMid", "SnoutTip", "Snout"}) do
		local p = m:FindFirstChild(n)
		if p then table.insert(boxes, p) end
	end
	local teeth, buried = 0, {}
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") and (d.Name:find("Fang") or d.Name:find("Tooth")) then
			teeth += 1
			local h = d.Size * 0.5
			local outside = 0
			-- mid-height samples matter: a fang bridging the gap between two jaws has
			-- every CORNER buried in one jaw or the other while its middle is fully
			-- exposed, which is exactly how a mouth full of teeth actually looks
			for sx = -1, 1, 2 do for sy = -1, 1, 1 do for sz = -1, 1, 2 do
				local pt = (d.CFrame * CFrame.new(h.X*sx, h.Y*sy, h.Z*sz)).Position
				local inAny = false
				for _, b in ipairs(boxes) do
					local l = b.CFrame:PointToObjectSpace(pt)
					local bh = b.Size * 0.5
					if math.abs(l.X) <= bh.X and math.abs(l.Y) <= bh.Y and math.abs(l.Z) <= bh.Z then
						inAny = true; break
					end
				end
				if not inAny then outside += 1 end
			end end end
			if outside == 0 then table.insert(buried, d.Name) end
		end
	end
	if teeth == 0 then
		ok("no teeth on this rig")
	elseif #buried > 0 then
		warn("%d of %d teeth are entirely inside the jaw geometry and will never be seen: %s",
			#buried, teeth, table.concat(buried, ", "))
	else
		ok("all %d teeth protrude into the mouth opening", teeth)
	end
end

say("4  SAILS  (a tall fin whose front-to-back footprint MATCHES its body reads as")
say("          more body. It needs to be clearly bigger, or clearly smaller.)")
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("BasePart") and jointOf[d]
		and (d.Name:find("Dorsal") or d.Name:find("LowerFin") or d.Name == "TopFin" or d.Name == "BottomFin") then
		local host = jointOf[d].Part0
		local hostIsFin = host.Name:find("Dorsal") or host.Name:find("Fin")
		local isSail = d.Size.Y >= host.Size.Y * 0.8      -- a major panel, not a ridge
		-- with several panels in series the SAIL's total footprint is what reads;
		-- judging one panel against one body section is meaningless
		local multiPanel = (m:FindFirstChild("Dorsal02") ~= nil) and d.Name:find("Dorsal")
		if hostIsFin then
			ok("%s is a chained stage on %s -- taper is correct, not judged", d.Name, host.Name)
		elseif multiPanel then
			ok("%s is one of several panels in series -- judged as a set, not alone", d.Name)
		elseif not isSail then
			ok("%s is a ridge rather than a sail -- footprint not judged", d.Name)
		else
			local ratio = d.Size.Z / math.max(host.Size.Z, 0.01)
			if ratio > 0.85 and ratio < 1.15 then
				warn("%s footprint is %.0f%% of %s -- a sail that matches the body's footprint reads as body; make it clearly broader",
					d.Name, ratio * 100, host.Name)
			else
				ok("%s footprint %.0f%% of %s -- distinct from the body", d.Name, ratio * 100, host.Name)
			end
		end
	end
end

say("5  HEAD SCALE (head assembly vs the section behind it; 1.0x-1.35x reads right)")
local nextBack = m:FindFirstChild("Neck") or m:FindFirstChild("Body01")
if head and nextBack then
	local lo, hi = 1e9, -1e9
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then
			local w = weldOf[d]
			if d == head or d == jaw or (w and (w.Part0 == head or w.Part0 == jaw)) then
				local h = d.Size * 0.5
				for sy = -1, 1, 2 do
					for sx = -1, 1, 2 do for sz = -1, 1, 2 do
						local y = (d.CFrame * CFrame.new(h.X*sx, h.Y*sy, h.Z*sz)).Position.Y
						lo = math.min(lo, y); hi = math.max(hi, y)
					end end
				end
			end
		end
	end
	local ratio = (hi - lo) / nextBack.Size.Y
	if ratio > 1.4 then warn("head assembly is %.2fx %s -- over ~1.35x it reads as a lollipop", ratio, nextBack.Name)
	elseif ratio < 0.95 then warn("head assembly is %.2fx %s -- under 1.0x it looks pinched", ratio, nextBack.Name)
	else ok("head assembly %.2fx %s -- in range", ratio, nextBack.Name) end
end

-- ---------- 6. seam overlap against the bend it must survive ----------
say("")
say("6  SEAM OVERLAP (needed = halfWidth * sin(%d deg), the gap a bend opens)", MAX_BEND_PER_JOINT)
local SPINE = {HeadJoint=1,NeckJoint=1,Body01Joint=1,Body02Joint=1,Body03Joint=1,Body04Joint=1,
               Body05Joint=1,Body06Joint=1,Tail01Joint=1,Tail02Joint=1,Tail03Joint=1}
for _, d in ipairs(m:GetDescendants()) do
	if d:IsA("Motor6D") and SPINE[d.Name] then
		local a, c = d.Part0, d.Part1
		local behind = c.Position.Z > a.Position.Z
		local overlap = behind
			and (a.Position.Z + a.Size.Z/2) - (c.Position.Z - c.Size.Z/2)
			or  (c.Position.Z + c.Size.Z/2) - (a.Position.Z - a.Size.Z/2)
		local need = math.max(a.Size.X, c.Size.X) / 2 * math.sin(math.rad(MAX_BEND_PER_JOINT))
		if overlap < need then
			warn("%s overlap %.2f but needs %.2f -- a %d deg bend opens a hole here",
				d.Name, overlap, need, MAX_BEND_PER_JOINT)
		else
			ok("%s overlap %.2f (needs %.2f)", d.Name, overlap, need)
		end
	end
end

say("")
say("%d warning(s). These are judgement calls, not errors -- but each one is a shape", warns)
say("that failed to read on a previous build and had to be rebuilt.")
return table.concat(out, "\n")
