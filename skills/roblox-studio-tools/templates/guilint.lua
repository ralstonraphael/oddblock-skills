--[[
	GuiLint -- catches the GUI mistakes that survive code review and only show up on a real screen.

	Run via execute_luau. Client datamodel during Play audits the live PlayerGui (the useful one --
	it sees runtime-built UI and real geometry); Edit datamodel audits StarterGui.

		local MODE = "runtime"   -- or "starter"

	Every check here corresponds to a bug that actually shipped and had to be found by eye:

	  1. TEXT STROKE BOXES. A UIStroke on a TextLabel with ApplyStrokeMode.Border outlines the
	     label's RECTANGLE, not its glyphs, so every piece of text gets a box drawn round it.
	     Contextual is what outlines text. This one hit 105 labels at once.
	  2. RESERVED ZONES. Roblox draws its own topbar, player list and hotbar. UI placed there is
	     invisible or unclickable on a real client even though it looks fine in a small viewport.
	  3. CLUSTER OVERLAP. Two HUD groups colliding.
	  4. OFF-SCREEN.
	  5. DUPLICATE READOUTS. The same value rendered twice by different systems -- the classic
	     result of adding a HUD element the game already had somewhere else.
	  6. UNSCALED CLUSTERS. Authored in raw pixels with nothing to adapt them, so a layout built
	     at 1080p collapses in a smaller window.
	  7. TEXTSCALED WITHOUT BOUNDS. Renders enormous or unreadable depending on the container.

	Findings are advisory: a deliberate full-bleed backdrop trips OFF-SCREEN, and a legitimately
	repeated label trips DUPLICATE. Read them, do not obey them.
]]
local MODE = "runtime"

local Players = game:GetService("Players")
local camera = workspace.CurrentCamera
local viewport = camera and camera.ViewportSize or Vector2.new(1280, 720)

local roots = {}
if MODE == "runtime" then
	local pg = Players.LocalPlayer and Players.LocalPlayer:FindFirstChild("PlayerGui")
	if not pg then
		return "no PlayerGui -- run this in the Client datamodel while playing"
	end
	for _, g in ipairs(pg:GetChildren()) do
		if g:IsA("ScreenGui") and g.Enabled then
			table.insert(roots, g)
		end
	end
else
	for _, g in ipairs(game:GetService("StarterGui"):GetChildren()) do
		if g:IsA("ScreenGui") and g.Enabled then
			table.insert(roots, g)
		end
	end
end

local findings = {}
local function report(kind, where, detail)
	table.insert(findings, ("[%s] %s\n        %s"):format(kind, where, detail))
end

-- Roblox's own furniture. Approximate but measured; generous enough to catch real collisions.
local reserved = {
	{ name = "topbar",      x1 = 0, y1 = -58, x2 = viewport.X, y2 = 0 },
	{ name = "player list", x1 = viewport.X - 260, y1 = 0, x2 = viewport.X, y2 = 260 },
	{ name = "hotbar",      x1 = viewport.X / 2 - 300, y1 = viewport.Y - 90,
	  x2 = viewport.X / 2 + 300, y2 = viewport.Y },
}

local function box(o)
	local p, s = o.AbsolutePosition, o.AbsoluteSize
	return { x1 = p.X, y1 = p.Y, x2 = p.X + s.X, y2 = p.Y + s.Y }
end
local function hit(a, b)
	return a.x1 < b.x2 and b.x1 < a.x2 and a.y1 < b.y2 and b.y1 < a.y2
end
local function area(b)
	return math.max(0, b.x2 - b.x1) * math.max(0, b.y2 - b.y1)
end
local function overlapArea(a, b)
	return math.max(0, math.min(a.x2, b.x2) - math.max(a.x1, b.x1))
		 * math.max(0, math.min(a.y2, b.y2) - math.max(a.y1, b.y1))
end

-- Deliberate layering, not a collision: a backing plate sits behind its label and encloses it.
-- Without this the checker flags every plate/label pair in the game and buries the real findings.
local function encloses(a, b, slack)
	slack = slack or 4
	return a.x1 <= b.x1 + slack and a.y1 <= b.y1 + slack
	   and a.x2 >= b.x2 - slack and a.y2 >= b.y2 - slack
end

-- A UIScale anywhere up the chain scales this element, so only the element's own children is
-- the wrong place to look -- a parent can scale the whole panel.
local function hasScaler(obj, stopAt)
	local node = obj
	while node and node ~= stopAt.Parent do
		if node:FindFirstChildOfClass("UIScale") or node:FindFirstChildOfClass("UISizeConstraint") then
			return true
		end
		node = node.Parent
	end
	return false
end

---------------------------------------------------------------- per-descendant checks
local texts = {}
for _, root in ipairs(roots) do
	for _, d in ipairs(root:GetDescendants()) do
		if d:IsA("UIStroke") and d.Parent and d.Parent:IsA("TextLabel")
			and d.ApplyStrokeMode == Enum.ApplyStrokeMode.Border then
			report("TEXT BOX", d.Parent:GetFullName(),
				"UIStroke is Border on a TextLabel: draws a rectangle round the label, not the "
				.. "glyphs. Use Enum.ApplyStrokeMode.Contextual.")
		end

		if (d:IsA("TextLabel") or d:IsA("TextButton")) and d.TextScaled
			and not d:FindFirstChildOfClass("UITextSizeConstraint") then
			report("UNBOUNDED TEXT", d:GetFullName(),
				"TextScaled with no UITextSizeConstraint: size swings with the container.")
		end

		if (d:IsA("TextLabel") or d:IsA("TextButton")) and d.Visible then
			local t = tostring(d.Text)
			if #t > 0 and #t <= 16 and t:match("%w") then
				texts[t] = texts[t] or {}
				table.insert(texts[t], d:GetFullName())
			end
		end
	end
end

---------------------------------------------------------------- top-level cluster checks
local clusters = {}
for _, root in ipairs(roots) do
	for _, child in ipairs(root:GetChildren()) do
		if child:IsA("GuiObject") and child.Visible then
			local b = box(child)
			if area(b) > 100 then
				table.insert(clusters, { name = child:GetFullName(), obj = child, b = b,
					root = root, full = area(b) > (viewport.X * viewport.Y) * 0.6 })
			end
		end
	end
end

for _, c in ipairs(clusters) do
	if not c.full then
		if c.b.x1 < -1 or c.b.y1 < -1 or c.b.x2 > viewport.X + 1 or c.b.y2 > viewport.Y + 1 then
			report("OFF-SCREEN", c.name,
				("x %d..%d  y %d..%d  in a %dx%d viewport")
					:format(c.b.x1, c.b.x2, c.b.y1, c.b.y2, viewport.X, viewport.Y))
		end
		for _, z in ipairs(reserved) do
			if hit(c.b, z) then
				report("RESERVED ZONE", c.name,
					("overlaps Roblox's %s -- hidden or unclickable on a real client"):format(z.name))
			end
		end
		-- Pure-offset sizing with nothing to adapt it: fine at the size it was authored,
		-- broken everywhere else.
		local sz = c.obj.Size
		if sz.X.Scale == 0 and sz.Y.Scale == 0 and not hasScaler(c.obj, c.root) then
			report("UNSCALED", c.name,
				("fixed %dx%d px with nothing to adapt it: will not survive another viewport")
					:format(sz.X.Offset, sz.Y.Offset))
		end
	end
end

for i = 1, #clusters do
	for j = i + 1, #clusters do
		local a, b = clusters[i], clusters[j]
		if not a.full and not b.full and hit(a.b, b.b)
			and not encloses(a.b, b.b) and not encloses(b.b, a.b) then
			-- Grazing edges are usually intentional adjacency; only a real bite is worth saying.
			local smaller = math.min(area(a.b), area(b.b))
			if smaller > 0 and overlapArea(a.b, b.b) / smaller > 0.15 then
				report("OVERLAP", a.name, ("collides with %s (%d%% of the smaller)")
					:format(b.name, math.floor(100 * overlapArea(a.b, b.b) / smaller)))
			end
		end
	end
end

for t, where in pairs(texts) do
	if #where > 1 then
		local roots_seen = {}
		for _, full in ipairs(where) do
			roots_seen[full:match("^[^%.]+%.?[^%.]*") or full] = true
		end
		local n = 0
		for _ in pairs(roots_seen) do n += 1 end
		if n > 1 then
			report("DUPLICATE", ("%q appears %d times"):format(t, #where),
				table.concat(where, "\n        "))
		end
	end
end

---------------------------------------------------------------- report
local header = ("GuiLint (%s)  viewport %dx%d  %d ScreenGui, %d clusters")
	:format(MODE, viewport.X, viewport.Y, #roots, #clusters)
if #findings == 0 then
	return header .. "\n\nno findings"
end
table.sort(findings)
return header .. ("\n\n%d finding(s)\n\n"):format(#findings) .. table.concat(findings, "\n")
