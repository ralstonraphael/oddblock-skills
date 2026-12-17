---
name: roblox-pet-vfx
description: Design, build, or repair anime-style Roblox pet and creature VFX that grow out of moving anatomy. Use for natural skin emission, moving coats, species-specific particle emission, habitat and rarity variants, or a roster that looks like the same aura on every animal. For isolated UI effects or generic flipbook drawing, use a sprite workflow instead.
---

# Roblox pet VFX

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Start with the part that makes the creature recognizable. A convincing result still reads as that animal with the habitat and rarity layers muted. Use the flaming mane example as a quality reference. Give other animals their own behavior.

## Pick an actual feature

1. Check the destination and the user's scope. An offline preview can use the supplied geometry. For game work, identify the actual live clone path, pose controller, graphics settings and existing effects. Respect the project's Studio coordination, save and publication instructions. A request for an example grants no live edit.
2. Inspect one rig per construction family. Use [scripts/inspect.luau](scripts/inspect.luau) in Studio Edit on selected models, or pass a list of models to its inspect function. Compare dimensions, bind pose, part names and materials with the source assets. One imported mesh can contain half the animal even if it is named Body. An Ear can be a tiny face marking. Confirm from front and side views.
3. Write a plan per animal with its primary feature first, a second moving feature and one quieter accent. Specify where material holds light, where it sheds particles, what breaks away and how it moves. The most recognizable landmark can guide the design without being the source of every particle. Check for missing left/right pairs and merged details. Prefer real details such as separate tail tufts, gill fans, antlers and claws. For partial rigs, document and visually check the nearest silhouette substitute.
4. Keep eyes and expressions readable at gameplay distance. For a roster, record actual part coverage for every species. Treat a fallback on the body as a review item, even when the script runs.

## Build the effect from the skin outward

- Keep resting light steady. A coat should keep its color and intensity while individual flames curl, bubbles rise or leaves drift away. Avoid clocked brightness, repeated size changes and simultaneous bursts. Reserve a visible pulse for an explicit request or a real gameplay event.
- Distribute emission over actual skin. Sample shoulders, flanks, back, wing membranes, feather rows, tail bands or other broad areas that fit the animal. Use a tip only if the anatomy suggests an effect there. Keep the face readable. Highlight a mane with fire where it grows, let surface bubbles slip off a fish and let petals lift from across a crane's plumage.
- Separate the material and any fixed art from loose particles. Keep attached art steady through its full lifetime. Let free particles start at independently sampled positions with irregular spacing, speed and lifetime. Check two copies of the same pet for synchronized behavior. See [references/surface.md](references/surface.md) for implementation.
- Start with the species. Examples include a wave crest at a dorsal ridge, a line of frost along a wing that fractures into shards, or petals opening from a feather edge. Let habitat change the drifting debris. Let rarity affect color, light or a secondary accent. Preserve existing gameplay ranks. Check Common as carefully as Mythic.
- For custom artwork, run [scripts/draw.py](scripts/draw.py) in a fresh working directory with Python 3 and PhotoCraft CLI installed. It creates eight paired 4×4 sheets and an editable document. Run it in a new directory for each revision. The script looks for [PhotoCraft](https://github.com/storytold/photocraft) as `photocraft-cli` on PATH. These sheets are optional accents. Inspect a tinted animation at actual in-game scale. See [references/surface.md](references/surface.md) for registration and playback.
- Give clients ownership of presentation. Cull distant emitters, cap active pets, keep the defining feature in reduced detail and respect reduced motion. Preserve existing pose and inventory code. Avoid adding global bloom for a local change.

## Prove it

Watch each test for at least twelve uncut seconds at normal speed. Look for recurring beats, especially when a long-lived texture expires, and a concentration of particles at the extremities. Compare identical poses with effects off, skin only and full motion. Look at a moving wing, a tail from behind, a small body, a large body, a crowded pen and the lowest detail setting. A halo that can be moved unchanged between pets, a floating bright dot, an eye covered by particles or a white patch with no colored edge calls for another pass. Adjust the attachment and timing before increasing intensity.

Run the coverage check in [references/surface.md](references/surface.md). Report what was tested visually separately from automatic checks. Deliver a short motion comparison, the per-rig mapping and the actual installation state. State when a skin effect uses an existing mask or a proxy instead of a newly painted UV bake.
