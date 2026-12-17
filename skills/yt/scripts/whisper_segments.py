# /// script
# requires-python = ">=3.10"
# dependencies = ["faster-whisper>=1.0"]
# ///
"""Transcribe an audio file to JSON segments [{"t": seconds, "text": str}].

Run through uv so faster-whisper lives in uv's cached env, not a global site-packages:
    uv run --script whisper_segments.py AUDIO OUT.json [--model small] [--lang en]
"""
import argparse
import json
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("audio")
ap.add_argument("out")
ap.add_argument("--model", default="small")
ap.add_argument("--lang", default=None)
a = ap.parse_args()

# Decode with ffmpeg rather than faster-whisper's PyAV path, which breaks across av releases.
pcm = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", a.audio, "-ac", "1",
                      "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, dtype=np.float32)

model = WhisperModel(a.model, device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, language=a.lang, vad_filter=True, beam_size=1)
out = []
for s in segments:
    out.append({"t": round(s.start, 2), "text": s.text.strip()})
    print(f"\r{s.end / max(info.duration, 1):.0%}", end="", file=sys.stderr, flush=True)
print(file=sys.stderr)
json.dump({"language": info.language, "segments": out}, open(a.out, "w"))
