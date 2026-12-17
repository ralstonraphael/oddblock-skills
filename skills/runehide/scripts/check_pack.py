"""Exercise the shipped templates, real imports, deterministic output and recovery guards."""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(recipe, out, *opts, expect=None):
    cmd = [
        sys.executable,
        "-B",
        str(ROOT / "scripts" / "make.py"),
        str(recipe),
        str(out),
        *opts,
        "--check",
    ]
    test = subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False
    )
    if expect is not None:
        if not test.returncode or expect not in test.stdout:
            raise RuntimeError(test.stdout)
        return
    if test.returncode:
        raise RuntimeError(test.stdout)
    data = json.loads((out / "verified.json").read_text("utf-8"))
    assert data["status"] == "PASS" and len(data["files"]) == 3
    print(data["name"], data["triangles"], len(data["bones"]), data["fingerprint"], flush=True)
    return data["fingerprint"]


def main():
    with tempfile.TemporaryDirectory(prefix="Runehide proof ") as folder:
        p = Path(folder)
        refs = {f.stem: run(f, p / f.stem) for f in sorted((ROOT / "recipes").glob("*.py"))}
        assert {
            "runner",
            "wing",
            "coil",
            "gorilla",
            "skipper",
            "crab",
            "hopper",
            "ray",
            "snail",
        } <= refs.keys()
        assert len(set(refs.values())) == len(refs)
        assert refs["gorilla"] == run("gorilla", p / "repeat")
        variant = run("gorilla", p / "variant", "--name", "Frostback", "--swap", "eye=eyeIce")
        assert variant != refs["gorilla"]
        assert variant == run(p / "variant" / "recipe.py", p / "replay")
        proof = p / "variant" / "verified.json"
        old = hashlib.sha256(proof.read_bytes()).digest()
        run("gorilla", p / "variant", expect="never overwritten")
        assert hashlib.sha256(proof.read_bytes()).digest() == old
        run("runner", p / "invalid", "--swap", "eye=notATile", expect="Unknown tile")
        broken = p / "broken.py"
        broken.write_text(
            (ROOT / "recipes" / "runner.py").read_text("utf-8")
            + "\n    m.ball((38, 0, 0), (.2, .2, .2), 'gold')\n",
            encoding="utf-8",
        )
        run(broken, p / "detached", expect="Detached or buried")
        print("All templates, repeatability, variant replay and failure guards passed.")


if __name__ == "__main__":
    main()
