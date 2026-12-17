#!/usr/bin/env bash
# Time a Forma build: median of N full rebuilds (parse + build + GLB export), plus part count.
#   scripts/bench.sh model.forma [runs=7]
set -euo pipefail
FORMA="${FORMA:-$(command -v forma || echo forma)}"
model="$1"; runs="${2:-7}"
out="$(mktemp -d)"; trap 'rm -rf "$out"' EXIT
"$FORMA" eval --scene --out "$out/m.glb" "$model" > "$out/report.txt" 2>&1 || { cat "$out/report.txt"; exit 1; }
parts=$(head -1 "$out/report.txt" | sed -n 's/.*parts=\([0-9]*\).*/\1/p')
insts=$(head -1 "$out/report.txt" | sed -n 's/.*insts=\([0-9]*\).*/\1/p')
python3 - "$FORMA" "$model" "$out/m.glb" "$runs" "${parts:-?}" "${insts:-0}" <<'PY'
import subprocess, sys, time, statistics
forma, model, glb, runs, parts, insts = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6]
t = []
for _ in range(runs):
    t0 = time.perf_counter()
    subprocess.run([forma, "eval", "--scene", "--out", glb, model], check=True, capture_output=True)
    t.append(time.perf_counter() - t0)
print(f"{model}: {parts} parts, {insts} instances | median {statistics.median(t):.3f} s "
      f"(best {min(t):.3f}, worst {max(t):.3f}) over {runs} full builds incl. GLB export")
PY
