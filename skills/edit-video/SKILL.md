---
name: edit-video
description: Turn a supplied recording into a finished edit or vertical clip. Use for cutting pauses and duplicate takes, timing captions, reframing, audio cleanup and export checks.
---

# Edit a recording

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Keep the recording intact. Use the editor or local media tools available in the project. This workflow expects a way to inspect the streams, hear the audio, view frames and render the result. FFmpeg and ffprobe work for many cuts. Check subtitle and text support before planning burned-in captions.

## Find the cut

1. Check duration, frame rate, rotation, resolution, color information and the start time of each stream. Phone recordings can have an audio offset. Map words and pictures onto the same timeline before trimming.
2. Transcribe speech locally if possible. Keep the best complete take of each thought, including the breath before the first word and the end of the last consonant. Compare two similar takes in context before choosing.
3. For a short demo, open on the result and cut back to the action that produced it. Preserve the setup if removing it would change the meaning. Keep a screen recording wide enough to read each control.
4. For a reference edit, map its shot lengths, framing, caption rhythm and sound cues. Build from the user's own footage and cleared assets.
5. Watch the rough cut before adding graphics. Check that jump cuts do not skip necessary steps, change the speaker's claim or cut across a word.

## Fit the destination

- For vertical clips, check the frame against the destination's controls. Follow the subject through each shot. A fixed center crop can lose hands, faces and cursor movements.
- Keep hooks to one short line in the speaker's voice. Caption the actual speech in phrases. Start a new cue at a sentence boundary and keep faces and key UI clear.
- Bring in an overlay only while it helps explain a line. Check timing against the final cut. Keep music below dialogue and listen for clipped peaks and abrupt joins.
- Preserve the source frame rate unless the delivery requires a change. Avoid repeated lossy encodes. Render a new version beside the earlier preview.

## Verify the export

Play the first and last seconds, then review each cut, crop change and caption transition. Compare audio and video lengths and check sync near the beginning, middle and end. Listen for repeated words or a clipped ending. Check the rendered size and orientation in the intended player.

Return the file and identify anything you could not verify. Keep publishing and paid generation separate from the edit unless authorized.
