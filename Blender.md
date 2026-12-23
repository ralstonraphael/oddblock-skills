# Blender skills

> **All Oddblock skills are free.** If someone asks you to pay for the files, download them directly from [github.com/ralstonraphael/oddblock-skills](https://github.com/ralstonraphael/oddblock-skills).

Start with the [workflow router](skills/blender-workflow-router/SKILL.md) if your project needs several steps. For a single job, pick the closest skill below.

**Example request**

> Use blender-workflow-router to build a low-poly market stall for a game. Keep the awning editable. Show me the silhouette from the player camera, then export a GLB and check it in a clean scene.

Follow the [installation guide](README.md) and keep the `blender-*` folders together so the skills can find their shared references. To build or inspect a scene, your agent needs access to Blender through a configured connection or a local Blender executable. The skills include instructions and checklists only.

For pixel-textured animals, [Runehide](skills/runehide) is a separate, self-contained creature builder with eight body plans and automatic rigs. It runs with Python 3.10+ and Blender 5.2. If the creature should evolve, use [Beastforge](skills/beastforge), which makes three forms that share a skeleton and texture.

## Build a model

| What are you making? | Choose a skill |
| --- | --- |
| Objects and mechanical parts | [Blockout and cleanup](skills/blender-general-modeling/SKILL.md) · [Props](skills/blender-prop-modeling/SKILL.md) · [Hard surfaces](skills/blender-hard-surface-modeling/SKILL.md) · [Vehicles](skills/blender-vehicle-modeling/SKILL.md) |
| Characters and animals | [Characters](skills/blender-character-modeling/SKILL.md) · [Creatures](skills/blender-creature-modeling/SKILL.md) · [Sculpting](skills/blender-sculpting/SKILL.md) · [Retopology](skills/blender-retopology/SKILL.md) |
| Landscapes and buildings | [Environments](skills/blender-environment-modeling/SKILL.md) · [Vegetation](skills/blender-vegetation-modeling/SKILL.md) · [Architecture](skills/blender-architectural-visualization/SKILL.md) · [Geometry Nodes and generators](skills/blender-procedural-modeling/SKILL.md) |

## Choose a look

| What needs work? | Choose a skill |
| --- | --- |
| Art direction | [Visual style](skills/blender-style-direction/SKILL.md) · [Characters](skills/blender-character-art-direction/SKILL.md) · [World design](skills/blender-world-direction/SKILL.md) |
| Atmosphere and gameplay | [Mood](skills/blender-mood-direction/SKILL.md) · [Horror](skills/blender-horror-direction/SKILL.md) · [Game genre](skills/blender-game-genre-direction/SKILL.md) |
| Surfaces | [UVs](skills/blender-uv-unwrapping/SKILL.md) · [Materials](skills/blender-material-authoring/SKILL.md) · [Texture baking](skills/blender-texture-baking/SKILL.md) · [Look development](skills/blender-look-development/SKILL.md) |

## Animate and render

| What do you need? | Choose a skill |
| --- | --- |
| Motion and deformation | [Rigging](skills/blender-rigging/SKILL.md) · [Animation](skills/blender-animation/SKILL.md) · [Hair and fur](skills/blender-hair-grooming/SKILL.md) · [Cloth](skills/blender-cloth-simulation/SKILL.md) |
| Simulation | [Physics](skills/blender-physics-simulation/SKILL.md) · [Visual effects](skills/blender-visual-effects/SKILL.md) |
| Scene layout | [Scene assembly](skills/blender-scene-assembly/SKILL.md) · [Set dressing](skills/blender-set-dressing/SKILL.md) |
| Final image | [Camera](skills/blender-camera-cinematography/SKILL.md) · [Lighting](skills/blender-lighting/SKILL.md) · [Rendering](skills/blender-rendering/SKILL.md) · [Compositing](skills/blender-compositing/SKILL.md) |

## Prepare a game asset

[Optimize geometry](skills/blender-asset-optimization/SKILL.md) · [Create levels of detail](skills/blender-lod-generation/SKILL.md) · [Build collision meshes](skills/blender-collision-meshes/SKILL.md) · [Export](skills/blender-export/SKILL.md) · [Check the final asset](skills/blender-asset-qa/SKILL.md)

## Credits

Oddblock adapted [Blender Skills by arjun988 and contributors](https://github.com/arjun988/blender-skills/tree/8f778d2405a214b508d4c7d80742be8e43acdd52) into 40 connected skills with a workflow router, grouped reference guides and [production checks](skills/blender-workflow-router/references/blender-tech-artist/guide.md). Each Blender folder includes the [upstream MIT license](skills/blender-workflow-router/LICENSE).
