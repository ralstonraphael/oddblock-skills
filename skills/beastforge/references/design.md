# Design guide

## Outline first

Players see a pet at the size of a thumbnail. `outlines.png` shows each form at 96 pixels, enlarged. The report warns when two neighbouring forms share more than 90% of their outline.

Ways to change an outline without a new creature:

| Base has | Medium | Evolved |
| --- | --- | --- |
| Small shell | Taller shell with spines | A volcano with a crater |
| Two scythes | Longer, thicker scythes | Four blades |
| Short horns | Curled horns | Horns wider than the body |
| Closed wings | Half open | Spread, with a pattern across both |
| Candle | Torch | Blaze that lights the seams of the body |

Give each creature one feature that no other creature in your set has. When two look alike in black, change the stance or move the heaviest part. A new colour does not help.

## Faces

![Three animals, calm at the start and fiercer with each evolution.](faces.jpg)

A calm face is harder than an angry one. What worked for us:

- **Calm eye:** flat upper lid, round pupil, dark ring, little or no glow. A fully round eye under a high brow looks startled.
- **Calm brow:** thin, resting on the lid. A thick brow hides the eye from a raised camera.
- **Brow angle:** nearly level. Dead level can look sad on a round head. Try the outer end 3 to 6 degrees up, look through the game camera, then adjust. Some heads need it slightly down.
- **Angry from the first evolution on:** tilt the brow, narrow the lid, change the pupil to a slit.
- **Fangs and open mouths** belong to the evolutions.

Judge a face from the front, the side and the raised game camera. Every draft writes `faces.png` with the front and raised view of each form, and `--final` adds `views.png`. Front views hide most mistakes.

![Frostclaw from the front and from the raised camera.](frostclaw-faces.jpg)

## Things that made our creatures look cheap

- Spikes stuck onto a smooth body with no plate or root around them
- Parts that float, which usually show only from behind
- The same detail everywhere, so the eye has nowhere to rest. Keep the face and the main feature busy and the flanks calm.
- Every surface glowing. Keep glow under about a third of the body until the last form.
- Tiny symbols in the texture. Small swirls and crosses can turn into shapes you did not intend, so look at them enlarged.
