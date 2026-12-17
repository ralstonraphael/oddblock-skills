#!/usr/bin/env python3
"""Make the reference pack (and vision checks) through OpenRouter, cheaply and in parallel.

    # Set OPENROUTER_API_KEY privately for paid calls. Preview with --dry-run first.
    python3 gen_reference.py turnaround --idea "chunky toy sci-fi water blaster" --parts parts.txt -n 3
    python3 gen_reference.py exploded   --ref refs/turnaround_01.png --parts parts.txt
    python3 gen_reference.py describe   --ref refs/turnaround_01.png --ref refs/exploded_01.png
    python3 gen_reference.py critique   --ref refs/turnaround_01.png --ref runs/v12_quad.png
    python3 gen_reference.py custom     --prompt "..." [--ref img.png]

--parts is a text file (or a quoted string) with one line per part, written like the examples in
references/prompts.md. -n N makes N variants at the same time; pick one, do not polish it.
--model overrides the default (cheap) model; --tier draft|default|final picks from the table in
references/model-routing.md. --dry-run prints the request without spending anything.
Images go to --out (default refs/) as <kind>_01.png, _02.png ... and are never overwritten.
"""
import argparse
import base64
import concurrent.futures as cf
import json
import os
import re
import sys
import urllib.error
import urllib.request

API = "https://openrouter.ai/api/v1/chat/completions"
TIERS = {"draft": "google/gemini-nano-banana-2.1", "default": "google/gemini-3.1-flash-image",
         "final": "google/gemini-3-pro-image"}
VISION = "google/gemini-3.5-flash"

TURNAROUND = """Product design turnaround sheet for {idea} (a prop for a cartoon Roblox game).
Clean white background, thin grey frames, small labels. Layout in 3 rows:
Row 1, wide: SIDE VIEW, flat orthographic profile, front end pointing right.
Row 2: TOP VIEW (orthographic, front end right) | FRONT VIEW (looking straight at the front end) | BACK VIEW.
Row 3: one 3/4 perspective view from front-left and slightly above.
Exactly the SAME object in every panel: identical proportions, colours and parts.

The object, designed so it makes physical sense:
{parts}
All edges rounded, all long contours gently curved. Clean cel-shaded concept art, soft shading, crisp dark outlines."""

EXPLODED = """Using the exact object from this turnaround sheet (same shapes, proportions and colours), draw ONE exploded-view assembly diagram on a clean white background: side view, front end pointing right, every separate part pulled apart along thin dashed guide lines so you can see how it fits together.
Separate parts:
{parts}
Each part keeps its real rounded 3D shape (show soft shading so the roundness is clear) and is labelled with a short plain name. Same cel-shaded concept art style with crisp dark outlines."""

DESCRIBE = """You are briefing a 3D modeler who will build this object as code from simple rounded parts.
From these reference images, write a build brief:
1. Overall size ratios: length : height : width, measured from the side and top views.
2. Every part, in assembly order: name, shape (capsule, tapered tube, rounded box, torus...), which view shows its width and its height, what it attaches to, colour.
3. What is RAISED off the surface and what is CUT INTO it (grooves, vents, recessed trim).
4. Anything the views disagree on, and which view to trust.
5. Three things a careless modeler would get wrong.
Plain numbered lists, no prose."""

CRITIQUE = """Image 1 is the reference sheet. Image 2 is a 4-view render of the current 3D model (side, back, top, 3/4).
List the 5 biggest differences, worst first. For each one: the part, the view where it shows, what is wrong (too thick, wrong angle, missing, floating, poking through another part), and how to fix it in numbers.
Then list anything that does not make physical sense (a hand could not hold it, parts float or clip)."""


def data_url(path):
    ext = os.path.splitext(path)[1].lower().lstrip(".") or "png"
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def read_parts(v):
    if not v:
        return "- (describe each part: shape, size, where it attaches, colour)"
    txt = open(v).read() if os.path.exists(v) else v
    return "\n".join(l if l.lstrip().startswith("-") else "- " + l for l in txt.strip().splitlines() if l.strip())


def call(key, model, prompt, refs, image, max_tokens):
    content = [{"type": "text", "text": prompt}] + [{"type": "image_url", "image_url": {"url": data_url(r)}} for r in refs]
    body = {"model": model, "messages": [{"role": "user", "content": content}], "max_tokens": max_tokens}
    if image:
        body["modalities"] = ["image", "text"]
        body["image_config"] = {"aspect_ratio": "16:9", "image_size": "1K"}
    req = urllib.request.Request(API, json.dumps(body).encode(), {"Authorization": f"Bearer {key}",
                                                                   "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def next_path(out, kind):
    n = [int(m.group(1)) for f in os.listdir(out) if (m := re.match(rf"{kind}_(\d+)\.png$", f))]
    return os.path.join(out, f"{kind}_{max(n, default=0) + 1:02d}.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["turnaround", "exploded", "describe", "critique", "custom"])
    ap.add_argument("--idea", default="a chunky plastic toy prop")
    ap.add_argument("--parts", help="text file or quoted string, one part per line")
    ap.add_argument("--prompt", help="custom prompt (kind=custom)")
    ap.add_argument("--ref", action="append", default=[], help="reference image(s) to send")
    ap.add_argument("-n", type=int, default=1, help="variants made at the same time")
    ap.add_argument("--tier", choices=list(TIERS), default="default")
    ap.add_argument("--model", help="any OpenRouter model id; overrides --tier")
    ap.add_argument("--out", default="refs")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    if a.n < 1:
        ap.error("-n must be positive")
    if a.kind == "custom" and not a.prompt:
        ap.error("custom needs --prompt")
    vision = a.kind in ("describe", "critique")
    prompt = {"turnaround": TURNAROUND.format(idea=a.idea, parts=read_parts(a.parts)),
              "exploded": EXPLODED.format(parts=read_parts(a.parts)),
              "describe": DESCRIBE, "critique": CRITIQUE, "custom": a.prompt or ""}[a.kind]
    if a.kind in ("exploded", "describe", "critique") and not a.ref:
        sys.exit(f"{a.kind} needs --ref image(s)")
    image = not vision and not (a.kind == "custom" and a.model and "image" not in a.model)
    model = a.model or (VISION if vision else TIERS[a.tier])
    if a.dry_run:
        print(f"model: {model}  variants: {a.n}  refs: {a.ref}\n---\n{prompt}"); return
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("OPENROUTER_API_KEY is not set. Set it privately in your environment\n"
                 "or paste the prompt (--dry-run prints it) into any chat app that makes images.")
    os.makedirs(a.out, exist_ok=True)

    def one(i):
        try:
            return call(key, model, prompt, a.ref, image, 8000 if vision else 4000)
        except urllib.error.HTTPError as e:
            return {"status": e.code}
        except (OSError, ValueError):
            return {"error": True}

    with cf.ThreadPoolExecutor(max_workers=min(a.n, 6)) as pool:
        results = list(pool.map(one, range(a.n)))
    failed = False
    for res in results:
        if not isinstance(res, dict) or "error" in res or not res.get("choices"):
            status = res.get("status") if isinstance(res, dict) else None
            reason = f"HTTP {status}" if isinstance(status, int) else "check the model and connection"
            print("Request failed.", reason, file=sys.stderr)
            failed = True
            continue
        msg = res["choices"][0].get("message") or {}
        saved = 0
        for im in msg.get("images") or []:
            url = im.get("image_url", {}).get("url", "")
            if url.startswith("data:"):
                p = next_path(a.out, a.kind)
                try:
                    data = base64.b64decode(url.split(",", 1)[1], validate=True)
                except (ValueError, IndexError):
                    continue
                if not data:
                    continue
                with open(p, "xb") as f:
                    f.write(data)
                saved += 1
                print("saved", p)
        content = msg.get("content")
        if not image and isinstance(content, str) and content.strip():
            p = os.path.join(a.out, f"{a.kind}.md")
            with open(p, "a") as f:
                f.write(content.strip() + "\n\n")
            print("Appended to", p)
        elif not saved:
            print("No usable output returned. Check the requested model and inputs.", file=sys.stderr)
            failed = True
        cost = (res.get("usage") or {}).get("cost")
        if isinstance(cost, (float, int)):
            print(f"cost ${cost:.3f}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
