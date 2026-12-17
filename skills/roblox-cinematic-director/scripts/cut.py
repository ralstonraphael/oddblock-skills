"""Turn a staged Blender scene into a frame-accurate cut without saving over the scene."""
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def plan(data):
    fps = data["fps"]
    if type(fps) is not int or not 1 <= fps <= 120:
        raise ValueError("Use an integer fps from 1 to 120")
    shots = data["shots"]
    if not isinstance(shots, list) or not shots:
        raise ValueError("Expected a nonempty shots list")
    rows, ids, tick = [], set(), 0
    for shot in shots:
        key, camera, beat = (shot[k] for k in ("id", "camera", "beat"))
        if not all(isinstance(v, str) and v.strip() for v in (key, camera, beat)) or key in ids:
            raise ValueError("Each shot needs a unique id, camera and beat")
        ids.add(key)
        frame, length = shot["frame"], shot["frames"]
        mode = shot["mode"]
        if type(frame) is not int or type(length) is not int or length < 1 or mode not in ("hold", "play"):
            raise ValueError(f"{key}: check source frame, positive duration and hold/play mode")
        rows.append((key, tick, tick + length, camera, frame, mode, beat))
        tick += length
    return fps, rows


def review_frames(shots, rows):
    marks = []
    for shot, (key, start, end, _, frame, mode, _) in zip(shots, rows):
        points = shot.get("review", [])
        if not isinstance(points, list):
            raise ValueError(f"{key}: review must be a list")
        last = -1
        for point in points:
            if not isinstance(point, dict):
                raise ValueError(f"{key}: review needs offset and label")
            offset, label = point.get("offset"), point.get("label")
            if type(offset) is not int or not last < offset < end - start:
                raise ValueError(f"{key}: review offsets must increase within the shot, starting at 0 or later")
            if not isinstance(label, str) or not label.strip():
                raise ValueError(f"{key}: missing review label")
            source = frame + offset if mode == "play" else frame
            marks.append((key, start + offset, source, label.strip()))
            last = offset
    return marks


def sheet(ff, output, name, prefix, count):
    cols = min(count, 3)
    height = (count + cols - 1) // cols
    subprocess.run(ff + ["-i", str(output / f"{prefix}-%04d.png"), "-vf",
                   f"scale=400:-2,tile={cols}x{height}:padding=4:margin=4",
                   "-frames:v", "1", str(output / name)], check=True)


def render(path, output, sound):
    import bpy
    if not bpy.app.background:
        raise RuntimeError("Run in a dedicated background process")
    scene = bpy.context.scene
    r = scene.render
    data = json.loads(path.read_text())
    fps, rows = plan(data)
    marks = review_frames(data["shots"], rows)
    if sound and not sound.is_file():
        raise FileNotFoundError(sound)
    for key, _, _, camera, _, mode, _ in rows:
        obj = scene.objects.get(camera)
        if not obj or obj.type != 'CAMERA':
            raise ValueError(f"{key}: missing camera {camera} in {scene.name}")
        if mode == "play" and abs(r.fps / r.fps_base - fps) > 0.001:
            raise ValueError("Match the cut fps to the source scene for play shots")
    output.mkdir(parents=True, exist_ok=False)
    # The shot list owns camera changes. Ignore source edit and compositor overrides.
    for marker in scene.timeline_markers:
        marker.camera = None
    r.use_sequencer = r.use_compositing = r.use_border = r.use_multiview = False
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.use_file_extension = True
    r.use_overwrite = True
    ff = ["ffmpeg", "-nostdin", "-loglevel", "error", "-n"]
    with TemporaryDirectory(dir=output) as tmp, (output / "cut.csv").open("w", newline="") as f:
        table = csv.writer(f)
        table.writerow(["id","in","out_exclusive","camera","source","mode","beat","fps"])
        for n, row in enumerate(rows):
            key, start, end, camera, frame, mode, beat = row
            table.writerow([*row, fps])
            for i in range(start, end):
                dest = Path(tmp) / f"{i:06d}.png"
                if i == start or mode == "play":
                    scene.frame_set(frame + i - start)
                    scene.camera = scene.objects[camera]
                    r.filepath = str(dest)
                    bpy.ops.render.render(write_still=True)
                    if not dest.is_file():
                        raise RuntimeError(f"{key}: no image at output frame {i}")
                    if i == start:
                        (output / f"board-{n:04d}.png").hardlink_to(dest)
                else:
                    dest.hardlink_to(output / f"board-{n:04d}.png")
        if marks:
            with (output / "review.csv").open("w", newline="", encoding="utf-8") as review:
                writer = csv.writer(review)
                writer.writerow(["id", "output_frame", "source_frame", "seconds", "label"])
                for n, (key, tick, source, label) in enumerate(marks):
                    (output / f"moment-{n:04d}.png").hardlink_to(Path(tmp) / f"{tick:06d}.png")
                    writer.writerow([key, tick, source, f"{tick / fps:.3f}", label])
        inputs = ["-framerate", str(fps), "-i", tmp + "/%06d.png"]
        if sound:
            inputs += ["-i", str(sound), "-map", "0:v", "-map", "1:a:0", "-af", "apad",
                       "-c:a", "aac", "-t", str(rows[-1][2] / fps)]
        subprocess.run(ff + inputs + ["-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
                       "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                       "-movflags", "+faststart", str(output / "cut.mp4")], check=True)
    sheet(ff, output, "sheet.png", "board", len(rows))
    if marks:
        # Blender's bundled interpreter may lack Pillow. Keep the frames and CSV usable anywhere.
        try:
            helper = Path(__file__).with_name("review_sheet.py")
            subprocess.run(["python3", "-B", str(helper), str(output)], check=True)
        except (FileNotFoundError, subprocess.CalledProcessError):
            print("Review labels unavailable. Read review.csv alongside the plain review.png.")
            sheet(ff, output, "review.png", "moment", len(marks))
    print(f"{len(rows)} shots, {rows[-1][2]} frames at {fps} fps in {output}")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) not in (2, 3):
        raise SystemExit("Expected -- plan.json NEW_FOLDER [mix.wav]")
    render(Path(args[0]).resolve(), Path(args[1]).resolve(),
           Path(args[2]).resolve() if len(args) == 3 else None)
