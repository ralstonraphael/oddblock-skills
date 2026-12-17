# forma-roblox-modeling

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Build Roblox-ready hard-surface models (guns, launchers, tools, props, machines) by writing them as code in [Forma](https://github.com/wrong-nebula/forma), a ~1.7 MB Rust modeling engine made for AI agents. A 68-part toy launcher builds in about 0.14 s, so your agent can change one number, rebuild, look, and repeat as often as it needs.

Forma builds the model. Blender (optional) adds the Roblox stud look, studio lighting, exploded views, and the FBX for Studio.

## What's inside

| File | What it does |
|---|---|
| `SKILL.md` | The fast loop: reference pack, round parts that match every view, numbered versions, strict build, studded finish, Studio import |
| `references/model-routing.md` | Which image or vision model does which job, OpenRouter setup, costs, and the free no-API path |
| `references/prompts.md` | Prompts for the turnaround sheet, exploded diagram, build brief, critique, and the prompt you type to start a build |
| `references/textures.md` | 8 free starter textures (in `examples/textures/`), free CC0 texture libraries, and how to apply textures in Blender and Roblox |
| `references/language.md` | Every Forma primitive, op and topic with a tested line of code |
| `references/detail-recipes.md` | Rim rings, rivets, seams, glow strips, hazard stripes, grips, side profiles |
| `references/blender-to-forma.md` | Blender modifiers and habits, mapped to Forma, and what to keep in Blender |
| `references/roblox-pipeline.md` | GLB → FBX → Studio: scale, colours, collisions, pivots, triangle budget |
| `scripts/iterate.py` | The speed loop: a new numbered version, 4-view render and reference sheet on every save (~0.3 s) |
| `scripts/gen_reference.py` | OpenRouter: turnaround sheets, exploded diagrams, build briefs and critiques, several at once |
| `scripts/shapes.py` | Round parts: superellipse lofts, swept tubes, even path spacing |
| `scripts/forma_match.py` | Scores your model's side view against a reference picture (IoU + overlay sheet) |
| `scripts/render_views.py` | Blender: orthographic side/top/front/back + hero on white, to compare with a turnaround sheet |
| `scripts/render_studded.py` | Blender: studded Roblox-plastic studio render, `--explode` for a parts breakdown |
| `scripts/roblox_studs.py` | Copies the real stud texture from your own Roblox Studio install (once) |
| `scripts/make_textures.py` | Redraws the starter textures at any size |
| `scripts/glb_to_fbx.py` | Blender: Forma GLB → FBX for Roblox |
| `scripts/curves.py` | Rounds traced outlines: fillets every corner, bends long edges |
| `scripts/bench.sh` | Times your build |
| `examples/` | `gen_blaster.py` built from `blaster_turnaround.png` + `blaster_exploded_ref.png` (51 parts + 51 instances, with renders); `speargun.forma` (8 parts); `v1_traced/` = the older one-picture method |

## Needs

- Forma built from source (see SKILL.md). Native, not `npx`: the npm wrapper loses most of the speed.
- Python 3.9 or newer with NumPy and Pillow.
- Bring your own reference images or use the included examples. Optional [OpenRouter](https://openrouter.ai/models) calls cost money. Check current model availability and rates first.
- Blender for the optional finishing steps. Run these in a fresh background process.

## Try it locally

After [setup](SKILL.md), run the example from this skill folder. No API account is needed.

```bash
python3 scripts/iterate.py examples/gen_blaster.py --out runs/ --ref examples/blaster_turnaround.png
```

Open the newest `_cmp.jpg` in `runs/` to compare the reference and model. To build something else, try this request.

```text
Use forma-roblox-modeling to build a chunky toy crossbow for my Roblox game, about 4 studs long, orange and grey, then show me the four-side render.
```
