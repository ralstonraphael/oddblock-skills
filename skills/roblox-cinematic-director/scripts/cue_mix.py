"""Short cutscene sound cues. Times in seconds, arrays in stereo at 48 kHz."""
import json
import math
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d

RATE = 48000
FF = ["ffmpeg", "-nostdin", "-hide_banner"]
PCM = ["-f", "f32le", "-ar", str(RATE), "-ac", "2"]


def track(seconds):
    return np.zeros((round(seconds * RATE), 2))


def read(path):
    raw = subprocess.check_output(FF + ["-v", "error", "-i", str(path), "-map", "0:a:0", *PCM, "-"])
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).astype(float)


def _curve(size, points):
    if np.isscalar(points):
        return float(points)
    times, values = zip(*points)
    if not np.isfinite([times, values]).all() or (np.diff(times) <= 0).any():
        raise ValueError("Use strictly increasing times and finite values")
    return np.interp(np.arange(size) / RATE, times, values)


def automate(bus, db):
    """Gain in dB. Points use seconds from the start of this array."""
    bus *= np.power(10., np.asarray(_curve(len(bus), db)) / 20).reshape(-1, 1)


def cue(bus, take, at, *, hit=None, trim=(0, None), rate=1., db=0., pan=0., fade=(.003, .025)):
    """Place the hit at 'at'. Hit and trim use absolute times in the original take."""
    if not .1 <= rate <= 8 or min(fade) < 0:
        raise ValueError("Use a playback rate of 0.1–8 and nonnegative fades")
    start, end = trim
    end = len(take) / RATE if end is None else end
    hit = start if hit is None else hit
    if not (0 <= start <= hit < end <= len(take) / RATE and 0 <= at < len(bus) / RATE):
        raise ValueError("Check trim, hit and timeline bounds")
    clip = take[round(start * RATE):round(end * RATE)].copy()
    ratio = Fraction(float(rate)).limit_denominator(1000)
    if ratio != 1:
        clip = signal.resample_poly(clip, ratio.denominator, ratio.numerator, axis=0)
    offset = round(at * RATE) - round((hit - start) * RATE / float(ratio))
    clip = clip[max(0, -offset):len(bus) - offset]
    if not len(clip):
        raise ValueError("Empty cue")
    for view, seconds in [(clip, fade[0]), (clip[::-1], fade[1])]:
        count = min(len(view), round(seconds * RATE))
        view[:count] *= np.sin(np.linspace(0, np.pi / 2, count))[:, None]
    automate(clip, db)
    balance = _curve(len(clip), pan)
    if np.max(np.abs(balance)) > 1:
        raise ValueError("Pan must be between -1 and 1")
    clip[:, 0] *= np.sqrt(1 - balance)
    clip[:, 1] *= np.sqrt(1 + balance)
    offset = max(0, offset)
    bus[offset:offset + len(clip)] += clip


def measure(x):
    cmd = FF + PCM + ["-i", "-", "-af", "loudnorm=print_format=json", "-f", "null", "-"]
    log = subprocess.run(cmd, input=x.astype("<f4").tobytes(), capture_output=True, check=True).stderr
    stats, _ = json.JSONDecoder().raw_decode(log.decode().split("[Parsed_loudnorm")[-1].split("]", 1)[1].strip())
    return float(stats["input_i"]), float(stats["input_tp"])


def _gain(mix, target, ceiling):
    """Apply one gain envelope to every bus so the exported stems reconstruct the mix."""
    loudness, _ = measure(mix)
    if not math.isfinite(loudness) or not math.isfinite(ceiling) or ceiling >= 0:
        raise ValueError("Use an audible scene long enough to meter and a negative dBTP ceiling")
    boost = 0 if target is None else target - loudness
    peaks = np.max(np.abs(signal.resample_poly(mix, 4, 1, axis=0).reshape(-1, 4, 2)), axis=(1, 2))
    window = maximum_filter1d(peaks, round(.010 * RATE))
    excess = np.maximum(0, 20 * np.log10(np.maximum(window, 1e-10)) + boost - ceiling)
    release = np.exp(-1 / (.040 * RATE))
    tail = signal.lfilter([1 - release], [1, -release], excess)
    reduction = uniform_filter1d(np.maximum(excess, tail), round(.007 * RATE))
    print(f"Peak reduction {max(reduction):.2f} dB")
    return np.power(10., (boost - reduction) / 20)[:, None]


def _write(path, audio):
    if not np.isfinite(audio).all() or np.max(np.abs(audio)) >= 1:
        raise ValueError(f"{path.name} exceeds PCM range or contains invalid samples. Rebalance the mix.")
    cmd = FF + ["-v", "error", "-n", *PCM, "-i", "-", "-c:a", "pcm_s24le", str(path)]
    subprocess.run(cmd, input=audio.astype("<f4").tobytes(), check=True)


def finish(stems, folder, *, target=None, ceiling=-2.):
    """Write a new folder with master and aligned 24-bit WAV stems. Report actual levels."""
    folder = Path(folder)
    if folder.exists():
        raise FileExistsError(folder)
    if not stems or len({k.casefold() for k in stems}) != len(stems):
        raise ValueError("Supply distinct track names")
    for name, x in stems.items():
        if not name.strip() or Path(name).name != name or name.casefold() == "master":
            raise ValueError(f"Invalid or reserved track name {name!r}")
        if x.ndim != 2 or x.shape[1] != 2 or len(x) != len(next(iter(stems.values()))) or not np.isfinite(x).all():
            raise ValueError(f"{name} must be finite stereo with the full timeline length")
    mix = sum(stems.values())
    gain = _gain(mix, target, ceiling)
    folder.mkdir(parents=True, exist_ok=False)
    _write(folder / "Master.wav", mix * gain)
    restored = np.zeros_like(mix)
    for name, bus in stems.items():
        path = folder / f"{name}.wav"
        _write(path, bus * gain)
        restored += read(path)
    master = read(folder / "Master.wav")
    if len(master) != len(mix) or np.max(np.abs(restored - master)) > (1 + len(stems)) / 2**23:
        raise RuntimeError("Stem sum differs from the master")
    stereo, peak = measure(master)
    mono, _ = measure(np.repeat(master.mean(axis=1, keepdims=True), 2, axis=1))
    print(f"{len(master) / RATE:.6f}s   {stereo:.2f} LUFS   {peak:.2f} dBTP   mono {mono:.2f} LUFS")
    if peak > ceiling + .1:
        raise ValueError("Measured true peak exceeded the requested ceiling. Lower it and render again.")
    return folder / "Master.wav"
