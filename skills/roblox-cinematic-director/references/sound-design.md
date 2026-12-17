# Sound design for a finished cut

## Establish the source

Use the approved picture. For a request like “just do the ElevenLabs sound for this cutscene,” deliver the local sound pass. Preserve every picture frame, leave the game alone, and omit new music, speech, text and VFX. If there is dialogue or a score the user wants kept, obtain the separate tracks or use the original bed once. Replacing a mixed soundtrack removes everything in it.

Distinguish using ElevenLabs recordings, generating new takes, and setting up a hosted Studio project. Inspect available takes, prompts, stems and previous mixes first. Prefer a suitable existing recording. If new generation is requested and authorized, use the current available tool, check cost and variant count, then audition one take before multiplying it. Keep the user's media local unless they request a hosted workflow. Identify reused takes, fresh generations and original synthesis accurately.

## Spot the action

1. Watch the exact export silent. Note the time of each visible cause, speed change, pass, contact and release. Use the picture's timestamps. In a constant-rate cut, the time of frame N is N / fps with frame zero at zero. Check that alternate crops share the same edit before using one master.
2. Listen to the previous mix and isolated sources. For each cue record the screen direction, the sound to foreground, what must give way, and the source transient. A shoe can touch at 1.60 s while the best thud sits 0.24 s inside its recording. Align those two moments. Audition a frame earlier and later if the contact feels soft.
3. When generating, ask for a single physical event with a material, scale, listening distance and decay. For instance, “Close recording of one small brass clasp releasing under tension, a sharp tick with a short warm metallic ring, dry and isolated, no speech or music.” Ask separately for the air movement. This lets the two events arrive at different times.
4. Build the dominant action first. Add body below it, a short midrange detail that survives a phone speaker, and a tail that says where it happened. Keep the main hit near center. Pan supporting motion in the direction the viewer sees. Leave room for contrast by pulling down continuous beds before the most important sounds.

## Worked example for a landing

The following timings belong to one 14-second cut. Re-spot other footage.

| Picture | Sound decision |
| --- | --- |
| Ledge and leap, 0–1.90 s | Establish distance with air and a single chime. Let the shoe and cloth anticipate the jump. Bring in low pressure as the camera pitches over. |
| First arch, 4.25 s | Sweep across the stereo field and let a rising bronze interval ring through the trailing air. Thin the repeated fabric flaps. |
| Cloud and koi, 5.30–7.20 s | Pull the wind and its reverb down together. Leave a brief quiet pocket. Move a gentle call across the frame with a quieter low double, a soft fin stroke and a few water ticks. |
| Second arch, 8.55 s | Reverse the sweep and lower its pitch. Let the low tone build tension for the next event. |
| Wings, 9.44–9.90 s | Release one latch, stagger several quieter clicks from center to the tips, lock the fan and follow with the deeper push of air. Give the subsequent splash a separate onset. |
| Lake, 10.30 s, and touchdown, 11.60 s | Split the bow waves, taper the spray before contact and center the low thud. Add a small delayed hand catch. Return the opening chime after the dust settles. |

## Render locally

The helpers work independently. Set `SKILL` to this skill's directory. Use a new work folder for each pass. Keep the scene-specific script and source recordings outside the skill.

### Layer and export

[cue_mix.py](../scripts/cue_mix.py) uses Python 3, NumPy, SciPy and FFmpeg. It works on short scenes in memory. Put the following kind of code in a local scene script and run it with `PYTHONPATH="$SKILL/scripts" python3 -B scene.py`. Replace durations, source files, gains and measured hit times with those of the current shot.

```python
from cue_mix import track, read, cue, automate, finish

air, contact = track(3.0), track(3.0)
cue(air, read("pass.wav"), 1.60, hit=.47, db=-9, pan=[(0, -.65), (.65, .55)])
cue(contact, read("clasp.wav"), 1.60, hit=.24, trim=(.12, .62), rate=.85, db=-3)
automate(air, [(0, 0), (1.48, 0), (1.58, -8), (1.83, 0)])
finish({"01 Air": air, "02 Clasp": contact}, "take-01", target=-15)
```

- `read` decodes stereo at 48 kHz. `cue` aligns the original take's `hit` after trimming and speed change. Pan ranges from −1 to +1. Cue curves start at the audible clip's left boundary. Track automation uses absolute timeline seconds. A scalar or curve in dB adjusts the recorded level.
- Leave a little lead before an attack so the fade misses the hit. Listen for cut-off tails. For existing aligned tracks, load each directly with `read` and pass the resulting dictionary to `finish`. This avoids fading each source again.
- `finish` writes a 24-bit stereo Master.wav and equal-length stems with the same origin. It applies one gain envelope across all tracks, measures the decoded master and mono fold-down, and checks the files sum back at unity. With no target, it preserves level except for peak protection. The target is approximate. Rebalance overly dense sections if the limiter repeatedly flattens the attacks.
- For a social short, around −15 LUFS with a −2 dBTP WAV ceiling is a useful starting point. Follow any delivery spec. Keep game assets and dialogue at levels that work in their actual playback context.

### Put the mix on a locked picture

For a preview or finished video with replacement audio, use [layback.py](../scripts/layback.py) with FFmpeg and ffprobe. For an audio-only file request, stop after the listening and WAV checks.

```sh
python3 "$SKILL/scripts/layback.py" picture.mp4 take-01/Master.wav preview.mp4
```

Use a zero-start MP4 with known frame count and constant frame rate. The tool keeps the first video stream, replaces all existing audio with the stereo mix and omits other tracks. Preserve any required captions or additional tracks separately. It adjusts the audio tail by at most one frame, refuses longer mismatches or an existing destination, verifies the video hash, duration and frame count, then reports encoded loudness and true peak. Run once per requested picture. Recheck timing manually if two edits have the same length.

## Review and deliver

Listen at speed with the picture and again in mono. A phone-band preview can reveal a missing midrange attack. Check the quietest transition, stereo motion, the first and last frames, and true peak after AAC encoding. If you can only meter audio, say so. Deliver the requested mix and any useful synced previews or aligned stems. Keep original media intact and distinguish files on disk from a tested in-game soundtrack.
