#!/usr/bin/env python3
"""
Capture a single application window by name, without stealing focus.

Why this exists: `screencapture -x` grabs the ACTIVE SPACE, so with a fullscreen
game running it captures that instead of Studio, and forcing Studio forward
interrupts whoever is using the machine. `screencapture -l <windowid>` captures a
specific window's own content, so the target can stay in the background.

Usage:
  shot.py                          # Roblox Studio, whole window
  shot.py --viewport               # crop to the 3D viewport (drops ribbon + command bar)
  shot.py --app Roblox             # some other app
  shot.py --crop 0.1,0.2,0.9,0.8   # explicit fractional crop
  shot.py --list                   # show candidate windows
  shot.py --out example.png --max 1400
"""
import argparse
import subprocess
import sys
import tempfile

import Quartz


def windows(app_filter=None):
    # kCGWindowListOptionAll, NOT OnScreenOnly: Studio usually sits on a different
    # Space (or behind a fullscreen game), and OnScreenOnly hides everything that is
    # not on the Space you are currently looking at.
    opts = (Quartz.kCGWindowListOptionAll
            | Quartz.kCGWindowListExcludeDesktopElements)
    found = []
    for w in Quartz.CGWindowListCopyWindowInfo(opts, Quartz.kCGNullWindowID) or []:
        owner = w.get("kCGWindowOwnerName") or ""
        if app_filter and app_filter.lower() not in owner.lower():
            continue
        b = w.get("kCGWindowBounds") or {}
        width, height = int(b.get("Width", 0)), int(b.get("Height", 0))
        # skip tooltips, shadows and other chrome
        if width < 300 or height < 300:
            continue
        found.append({
            "id": int(w.get("kCGWindowNumber", 0)),
            "owner": owner,
            "title": w.get("kCGWindowName") or "",
            "w": width, "h": height,
            "area": width * height,
            # The predicate that actually decides whether a capture can work. True means the
            # window is on the Space you are looking at (covered by other windows is fine);
            # False means another Space, or minimised, and macOS has dropped its backing store.
            "onscreen": bool(w.get("kCGWindowIsOnscreen")),
        })
    # Studio keeps several same-size windows around (docked panels, overlays) and some are
    # bigger than the document window, so area alone picks the wrong one. The real document
    # window is the one carrying a title.
    return sorted(found, key=lambda x: (x["title"] == "", -x["area"]))


def main():
    ap = argparse.ArgumentParser()
    # "Roblox Studio" with the space: the Player reports owner "Roblox", so this
    # also keeps the two apart when both are running.
    ap.add_argument("--app", default="Roblox Studio")
    ap.add_argument("--out", default=None)
    ap.add_argument("--max", type=int, default=1500, help="longest edge after downscale")
    ap.add_argument("--viewport", action="store_true",
                    help="crop away Studio's ribbon and command bar")
    ap.add_argument("--crop", default=None, help="x1,y1,x2,y2 as 0..1 fractions")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    cands = windows(args.app)
    if args.list:
        for c in cands:
            flag = "on " if c["onscreen"] else "off"
            print(f"{c['id']:>7}  {flag}  {c['owner']:<24} {c['w']}x{c['h']}  {c['title'][:38]}")
        return 0
    if not cands:
        print(f"no window found for app matching {args.app!r}", file=sys.stderr)
        return 1

    # Fail fast and precisely: without this the only symptom is a stack of blank captures.
    onscreen = [c for c in cands if c["onscreen"]]
    if not onscreen:
        print(f"{args.app} is not on the Space you are currently viewing "
              f"({len(cands)} window(s), all offscreen).", file=sys.stderr)
        print("  macOS drops the backing store for windows on other Spaces, so they cannot be\n"
              "  imaged at all. Switch to its desktop, or keep it on the same one you work on --\n"
              "  a window merely COVERED by another window still captures fine.",
              file=sys.stderr)
        return 2
    cands = onscreen

    from PIL import Image

    out = args.out

    def cropped(path):
        img = Image.open(path)
        W, H = img.size
        box = None
        if args.crop:
            x1, y1, x2, y2 = (float(v) for v in args.crop.split(","))
            box = (int(W * x1), int(H * y1), int(W * x2), int(H * y2))
        elif args.viewport:
            # Studio chrome: ribbon+tabs on top, command bar at the bottom.
            box = (int(W * 0.005), int(H * 0.155), int(W * 0.995), int(H * 0.945))
        return img.crop(box) if box else img

    def looks_blank(img):
        """A window that is not actually being drawn still captures with exit code 0, giving a
        flat white rectangle -- a silent success, which is worse than an error. Judged on the
        MODAL brightness rather than the extrema: Studio's idle side panels came back 99.9%
        white but with a wide enough min/max to slip past a spread test."""
        probe = img.convert("L")
        probe.thumbnail((200, 200))
        hist = probe.histogram()
        total = sum(hist) or 1
        return max(hist) / total > 0.97

    # An app can own several same-size windows, and which one is actually being drawn changes --
    # Studio presents a different window in Play than in Edit, and keeps blank helper windows
    # around besides. Rather than guess by size or title, try each and keep the first whose
    # CROPPED result has real content: the raw window can carry a chrome edge while the region
    # actually wanted is empty.
    # -l targets the window itself; -o drops the shadow, which otherwise pads the image.
    win, im, why = None, None, "no candidate windows"
    for cand in cands:
        with tempfile.TemporaryDirectory() as scratch:
            attempt = scratch + "/capture.png"
            r = subprocess.run(
                ["screencapture", "-x", "-o", "-l", str(cand["id"]), "-t", "png", attempt],
                capture_output=True, text=True)
            if r.returncode != 0:
                why = r.stderr.strip() or "screencapture failed"
                continue
            candidate_img = cropped(attempt)
            candidate_img.load()
        if looks_blank(candidate_img):
            why = "every window imaged blank (not being drawn)"
            continue
        win, im = cand, candidate_img
        break

    if win is None:
        print(f"no usable image from any of the {len(cands)} {args.app!r} window(s): {why}",
              file=sys.stderr)
        print("  the app must be on the Space you are currently looking at -- macOS discards the\n"
              "  backing store for windows on other Spaces, so they fail or come back blank.\n"
              "  bring it forward first:  open -b com.Roblox.RobloxStudio",
              file=sys.stderr)
        return 1

    if args.max and max(im.size) > args.max:
        im.thumbnail((args.max, args.max), Image.LANCZOS)
    if not out:
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as target:
            out = target.name
    im.save(out)

    print(out)
    print(f"window {win['id']} {win['owner']} {win['w']}x{win['h']} -> {im.size[0]}x{im.size[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
