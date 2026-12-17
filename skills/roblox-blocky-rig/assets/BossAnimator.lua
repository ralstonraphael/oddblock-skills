--[[
	BossAnimator -- procedural swim / intimidate / dash animation for a rigged creature.

	DROP-IN. Put this in a Script with RunContext = Client, parented INSIDE the model.
	It travels with the creature: clone the model into the Workspace and it animates
	itself.

	It MUST run on the client: Motor6D.Transform is not a replicated property, so driven
	from the server the joints move server-side and no player sees anything.

	GENERIC. It drives whichever joints the rig has and silently skips the rest:

	    NeckJoint Body01-06Joint Tail01-03Joint   the swimming wave (any count)
	    HeadJoint                                 lead-in on the turn
	    JawJoint  OR  UpperJawJoint + LowerJawJoint   gape and bite
	    Dorsal01-03Joint                          upper fins: folded back or flared
	    LowerFin01-02Joint                        lower fins, mirrored
	    TailUpperJoint + TailLowerJoint           split tail lobes: wave + flare
	    LeftWhiskerJoint + RightWhiskerJoint      slow trailing barbels
	    TopFinJoint + BottomFinJoint              sculling paddles (sunfish-type)
	    RearFinJoint                              rudder
	    LeftFinJoint + RightFinJoint              rowing pectorals, tuck on a charge

	PER-MODEL ATTRIBUTES (all optional, all default to the neutral value):

	    State            "Swim" (default) | "Enraged" | "Dash"
	    AutoCycle        true = cycle all three. PREVIEW ONLY; gameplay sets State.
	    Tempo            frequency multiplier   (koi 0.6, marlin 1.15)
	    Amplitude        swing multiplier       (koi 0.7, marlin 0.6)
	    BiteScale        gape multiplier        (barracuda 1.35)
	    BodyWaves        wavelengths along the body (fish 0.25, eel 1.35)
	    DorsalFoldScale  sail fold multiplier   (marlin 1.6)

	"Regal", "fast" and "heavy" all turned out to be the same motion scaled rather than
	separate profiles, which is why these are multipliers and not extra states.
]]

local RunService = game:GetService("RunService")
local model = script.Parent

--[[
	Wait for the rig to finish replicating, then take ALL the joints in ONE scan.

	Two traps, and the second is the expensive one.

	A Motor6D lives inside a Part, so on the client the model instance arrives before
	its joints do. Scanning on frame one finds the model present and empty, every joint
	resolves to nil, and the rig looks broken.

	The obvious fix -- a findJoint(name) helper with its own timeout, called once per
	name -- makes every joint the rig does NOT have cost a full timeout, in series. This
	script names eleven optional joints; a creature missing four of them sat for FORTY
	SECONDS before connecting its render loop, looking completely dead, with nothing in
	the output. So: one scan, stopping when the joint count stops growing.
]]
local J = {}
do
	local deadline = os.clock() + 5
	local lastCount = -1
	repeat
		local count = 0
		J = {}
		for _, d in ipairs(model:GetDescendants()) do
			if d:IsA("Motor6D") then J[d.Name] = d; count += 1 end
		end
		if count > 0 and count == lastCount then break end   -- replication settled
		lastCount = count
		task.wait(0.1)
	until os.clock() > deadline
end

--[[
	THE SPINE, head to tail, however many segments this creature happens to have. A
	short fish contributes two or three of these names; a serpent contributes ten. The
	wave is then defined by POSITION ALONG THE SPINE rather than by joint name, which is
	the only way one script drives both.
]]
local SPINE_ORDER = {
	"NeckJoint", "Body01Joint", "Body02Joint", "Body03Joint", "Body04Joint",
	"Body05Joint", "Body06Joint", "Tail01Joint", "Tail02Joint", "Tail03Joint",
}
local spine = {}
for _, name in ipairs(SPINE_ORDER) do
	if J[name] then table.insert(spine, J[name]) end
end

--[[
	Two ways a multi-panel dorsal gets built, and they fold differently.

	CHAINED: stage 02 hangs off stage 01, inherits the base fold and adds a little --
	give it the full rake too and the sail doubles over on itself.

	PARALLEL: each panel mounts on its own body section, the way a real sail drops into
	a groove along the back. Every panel needs close to the full rake or the rear ones
	stay up while the front one lies down.

	Detected from the rig rather than declared, so neither build has to remember a flag.
]]
local dorsalChained = (J.Dorsal02Joint ~= nil and J.Dorsal01Joint ~= nil
	and J.Dorsal02Joint.Part0 == J.Dorsal01Joint.Part1)

-- ============================================================
--  PROFILES
-- ============================================================
--
-- Flat scalars on purpose: every field blends the same way, so adding a state costs one
-- table and nothing else. Angles in degrees.
--
-- dorsalRake POSITIVE folds upper fins BACK along the body, negative flares them up and
-- forward. Lower fins take the NEGATIVE of it -- see the sign note further down.

local PROFILES = {
	Swim = {
		frequency = 1.15,
		waveHead = 5, waveTail = 24,
		headAmp = 3, finFlap = 10, finRow = 6,
		jawBreathe = 3, jawBite = 0,
		dorsalRake = 12, dorsalSway = 3,
		tailFlare = 0, whiskerSway = 7,
		scullAmp = 20, rearAmp = 6, finTuck = 0,
	},
	Enraged = {
		frequency = 2.15,
		waveHead = 8, waveTail = 34,
		headAmp = 7, finFlap = 17, finRow = 11,
		jawBreathe = 0, jawBite = 30,
		dorsalRake = -26, dorsalSway = 9,
		tailFlare = 22, whiskerSway = 14,
		scullAmp = 30, rearAmp = 12, finTuck = 4,
	},
	-- The charge: fins flat for a clean line, tail beating fast but SHALLOW. A dash with
	-- a big amplitude reads as thrashing; something sprinting goes narrow.
	Dash = {
		frequency = 3.00,
		waveHead = 3, waveTail = 16,
		headAmp = 2, finFlap = 4, finRow = 3,
		jawBreathe = 0, jawBite = 0,
		dorsalRake = 42, dorsalSway = 1,
		tailFlare = -8, whiskerSway = 3,
		scullAmp = 34, rearAmp = 4, finTuck = 20,
	},
}

--[[
	Asymmetric settle. A predator SNAPS into an aggressive posture and comes down slowly.
	A symmetric blend makes the flare arrive soft, wasting the moment, and makes it relax
	as abruptly as it flared, which reads as a switch rather than an animal.
]]
local TAU_IN, TAU_OUT = 0.10, 0.32
local AUTOCYCLE = { {"Swim", 5}, {"Enraged", 4}, {"Swim", 4}, {"Dash", 3.5} }

local function approach(a, b, dt, tau)
	return a + (b - a) * (1 - math.exp(-dt / tau))
end

--[[
	The bite. A sine makes the jaw waggle continuously, which reads as chewing; a
	predator snaps and holds shut. One cycle is open-hold-close then a pause, so every
	bite is a discrete event you can see coming.
]]
local function bitePulse(p)
	if p < 0.10 then local k = p / 0.10; return k * k * (3 - 2 * k)
	elseif p < 0.20 then return 1
	elseif p < 0.34 then local k = (p - 0.20) / 0.14; return 1 - (k * k * (3 - 2 * k)) end
	return 0
end

-- ============================================================
--  PREVIEW ONLY
-- ============================================================
--
-- Re-checked every pass, not once at startup. Read a single time, this loop goes on
-- flipping State forever and silently overrides anything gameplay code sets, which
-- makes the creature look like it is ignoring its own state machine.

task.spawn(function()
	while model.Parent do
		if model:GetAttribute("AutoCycle") then
			for _, step in ipairs(AUTOCYCLE) do
				if not model:GetAttribute("AutoCycle") then break end
				model:SetAttribute("State", step[1])
				task.wait(step[2])
			end
		else
			task.wait(0.25)
		end
	end
end)

-- ============================================================
--  THE LOOP
-- ============================================================

local current = {}
for k, v in pairs(PROFILES.Swim) do current[k] = v end
local phase = 0

RunService.RenderStepped:Connect(function(dt)
	local target = PROFILES[model:GetAttribute("State")] or PROFILES.Swim
	local tau = (target == PROFILES.Swim) and TAU_OUT or TAU_IN
	for k, v in pairs(target) do
		current[k] = approach(current[k], v, dt, tau)
	end

	local tempo = model:GetAttribute("Tempo") or 1
	local amp   = model:GetAttribute("Amplitude") or 1

	--[[
		Phase is ACCUMULATED, never recomputed as time() * frequency. A dash nearly
		triples the frequency, and a recomputed phase would jump to a different point in
		the cycle on that frame -- the tail visibly teleports mid-beat. Integrating the
		frequency keeps the stroke continuous while it speeds up.
	]]
	phase += dt * current.frequency * tempo
	local t = phase * math.pi * 2

	--[[
		THE WAVE. Amplitude climbs GEOMETRICALLY from waveHead to waveTail across
		however many segments exist, so the ramp keeps its shape at three joints or at
		ten. A linear ramp over ten segments puts far too much swing in the middle of a
		long body.

		BodyWaves is how much of a wavelength sits along the whole creature, and it is
		the number that decides whether something reads as swimming. A fish wants about
		a quarter wave -- the tail simply trails. A serpent wants well over a full wave,
		so three or four alternating bends sit on the body at once. Held as
		waves-per-body rather than radians-per-joint, one value is right for both.
	]]
	local segments = #spine
	local tailAmp, tailPhase = 0, t
	if segments > 0 then
		local waves = model:GetAttribute("BodyWaves") or 0.25
		local delay = (segments > 1) and (2 * math.pi * waves / segments) or 0
		local ratio = current.waveTail / current.waveHead
		for i, joint in ipairs(spine) do
			local k = (segments > 1) and ((i - 1) / (segments - 1)) or 1
			local a = current.waveHead * (ratio ^ k) * amp
			local ph = t - i * delay
			joint.Transform = CFrame.Angles(0, math.sin(ph) * math.rad(a), 0)
			tailAmp, tailPhase = a, ph
		end
	end

	--[[
		SPLIT TAIL LOBES carry the same wave a single fin would, plus a FLARE opening
		them apart. The flare takes opposite signs top and bottom: the lobes point
		opposite ways, so one shared rotation scissors them to one side instead of
		spreading them. They must hang off the peduncle in PARALLEL, never chained.
	]]
	if J.TailUpperJoint then
		J.TailUpperJoint.Transform = CFrame.Angles(
			-math.rad(current.tailFlare), math.sin(tailPhase) * math.rad(tailAmp), 0)
	end
	if J.TailLowerJoint then
		J.TailLowerJoint.Transform = CFrame.Angles(
			math.rad(current.tailFlare), math.sin(tailPhase - 0.15) * math.rad(tailAmp * 0.9), 0)
	end

	-- Barbels drift at well under half the body's beat. Anything near the swim frequency
	-- reads as twitching; a whisker should always look like it is trailing.
	if J.LeftWhiskerJoint then
		J.LeftWhiskerJoint.Transform = CFrame.Angles(0, 0, math.sin(t * 0.45) * math.rad(current.whiskerSway))
	end
	if J.RightWhiskerJoint then
		J.RightWhiskerJoint.Transform = CFrame.Angles(0, 0, math.sin(t * 0.45 - 0.4) * math.rad(current.whiskerSway))
	end

	if J.HeadJoint then
		J.HeadJoint.Transform = CFrame.Angles(0, math.sin(t + 0.35) * math.rad(current.headAmp), 0)
	end

	--[[
		JAWS. Two rigs in the wild: a single JawJoint, or a separate UpperJawJoint and
		LowerJawJoint. Both take the same gape number so a creature reads the same
		whichever way its skull was built; the split rig just gives the upper a small
		counter-lift, which is what sells a big bite.

		NEGATIVE pitch swings a lower jaw's snout end DOWN (it opens); an upper jaw
		lifts on POSITIVE.
	]]
	local biteScale = model:GetAttribute("BiteScale") or 1
	local breathe = (math.sin(t * 0.30) * 0.5 + 0.5) * current.jawBreathe
	local gape = current.jawBite * biteScale * bitePulse((phase * 0.55) % 1)
	if J.JawJoint      then J.JawJoint.Transform      = CFrame.Angles(-math.rad(breathe + gape), 0, 0) end
	if J.LowerJawJoint then J.LowerJawJoint.Transform = CFrame.Angles(-math.rad(breathe + gape), 0, 0) end
	if J.UpperJawJoint then J.UpperJawJoint.Transform = CFrame.Angles(math.rad(gape * 0.33), 0, 0) end

	--[[
		FINS, AND THE SIGN THAT CATCHES EVERYONE.

		A dorsal points +Y and a lower fin points -Y, so the SAME pitch sweeps them in
		opposite directions. Folding both backward needs OPPOSITE signs. Feed the lower
		fins the dorsal's sign and they swing forward into the throat while the dorsal
		folds back -- the rig is fine either way and every gap still measures zero, so
		nothing errors. Only the direction is wrong, which is why it ships by accident.
	]]
	local rake = current.dorsalRake * (model:GetAttribute("DorsalFoldScale") or 1)
	local sway = current.dorsalSway
	local second = dorsalChained and 0.55 or 0.94
	local third  = dorsalChained and 0.35 or 0.86
	if J.Dorsal01Joint then
		J.Dorsal01Joint.Transform = CFrame.Angles(math.rad(rake), 0, math.sin(t * 1.6) * math.rad(sway))
	end
	if J.Dorsal02Joint then
		J.Dorsal02Joint.Transform = CFrame.Angles(math.rad(rake * second), 0, math.sin(t * 1.6 - 0.6) * math.rad(sway * 0.8))
	end
	if J.Dorsal03Joint then
		J.Dorsal03Joint.Transform = CFrame.Angles(math.rad(rake * third), 0, math.sin(t * 1.6 - 1.2) * math.rad(sway * 0.6))
	end
	if J.LowerFin01Joint then
		J.LowerFin01Joint.Transform = CFrame.Angles(-math.rad(rake), 0, math.sin(t * 1.6 - 0.3) * math.rad(sway))
	end
	if J.LowerFin02Joint then
		J.LowerFin02Joint.Transform = CFrame.Angles(-math.rad(rake * 0.55), 0, math.sin(t * 1.6 - 0.9) * math.rad(sway * 0.8))
	end

	--[[
		PECTORALS. Same sign for the rowing beat -- they sit on opposite sides, so one
		rotation mirrors into opposite motion and that IS the row. But finTuck, which
		sweeps both toward the tail on a charge, needs MIRRORED signs for exactly the
		same reason: a shared sign would send one of them forward.
	]]
	local flap = math.sin(t) * math.rad(current.finFlap * amp)
	local row  = math.sin(t - 0.8) * math.rad(current.finRow * amp)
	local tuck = math.rad(current.finTuck)
	if J.LeftFinJoint  then J.LeftFinJoint.Transform  = CFrame.Angles(0, row + tuck, flap) end
	if J.RightFinJoint then J.RightFinJoint.Transform = CFrame.Angles(0, row - tuck, flap) end

	--[[
		SCULLING PADDLES. A sunfish-type creature has no tail to speak of: it swims by
		sweeping its dorsal and anal fins the SAME way at the same instant, like wings
		turned on their side.

		Because the two point in opposite directions that needs OPPOSITE joint signs.
		Same sign and the tips move apart -- it scissors, pushes water both ways at once
		and generates no thrust. Measured at 26 degrees: same sign gives tips at -11.40
		and +11.40; opposite sign gives both -11.40, a combined 22.8 stud sweep one way.

		They ROLL about Z, never yaw. A fin that stands UP would spin about its own long
		axis under a yaw and barely move.
	]]
	local scull = math.sin(t) * math.rad(current.scullAmp * amp)
	if J.TopFinJoint    then J.TopFinJoint.Transform    = CFrame.Angles(0, 0,  scull) end
	if J.BottomFinJoint then J.BottomFinJoint.Transform = CFrame.Angles(0, 0, -scull) end
	-- the rudder is not an engine: it trails the stroke and stays small
	if J.RearFinJoint then
		J.RearFinJoint.Transform = CFrame.Angles(0, math.sin(t - 0.9) * math.rad(current.rearAmp * amp), 0)
	end
end)
