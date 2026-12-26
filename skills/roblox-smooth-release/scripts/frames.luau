--[[ Test tool, never publish it. Finds the long frames of a real play and what arrived in them.
Use: in the TEST place put this in a LocalScript named FrameProbe in ReplicatedFirst, start Play, play the
stretch that lags, then read the result from the client:
    return game.Players.LocalPlayer:GetAttribute("FrameReport")
Delete the script afterwards. BURN_MS above 0 adds that much work to every frame, to imitate a weak processor. ]]
local BURN_MS = 0
local LONG = 0.05 -- players feel frames above 50 ms

local Run = game:GetService("RunService")
local Players = game:GetService("Players")
local player = Players.LocalPlayer
local start = os.clock()
local arrived, arrivedBy = 0, {}
local early, later = {}, {}
local worst = {}

local function place(instance) -- "Workspace.Map.Shops": enough to know which model it was
	local names, node = {}, instance
	while node and node ~= game do
		table.insert(names, 1, node.Name)
		node = node.Parent
	end
	return table.concat(names, ".", 1, math.min(#names, 3))
end

game.DescendantAdded:Connect(function(instance)
	arrived += 1
	local ok, key = pcall(place, instance)
	if ok then
		arrivedBy[key] = (arrivedBy[key] or 0) + 1
	end
end)

local function top(counts)
	local list = {}
	for key, count in counts do
		table.insert(list, { key = key, count = count })
	end
	table.sort(list, function(a, b)
		return a.count > b.count
	end)
	local out = {}
	for i = 1, math.min(3, #list) do
		table.insert(out, `{list[i].key} {list[i].count}`)
	end
	return table.concat(out, " | ")
end

local function line(name, frames, seconds)
	if #frames == 0 then
		return `{name}: no long frames in {math.floor(seconds)} s`
	end
	table.sort(frames)
	return ("%s: %d long frames in %d s (%.1f a minute), median %d ms, worst %d ms"):format(
		name, #frames, seconds, #frames * 60 / math.max(seconds, 1), frames[math.ceil(#frames / 2)] * 1000, frames[#frames] * 1000)
end

local function report()
	local now = os.clock() - start
	table.sort(worst, function(a, b)
		return a.dt > b.dt
	end)
	local out = {
		line("First 60 s", early, math.min(now, 60)),
		line("Later", later, math.max(now - 60, 0)),
		("Lua memory now: %d MB"):format(gcinfo() / 1024),
		"Worst frames (second, length, new objects, where):",
	}
	for i = 1, math.min(12, #worst) do
		local f = worst[i]
		table.insert(out, ("%6.1f s %5d ms +%d %s"):format(f.at, f.dt * 1000, f.new, f.what))
	end
	player:SetAttribute("FrameReport", table.concat(out, "\n"))
end

local last, nextReport = os.clock(), 5
Run.PreRender:Connect(function()
	if BURN_MS > 0 then
		local t = os.clock()
		while os.clock() - t < BURN_MS / 1000 do
		end
	end
	local now = os.clock()
	local dt = now - last
	last = now
	if dt > LONG then
		table.insert(if now - start < 60 then early else later, dt)
		table.insert(worst, { at = now - start, dt = dt, new = arrived, what = top(arrivedBy) })
	end
	arrived = 0
	table.clear(arrivedBy)
	if now - start > nextReport then -- written every 5 s, so the last report survives a crash of the test
		nextReport += 5
		report()
	end
end)
