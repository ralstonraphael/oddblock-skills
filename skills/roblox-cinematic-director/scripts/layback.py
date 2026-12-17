"""Replace audio on a zero-start MP4 without changing its picture."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def probe(path, kind):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", kind + ":0",
        "-show_streams", "-of", "json", path,
    ])
    streams = json.loads(result)["streams"]
    if not streams or "duration" not in streams[0]:
        raise ValueError(f"{path} needs a timed {kind} stream")
    stream = streams[0]
    if float(stream.get("start_time", 0)) != 0:
        raise ValueError(f"Align {path} to zero first")
    return stream


def picture_hash(path):
    return subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:v:0",
        "-c:v", "copy", "-f", "hash", "-hash", "sha256", "-",
    ]).decode().strip()


def layback(picture, mix, output):
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Choose a new output path, {output} already exists")
    if output.suffix.lower() != ".mp4":
        raise ValueError("Output must be an MP4")
    video = probe(picture, "v")
    seconds = float(video["duration"])
    frames = int(video.get("nb_frames", 0))
    if frames <= 0 or seconds <= 0:
        raise ValueError("Expected a positive duration and frame count")
    audio_seconds = float(probe(mix, "a")["duration"])
    if abs(seconds - audio_seconds) > seconds / frames + 1e-6:
        raise ValueError(f"Picture {seconds}s and mix {audio_seconds}s differ by more than one frame")

    # Adjust only a sub-frame tail. Never use -shortest, which can trim the picture.
    with TemporaryDirectory(dir=output.parent) as folder:
        tmp = Path(folder) / "check.mp4"
        subprocess.run([
            "ffmpeg", "-nostdin", "-v", "error", "-n", "-i", picture, "-i", mix,
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
            "-ac", "2", "-ar", "48000", "-b:a", "320k", "-movflags", "+faststart",
            "-af", f"aresample=48000,apad,atrim=end_sample={round(seconds * 48000)}", tmp,
        ], check=True)
        checked = probe(tmp, "v")
        audio = probe(tmp, "a")
        digest = picture_hash(tmp)
        if (checked.get("nb_frames") != video["nb_frames"] or
                checked["duration"] != video["duration"] or digest != picture_hash(picture)):
            raise ValueError("Video stream, duration or frame count changed")
        if (audio["codec_name"] != "aac" or audio["channels"] != 2 or
                audio["sample_rate"] != "48000" or abs(float(audio["duration"]) - seconds) > .001):
            raise ValueError("Encoded audio format or duration failed verification")
        report = subprocess.run([
            "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", tmp, "-vn",
            "-af", "loudnorm=print_format=json", "-f", "null", "-",
        ], capture_output=True, text=True, check=True).stderr
        levels, _ = json.JSONDecoder().raw_decode(report[report.rindex("{"):])
        os.link(tmp, output)  # Create only after verification. Fail if another writer got there first.
    print(f"{output} | {seconds}s | {frames} frames | {digest}")
    print(f"48 kHz stereo AAC | {levels['input_i']} LUFS | {levels['input_tp']} dBTP")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python3 layback.py PICTURE.mp4 MIX.wav NEW.mp4")
    try:
        layback(*(Path(arg).absolute() for arg in sys.argv[1:]))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
