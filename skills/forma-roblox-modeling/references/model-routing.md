# Choosing reference images

## Local workflow

Start from an existing sketch, photo, design brief or the [bundled turnaround](../examples/blaster_turnaround.png). The modeling, comparison and rendering tools run locally. A side profile is useful for checking outlines. Add top and front views for width, plus an exploded view when you need to see how pieces join.

## Optional image and vision calls

The [reference helper](../scripts/gen_reference.py) sends the prompt, supplied parts list and any selected reference files to OpenRouter. Get permission for both disclosure and cost before making a request. Use only material you can share. Keep credentials out of chat, project files, command history and screenshots.

1. Preview the prompt locally with `python3 scripts/gen_reference.py turnaround --idea "toy water blaster" --dry-run`. This shows the selected model and number of requests without checking credentials or making a network call.
2. Check the [current model catalog and pricing](https://openrouter.ai/models) for the chosen model ID. Model availability and rates change. The helper accepts `--model` to override its defaults. Each variant requested with `-n` makes another call.
3. For a paid request, configure `OPENROUTER_API_KEY` privately through your environment or secret manager. Use a limited [API key](https://openrouter.ai/keys). Remove `--dry-run` only after approval.
4. Review results in the output folder, which defaults to `refs/`. If a request fails, check for partial results before considering a retry. Keep the original budget and permissions in force.

| Goal | Mode | Input |
| --- | --- | --- |
| See several views of the same prop | `turnaround` | `--idea` and optional `--parts` |
| Inspect how separate parts fit | `exploded` | `--ref` with the chosen sheet |
| Write a modeling brief | `describe` | One or more `--ref` images |
| Compare geometry with a brief | `critique` | Two `--ref` images, reference first and model second |

Use `--tier draft`, `--tier default` or `--tier final` for the image presets. Vision calls use a separate text response model. You can also use the [prompt templates](prompts.md) in an image tool you already use, subject to the same sharing and cost limits.
