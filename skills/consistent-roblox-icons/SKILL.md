---
name: consistent-roblox-icons
description: Analyze an icon pack and create matching custom Roblox HUD, inventory, shop, or item icons. Use when a user wants to extract a reusable icon style spec, write generation prompts, or review a batch for visual consistency at small UI sizes.
---

# Consistent Roblox icons

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Start with original icons or a pack the user has permission to use for this workflow. Before attaching files to an external service, check that the user permits the upload and the pack allows it. If sharing the references is off limits, describe the style locally and use only the written spec. Produce a reusable spec, a prompt for the new subjects, and a side-by-side check against the references. Use [the copyable prompts](references/prompts.md) when handing the workflow to a user or another model.

## 1. Analyze the reference icons

- Use three or four icons from the same pack and variant when available. Pick references that represent the intended silhouette, perspective, and complexity. When variants differ, follow the user's chosen example.
- Inspect the actual images. Describe outline color and weight, silhouette and corner shapes, viewing angle, fill and shading, highlight placement, shadow, amount of interior detail, transparent padding, and how much of the canvas the icon fills.
- Distinguish shared rules from details specific to a subject. Give measurable values only when you can measure them, and identify the canvas size used. Call out ambiguous traits instead of guessing.
- Save the result as a compact style spec. Use it as the baseline for the whole batch. Keep the pack references separate from any sketches or model images that describe a new subject.

## 2. Generate one icon at a time

- Reuse the same reference images and style spec. For each icon, add its subject, identifying features, and intended UI size. Keep the framing, lighting, outline, and detail level stable across the batch.
- Generate images when authorized and available. Otherwise, return a complete prompt and identify any permitted references that would help.
- Ask for one centered icon per square image. Request a transparent background, consistent margins, no text, and enough negative space for the silhouette to read. Export one transparent PNG per icon. Use 512 × 512 when no source size is specified, and verify the actual alpha channel.

## 3. Check at game size

- Put the new icons next to the originals at the same visual scale. Check at the intended UI size. If that size is unknown, start at 48 px and test on light and dark backgrounds.
- Look for a heavier outline, extra shading or detail, different light direction, uneven padding, a weak silhouette, or leftover pixels around the edge. Name the specific mismatch and revise the affected icon using the original spec.
- Return the PNGs that were produced, a mixed contact sheet when available, and any open mismatches. If only the spec and prompts were produced, make that clear.

## Example

If a pack uses a dark navy outline, two or three flat shades per color, and a small upper-left highlight, preserve those traits on a new gold crown. Compare the crown with a star, trophy, and lock from that pack. At 48 px, its three points and center gem should still read.
