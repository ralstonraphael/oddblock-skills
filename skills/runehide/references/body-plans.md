# Designing a family of different creatures

Read the [eight outlines](outlines.jpg) before choosing a recipe. Describe the animal in profile without its ears, horns, fins or color. What holds it up? Where is the heaviest part? What touches the ground when it turns? The answers lead to the body. Detail comes later.

## Starting anchors for a new recipe

| Example | Change the big shape here | What should stay true in a pose |
| --- | --- | --- |
| [Briarjack](../recipes/runner.py) | Move the shoulders and hips with matching `h` and `sep` in `body` and `feet`. Broaden the rib cage independently. | The feet plant underneath the body. Each ear follows the head. |
| [Crownkite](../recipes/wing.py) | Angle the torso forward. Change the wing joint and the arc along which feathers fan out. | The outer tips separate when folded. The beak and crest turn with the head. |
| [Lunasilk Viper](../recipes/coil.py) | Widen the supporting coil and change the neck path. Trade a high hood for an arched neck. | Neck rotation leaves the grounded coil still. |
| [Riftback](../recipes/gorilla.py) | Set the wrist contact first. Move elbow and shoulder to fit the reach. Lower the hips relative to the shoulders. | The fist follows the wrist, while forearm armor stays on the elbow branch. |
| [Atollcrusher](../recipes/crab.py) | Edit each hip, knee and toe in `LEGS`. Spread the back two pairs farther than the front. Change the big claw independently. | Rotate `L_Tong` and `R_Tong` toward the fixed hooks. Keep both sets of feet still. |
| [Tideweaver](../recipes/ray.py) | In `SECTIONS`, move the front edge back at the tips and vary the height. Keep neighboring sections in span order. | Check the whole disc. Two bends along each fin should preserve a continuous leading edge. |
| [Sunstride](../recipes/hopper.py) | Send the knees forward, fold the shins back and extend the toes beyond the knees. Lower the tail under the center of mass. | Lift the plume with `Tail_04`. The middle tail and both long feet should stay on the floor. |
| [Morelune](../recipes/snail.py) | Change foot length and shell radius together. Refit the spiral, the neck and the canopy roots to the new shell. | Tilt the neck, then bend just one feeler. The shell and foot should stay still. |

## Make a new shape from two existing ideas

Borrow a mechanism, then draw the outline from scratch. Move the borrowed joints into the new coordinate frame. Call `build(m)` only once. Every recipe starts with its own Body, and pasting two complete recipes together creates conflicting joint names.

- **Walking tide pool.** Put the shell garden on the rear half of a six-legged walker. Sink the front of the carapace and leave one pincer free to scoop. Attach the garden to the shell so it never swings with the claw.
- **Sail-backed sand runner.** Lengthen the hopper's torso until it leans ahead of the knees. Place one folding membrane between the wrist and shoulder on each side. Use short bands of the ray's disc to get a curved edge. Keep the hind feet longer than the forearms.
- **Bell swimmer.** Turn the snail's canopy upside down to make a swimming bell. Hang short chains around its edge and stagger the tips. Nest each first joint under the bell, so the streamers can trail individually behind it.
- **Marsh strider.** Raise the bird's shoulders above long, folded shins. Extend an S-shaped neck from the coil recipe and give it a downturned probe. Shrink the wings into balance fans. Check the space between the legs in a side view.

## Check the batch

1. Put the `outline.png` files from `--preview --views` side by side. Cover their labels. Identify each animal using the trunk, support and negative space. The framing normalizes size, so use `manifest.json` for actual scale.
2. If two outlines blur together, hide their ornaments mentally. Try moving one spine from horizontal to upright, changing the contact pattern, or shifting the widest point from the chest to the hips. Test the same camera again.
3. Compare the faces. Change eye placement, muzzle length and jaw construction to suit how each animal eats. Vary the expression with the pupil, catchlight and brow. Keep the shared stepped color ramps and faceted planes.
4. Open the posed views. Check the biggest movement on each body, then the quietest part that should stay planted. The automatic movement checks catch weighting mistakes. Your eyes catch shell gaps, bad balance and awkward poses.
