---
name: roblox-studio-tools
description: Audit a Roblox Studio interface, spot layout collisions, and compare reference images with playtest screenshots. Includes GUI checks, a cross-platform image comparison and optional macOS window capture.
---

# Check a Studio interface

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Start with the same screen, camera, UI scale and device on both sides. Compare an initial state and an active one, such as a shop with a long price, a selected item or an open keyboard. Keep the original screenshots.

## Compare two images

Use Python 3 with Pillow and NumPy. Run from the skill folder with paths to your files. Use a fresh output folder for each comparison.

```sh
python3 scripts/gui_compare.py diff target.png current.png --grid 6x4 --out checks/shop-01
```

Read the dimensions and aspect-ratio difference first. The [comparison script](scripts/gui_compare.py) resizes the second image to the first for scoring. A large difference in framing will change many cells at once. Inspect the heatmap, identify the largest real layout problem, then make one focused change and compare again. Animated scenery can dominate a score. Isolate the affected panel before judging it.

## Capture options

Any platform can use supplied screenshots. For local macOS Studio windows, [shot.py](scripts/shot.py) needs Python, Pillow, pyobjc-framework-Quartz and permission to capture the target window. Use a trusted terminal and confirm only the intended Studio window is available on the current desktop. The crop is approximate. If a panel is cut off, capture the full window or use a fractional crop.

```sh
python3 scripts/shot.py --list
python3 scripts/shot.py --viewport --out current.png
```

Keep captures local and check for private information before sharing. A blank preview can mean that the window is minimized or on a different desktop. Use a supplied screenshot when capture is unavailable.

## Test the cause

In an authorized test session, review and run [guilint.lua](templates/guilint.lua) on the client for the live PlayerGui, or set `MODE` to `starter` to inspect StarterGui in Edit. It reports bounds, text outlines, possible duplicated labels, reserved areas and overlaps. Treat findings as leads. Inspect intended backgrounds and overlays before changing anything.

Use the [GUI rulebook](references/gui-rulebook.md) for tabs, bevels, responsive scaling, text, shadows, layering and interaction bugs. Recheck a phone viewport, a desktop viewport and the actual input paths the screen supports. State which screens and devices were tested. A passing image comparison says nothing about whether the buttons work.
