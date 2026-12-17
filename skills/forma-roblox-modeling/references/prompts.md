# Prompts that make good references (and good builds)

A model built from one pretty picture comes out wrong in every view but that one. These prompts make a **reference pack**: the same object from every side, plus how its parts come apart. Then a vision step turns the pack into a written build brief.

Fill in the `{...}` parts. `scripts/gen_reference.py` sends these exact templates to OpenRouter. Without an API key, paste them into any chat app that makes images (see `model-routing.md`).

## Rules that make the difference

- **Describe the layout in words, like a designer would.** Say where the hand goes, what the finger presses, what feeds what, and what sits on top. Image models draw nonsense layouts when you only give a vibe (an optic in front of the power cell, two grips).
- **Plain white background, flat orthographic views, no perspective in the side, top or front panels.** You will measure these in pixels.
- **One sheet, many views.** All views in ONE image agree with each other. Separate images of "the same" object never do.
- **Name the colours by job.** Main body, frame, trim, one glow accent: about 60/30/10.
- **Say "rounded" and "no long straight edges"** for toy or game props, or you get a slab.
- For a stylized toy, specify the material, rounded shapes, proportions and palette. Keep the reference faithful to the intended prop.
- **Ask for 3 or 4 variants at once with the cheap model and pick one.** Do not polish a reference; polish the model.

## 1. Turnaround sheet (the main reference)

```
Product design turnaround sheet for {OBJECT, e.g. a chunky plastic TOY sci-fi water blaster} ({USE, e.g. a prop for a cartoon Roblox game}).
Clean white background, thin grey frames, small labels. Layout in 3 rows:
Row 1, wide: SIDE VIEW, flat orthographic profile, {FRONT END, e.g. nozzle} pointing right.
Row 2: TOP VIEW (orthographic, {FRONT END} right) | FRONT VIEW (looking straight at the {FRONT END}) | BACK VIEW.
Row 3: one 3/4 perspective view from front-left and slightly above.
Exactly the SAME object in every panel: identical proportions, colours and parts.

The object, designed so it makes physical sense:
- {PART 1: shape, size relative to the whole, material, colour}
- {PART 2: where it attaches and why, e.g. "a pistol-style handle under the rear half, leaning back 18 degrees, finger grooves on its front"}
- {PART 3 ...}
- {DETAILS: trim stripes, glow lines, screws at the joints}
All edges rounded, all long contours gently curved. Clean cel-shaded concept art, soft shading, crisp dark outlines.
```

## 2. Exploded diagram (send the turnaround sheet with it as a reference image)

```
Using the exact {OBJECT} from this turnaround sheet (same shapes, proportions and colours), draw ONE exploded-view assembly diagram on a clean white background: side view, {FRONT END} pointing right, every separate part pulled apart along thin dashed guide lines so you can see how it fits together.
Separate parts: {LIST EVERY PART, including small ones: inlays, caps, rings, lever, screws}.
Each part keeps its real rounded 3D shape (show soft shading so the roundness is clear) and is labelled with a short plain name. Same cel-shaded concept art style with crisp dark outlines.
```

The labels become your part names in the Forma file. `examples/blaster_exploded_ref.png` was made with this prompt.

## 3. Close-ups of the hard parts (optional, when one area confuses the build)

```
Using the exact {OBJECT} from this turnaround sheet, draw a 2x2 grid of close-up views of the {HARD AREA, e.g. handle, lever and finger loop}: side, front, top, and 3/4. Same style, white background, labels. Show clearly how {THE CONFUSING JOINT} connects.
```

## 4. Describe the pack into a build brief (vision model, before any code)

```
You are briefing a 3D modeler who will build this object as code from simple rounded parts.
From these reference images, write a build brief:
1. Overall size ratios: length : height : width, measured from the side and top views.
2. Every part, in assembly order: name, shape (capsule, tapered tube, rounded box, torus...), which view shows its width and its height, what it attaches to, colour.
3. What is RAISED off the surface and what is CUT INTO it (grooves, vents, recessed trim).
4. Anything the views disagree on, and which view to trust.
5. Three things a careless modeler would get wrong.
Plain numbered lists, no prose.
```

Put the brief at the top of the generator file as a comment, and build from it.

## 5. Critique a render against the reference (vision model, every few versions)

```
Image 1 is the reference sheet. Image 2 is a 4-view render of the current 3D model (side, back, top, 3/4).
List the 5 biggest differences, worst first. For each one: the part, the view where it shows, what is wrong (too thick, wrong angle, missing, floating, poking through another part), and how to fix it in numbers (e.g. "handle 15% too short, lean it back about 10 more degrees").
Then list anything that does not make physical sense (a hand could not hold it, parts float or clip).
```

## 6. Asking the agent to build (the prompt a person types)

```
Use the forma-roblox-modeling skill. Build {OBJECT} for my Roblox game.
References: {refs/turnaround.png, refs/exploded.png} (or: make them first with gen_reference.py).
Style: {e.g. chunky rounded toy, Splatoon/Nerf}. Colours: {main / frame / trim / glow}.
Iterate fast with scripts/iterate.py and show me a compare sheet every ~5 versions.
Finish with a studded render, an exploded view and an FBX for Studio.
```
