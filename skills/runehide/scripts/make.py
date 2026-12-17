"""Build a Runehide creature from a bundled name or trusted Python recipe."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
RECIPES = ROOT / "recipes"


def blender():
    override = os.environ.get("BLENDER_BIN")
    if override:
        return str(Path(override).expanduser())
    exe = shutil.which("blender")
    if exe:
        return exe
    app = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    if app.is_file():
        return str(app)
    if sys.platform == "win32":
        home = Path(os.getenv("ProgramFiles", r"C:\Program Files")) / "Blender Foundation"
        for exe in sorted(home.glob("Blender */blender.exe"), reverse=True):
            return str(exe)
    raise SystemExit("Set BLENDER_BIN to your Blender executable. Tested with Blender 5.2.1.")


def main():
    names = ", ".join(sorted(p.stem for p in RECIPES.glob("*.py")))
    a = argparse.ArgumentParser(description=__doc__, epilog="Bundled recipes: " + names)
    a.add_argument("recipe", help="Bundled name or trusted .py path")
    a.add_argument("output", type=Path, help="New directory per build")
    mode = a.add_mutually_exclusive_group()
    mode.add_argument(
        "--preview", action="store_true", help="Fast hero and optional views, no exports"
    )
    mode.add_argument("--check", action="store_true", help="Export and reimport without rendering")
    a.add_argument(
        "--views",
        action="store_true",
        help="Add front, side, back, outline, thumbnail and a pose proof when POSE is defined",
    )
    a.add_argument("--name", help="Override NAME with an ASCII PascalCase identifier")
    a.add_argument(
        "--swap",
        action="append",
        default=[],
        metavar="TILE=OTHER",
        help="Replace a tile, repeat as needed",
    )
    args = a.parse_args()
    recipe = (
        Path(args.recipe).expanduser()
        if args.recipe.endswith(".py")
        else RECIPES / (args.recipe + ".py")
    )
    if not recipe.is_file():
        a.error("Recipe not found. Bundled names: " + names)
    out = args.output.expanduser().resolve()
    if out.exists():
        a.error("Choose a new folder. Existing files are never overwritten.")
    if out.is_relative_to(ROOT):
        a.error("Write to a project folder outside the skill.")
    if args.views and args.check:
        a.error("Use --views without --check to render.")
    cmd = [
        blender(),
        "-b",
        "--factory-startup",
        "--disable-autoexec",
        "--python-exit-code",
        "1",
        "-P",
    ]
    options = [
        "preview" if args.preview else "check" if args.check else "final",
        "views" if args.views else "hero",
        args.name or "-",
    ]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

    def run(script, *params):
        proc = subprocess.run(
            [*cmd, str(SCRIPTS / script), "--", *map(str, params)], env=env, check=False
        )
        if proc.returncode:
            raise SystemExit(
                f"{script} failed. Inspect the error above. Do not deliver partial files."
            )

    run("build.py", recipe.resolve(), out, *options, *args.swap)
    if not args.preview:
        run("verify.py", out)
        if not (out / "verified.json").is_file():
            raise SystemExit("Missing validation report")
    print("Preview only" if args.preview else "Verified", out)


if __name__ == "__main__":
    main()
