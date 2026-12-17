# Roblox GUI rulebook

Check a chunky Roblox interface one component at a time. The measurements below are examples from particular builds. Match the target design, device and control scheme.

## 0. Before writing a single Instance

**Decompose the reference into layers, out loud, before building.** For every component name the
surfaces: is that edge a bevel, a shadow, an inner shadow, or a highlight? Most bad Roblox UI is a
correct-looking flat Frame where the reference had four layers, and you cannot recover that by
tuning colours afterwards.

Then ask three questions:

1. **What owns each value?** A readout the game already draws elsewhere must not be rebuilt. Check
   before building — a second copy of the clock or ammo count is the easiest bug to ship and the
   hardest to notice.
2. **What is artwork and what is live?** See §11.
3. **What already exists that I should be styling instead of replacing?** See §19.

---

## 1. Visual hierarchy

Design the hierarchy *first*, as a ranked list, then assign sizes to match:

```
PRIMARY TITLE      largest, heaviest
ITEM NAME          strong
VALUE / CURRENT→NEXT   secondary
DESCRIPTION        quiet
```

Equal visual weight everywhere is the default failure. If everything is 18px, nothing is a title.

**Do not use small text because there is room for small text.** Roblox UI is read at gameplay
distance, often on a phone. Bias every size upward from what looks right on a desktop monitor.

---

## 2. Button construction

A dimensional button is **five layers**, in this order:

```
Button
├── Shadow        soft, tight, beneath
├── BottomBevel   the darker side — most of the perceived thickness
├── Face          the main coloured surface
├── Highlight     a light band across the top of the face
└── Content       icon / label
```

**The bevel provides the thickness, not the shadow.** If a button looks flat, the bevel is missing
or too thin — reaching for a bigger shadow instead is the classic wrong turn and produces §3's
failure.

**Never fake depth with a large semi-transparent duplicate Frame behind the button.** That is not a
shadow; it is a second button you can see through.

### Sizing the bevel

Only the lip below the face is ever visible. Size the bevel from **faceTop to bevelBottom**, never
full height anchored to the bottom.

> **Measured failure.** A tab bevel was built full-height anchored to its bottom edge, so its top
> sat 12px *above* the shorter face: every inactive tab wore a dark band across its top. Face ran
> 147..249, bevel 135..255. It read as "a second, differently shaped block behind the tab."
> **Detection:** assert `bevel.AbsolutePosition.Y == face.AbsolutePosition.Y` (overhang == 0).

---

## 3. Shadow construction

**Never default to:** clone the Frame → `Transparency = 0.5` → move it down a lot. That reliably
produces a visible background block.

A shadow should:

- sit **tightly** beneath the object (2–5px offset)
- **match the silhouette** — same width, same corner radius
- be softer/fainter than the face (transparency 0.80–0.92 for subtle work)
- be **completely hidden behind the object** except the few px that peek out

> **Measured failure, both directions.** First attempt: full-size frame, transparency 0.58, offset
> 6px down — plainly a translucent duplicate. Overcorrection: a narrow floating strip inset from
> the sides — fixed the duplicate look but matched no silhouette and read as a disconnected sliver.
> **What worked:** the object's own shape, same width, same radius, pushed down 4px.

### Where a shadow must NOT go

If a component deliberately overlaps another surface (a folder tab meeting its page), a shadow in
that seam draws the exact line the overlap exists to remove.

> **Measured failure.** A selected tab's shadow was a full-height frame offset 6px down. On the
> inactive tabs it was invisible (covered). On the selected one — deliberately in front of the page
> — those 6px landed in the join and painted a dark band across it. The overlap was already
> correct; the tab's own shadow was drawing the seam over it.

Ask which of the four is doing the work before adding anything: **bevel / drop shadow / inner
shadow / highlight.** Each has one job.

---

## 4. Corner-radius consistency

If a component has Face, Shadow, Bevel and Highlight, **their geometry must visually agree.**

Derive child radii from the component radius. A face at 16 with a shadow at 6 and a bevel at 20 is
a bug, not polish.

**Random arcs or partial borders in corners are always bugs.** They usually mean an overlay was
built at a previous radius and left behind.

> **Measured failure.** 28 objects were still rounding at 14 while their fills rounded at 16, so
> every overlay stuck out a couple of pixels at each corner — read as a rendering fault.

**The one legitimate exception:** a layer whose *only* visible part is a thin strip may need a
smaller radius, because the component radius would round that strip away entirely.

> A 6px-tall visible bevel lip at radius 8 rounds to nothing and the tab reads as *sitting on* the
> page; at radius 4 it reads as crossing into it. Compared on screen at both.

---

## 5. Tab systems

Tabs are **one coordinated system**, not N unrelated buttons.

| | Inactive | Active |
| --- | --- | --- |
| ZIndex | below the content panel | above it |
| Position | slightly recessed / lower | raised 3–6px |
| Colour | muted | selected hue |
| Bevel | normal | stronger |
| Shadow | subtle | tighter, and **never in the join** |

### The critical rule

**Do not make the selected tab read as active by extending a giant selected-colour Frame behind or
below the content.** Only the tab face carries the active colour. Overlap into the content panel is
**4–8px**, purely to hide that panel's top border under this one tab.

> **Measured failure.** A selected tab was made by stretching its coral Fill 19px past its box and
> adding a 40px foot. That is not a folder tab — it is a coloured rectangle hanging a third of a
> tab's height into the page. The correct build already existed (a Face with a darker Bevel lip);
> the code was overwriting it.

### Gaps between tabs

Small **positive** gap (2–4px at ~150px tab width). Negative padding is a trap.

> **Measured failure.** −3px padding was meant to tuck each tab behind its neighbour like folder
> dividers. What it produced: five pale tabs on a pale rail with their rounded top corners
> *intersecting*, drawing a scalloped V notch at every join and fusing them into one dented strip.
> **An overlap only reads as depth when the two surfaces differ in tone.**

### Connecting to the page

Measure the actual stack. There is usually more than one surface between the tab and the content
(a board, a viewport, the first row), and stopping short of any of them leaves a visible band.

> **Measured failure.** Board at y255, Cards viewport at y275, first row at y281. The tab stopped
> at 271 — short of all three — so a 10px strip of pale board showed through and read as a gap
> however well the tab itself was drawn.

---

## 6. Icons

**Do not make an icon small because it technically fits.** Judge the icon's visual weight against
the empty space around it.

- Icon wells / cards: icon ≈ **55–75%** of the well
- Tabs: icon height ≈ **35–50%** of the tab

### Reason in pixels, not fractions, when the container is also changing

> **Measured trap.** When a tab grew 40% taller, holding the icon's *fraction* would have grown the
> icon 40% too. Growing the fraction as well would have doubled it. The fraction went **down**
> (0.54 → 0.50) while the icon grew 38px → 49px. Always state the target in pixels and solve for
> the fraction.

---

## 7. Cards, panels and padding

- **`UIPadding` insets every child, not just text.** It will move your bevel, your icon well and
  your coin. If a child must ignore the padding, it cannot be a sibling of the padded content.

  > **Measured failure.** Padding added for a price label also shoved the button's Fill, Bevel and
  > coin. Fixed by nesting: `Buy → Group(UIListLayout) → Coin + Well(Price)`.

- **Nested boxes must not graze.** Edges that almost-but-don't touch read as misalignment. Either
  share the edge exactly or leave a deliberate gap.

- Prefer **inset** surfaces for wells/troughs and **raised** for buttons; do not use the same
  treatment for both.

---

## 8. Price buttons and grouped values

Treat **icon + value as one visual group**, centred together.

```
BAD   [ coin                          40 ]
GOOD  [        coin  40        ]
```

The button should fit the information, not stretch to a fixed width and leave a gap in the middle.

> **Measured failure.** A 136px price button held a coin, a 9px gap and a number — leaving ~15px of
> empty fill on each side, so it read as a capsule with something small rattling in it. Shortening
> to 112px and centring the pair fixed it, and gave the enlarged coin somewhere to go.

---

## 9. Typography mechanics (Roblox-specific traps)

- **`TextWrapped = false` set AFTER `TextScaled = true` silently disables TextScaled.** The label
  renders at its authored TextSize with no error. Set wrapping first, scaling last.
- **`TextScaled` + `AutomaticSize.X` fight each other** and produce runaway width. Pick one.
- `TextScaled` with no `UITextSizeConstraint` swings wildly with container size — always add one.
- A `UIStroke` with `ApplyStrokeMode.Border` on a TextLabel outlines the label's **rectangle**, not
  the glyphs. Use `Contextual`.

---

## 10. Dynamic data

**If it can change, do not bake it into an image.** Currency, health, ammo, timers, day counters,
prices, counts, upgrade values, progress bars — all live Roblox instances.

**Artwork provides the shell; UI provides the value.**

Corollary: when adopting authored art as a shell, the system that owns the value must keep owning
it. Reparenting a label out from under its owner fails *silently* — the label keeps its authored
text and the HUD looks correct while the clock is frozen.

> **Measured failure.** Stealing a label before its owner had resolved `WaitForChild` froze a clock
> at its authored "5:00". Fixed with a `LabelsBound` attribute handshake.

---

## 11. HUD

Ask of every element: **"does the player need this every second?"** If not, it is not HUD.

Alternatives, in order of preference: world-space prompt → contextual popup → temporary banner →
menu/shop screen.

- Do not fill empty screen space merely because it exists.
- Respect Roblox's own furniture: topbar, player list, hotbar. UI there is invisible or unclickable
  on a real client even though it looks fine in a small Studio viewport.
- `GuiService:GetGuiInset()` returns `(0,0)` during early client startup — it cannot position
  anything at mount time. Give the element an inset-respecting ScreenGui instead.
- HUD plates must be `Active = false`. An Active GuiObject swallows the click, and a plate near the
  lower right sits exactly where the fire button is.

---

## 12. World-space prompts

If the player must interact with a **specific object**, the prompt belongs **on that object**, not
on the screen. `[E] PICK UP FISH` goes over the fish.

Screen-space instructions that name a world object force the player to read, then search.

Build world prompts with **fixed proportions and no layout objects** — see §9 for why `TextScaled`
plus `AutomaticSize` escapes its container.

---

## 13. Decoration

**Decoration is anchored to the component it belongs to, never to the viewport.**

- Header art → clipped inside the header (`ClipsDescendants`)
- Corner art → anchored to the outer frame's corner
- Background bubbles → behind functional UI, at a z below everything that carries information

**Decoration must never cover a value.**

> **Measured failure.** Corner coral covered the footer's `$2000` and `$80`. Fixed by anchoring the
> art by its *inner* edge and moving the footer content inboard.

Overlays inside a layout host become **layout items**. A gloss or shadow added as a child of a
`UIListLayout` frame becomes another row; added as a sibling in the rail, it becomes another tab.

> **Measured trap.** A per-tab drop shadow had to be a *child* of the tab, not a sibling — as a
> sibling in the `UIListLayout` rail it would have become a sixth tab and divided the width six
> ways.

---

## 14. Animation and interaction states

**Hover must be obvious.** The recurring failure is timidity.

- Hover: scale **1.05–1.10** for most buttons; up to 1.20 for large playful shop controls
- Press: **0.90–0.94**, plus a small downward motion
- The **spread** hover→press is what sells it: aim for ≥ 20 percentage points
- Easing matters as much as the number: `Back` overshoots slightly and settles, which reads as a
  physical object being picked up. `Quad` at the same amplitude reads as nothing.
- Duration ≥ 0.12s, or the overshoot has no room to be seen

> **Measured failure.** Hover went 1.02 → 1.05 → 1.08 → 1.13 → 1.20 across five rounds of "make it
> more obvious." Start bolder and tune down.

**One owner per animated property.**

> **Measured failure.** Two systems tweened the *same* `UIScale` — a generic decorator to 1.05 and a
> panel skin to 1.02. Both fired on MouseEnter; the last connection won, so hovering produced a 2%
> grow that read as nothing happening. One system now owns the scale; the other owns only the face
> sink it alone can do.

**Never use an attribute as an "already wired" marker on anything that gets cloned.**

> **Measured failure.** A decorator marked each button with a `Wired` attribute. **Attributes
> survive `Clone()`.** The startup sweep marked the *template*, so every card cloned from it was
> skipped while inheriting a dead `UIScale`. Tabs worked (built before the sweep reached the
> template) and cards did not — a maddeningly specific symptom. Use a weak-keyed table instead;
> a table cannot be cloned.

---

## 15. Layering and ZIndex

Under `ZIndexBehavior.Global` a child's ZIndex is **absolute** — parent nesting saves nothing.

**Allocate ZIndex in ranges per component, not as single numbers.** A component with shadow, bevel,
face and content needs *four consecutive levels*, and two such components either side of a divider
need eight plus the divider.

Write the map in a comment:

```
z2     panel background
z3     tab-row backing
z4-7   inactive tab      shade, bevel, face, icon
z8     content panel
z9-12  active tab        shade, bevel, face, icon
```

**Audit occupancy before assuming a layer renders.**

> **Measured failure.** The panel's own background was an opaque frame at z2 while the inactive
> tabs' four layers sat at 1, 2, 3, 4. Their shadow at z1 was *behind the panel it was drawn on*
> and had never rendered — through several passes of "tuning" it. A one-line occupancy dump found
> it instantly.

---

## 16. Responsive UI

Size in **scale**, not pixels. Reach for `UDim2.fromScale`, `UIAspectRatioConstraint` (set
`DominantAxis`), `UISizeConstraint`, `UITextSizeConstraint`, `UIListLayout`/`UIGridLayout` first.

Where a cluster must be pixel-authored, anchor it to its screen corner and put a viewport-driven
`UIScale` on that cluster — scaling about its own anchor keeps it pinned.

**Check the viewport before judging a layout.** A docked-panel Studio window can be ~544px wide,
which makes a HUD authored for 1080p look broken and sends you chasing bugs that do not exist.

**Test at ≥ 3 viewport sizes before declaring a spacing fix correct.**

> **Measured failure.** `ScrollBarInset.ScrollBar` was added to fix uneven margins and made them
> *worse* — Roblox only reserves the space when the bar is actually needed. Caught only by measuring
> at four resolutions; it looked fine at the authoring size.

---

## 17. Scaling a model or panel for a first-person / close view

**At arm's length you see thickness, not length.** When scaling anything that sits near the camera,
match its **cross-section** to a known-good reference, not its length.

> **Measured failure, twice.** A weapon matched on length came out 1.84 studs deep against a
> known-good 1.30 and read as "enormous". An imported replacement matched on length again came out
> 3.30 deep. Both fixed by solving for cross-section instead.

**When you replace an asset, retune the numbers that were measured against the old one.** They are
not wrong; they are calibrated to something that no longer exists.

---

## 18. Do not stack fixes on broken layers

**Audit the existing hierarchy before adding anything.** If a component already has a shadow, a
bevel and an overlay from a previous pass, adding a fifth layer to compensate for a bug in the
second guarantees the next person inherits five.

Before modifying a component, ask **"what specifically is wrong?"** and change that. Once a UI is
approximately correct, prefer **targeted refinement over rebuilds** — repeated full rewrites of a
working system because of one radius or spacing issue is how regressions get introduced.

Strip stale overlays explicitly when re-skinning. A disabled or invisible leftover is not inert: it
still occupies a slot in a layout and still counts against instance budgets.

---

## 19. Style through the project's theme

If the project has a Theme module (radii, palette, constructors), build **every** new panel out of
it. Hand-rolled constants look identical on day one and diverge by day ten: restyling costs one
line in a themed panel and hundreds of instance edits in an unthemed one.

If there is no theme yet, make one before building the second screen.

---

## 20. Visual QA loop — not optional

**A GUI task is not finished because the Frames exist, the function works and the colours roughly
match.** It is finished when it visually holds up next to the reference.

```
1. capture the implemented UI            shot.py or a supplied capture
2. compare against the reference
3. list the 3–5 LARGEST visual differences
4. fix them
5. capture again — a flagged cell is not resolved by assertion
```

When a reference image exists, compare each of these explicitly:

`PROPORTIONS · ICON SIZE · FONT SIZE · PADDING · CORNER RADII · DEPTH · SHADOWS · ZINDEX · COLOUR ·
ALIGNMENT · DECORATION · INTERACTION STATES`

### Measure, do not glance

Numbers that settle arguments a screenshot cannot:

| Question | Measurement |
| --- | --- |
| Does the bevel overhang? | `bevel.AbsolutePosition.Y - face.AbsolutePosition.Y` |
| Do radii agree? | dump every `UICorner.CornerRadius` in the component |
| Is a layer rendering? | dump ZIndex occupancy per level under the panel |
| Is hover working? | read `UIScale.Scale` while hovering vs neighbours |
| Do tabs fuse? | gap between neighbours' `AbsolutePosition.X + AbsoluteSize.X` |
| Is the join clean? | tab bottom vs every surface beneath it |
| Does it survive resize? | re-measure margins at 3+ viewport sizes |

Use [the GUI checks](../templates/guilint.lua) on a test copy for structural issues.

A glance is not a check. A number is.

---

## 21. Honest reporting

- If a check could not be run, say so — do not let an environment limitation (frame rate, missing
  permission) stand in for a conclusion. Find a measurement that *is* valid at that limitation.
- A fix that cannot fire is not a fix. Verify the condition you are guarding on can actually occur
  before claiming the bug is closed.
- After any edit that touches comment delimiters, **verify the script still compiles.** A stray
  long-bracket terminator disables an entire file, and the symptom appears somewhere unrelated.
</content>
