---
name: roblox-preproduction
description: Turn Roblox gameplay references into a game concept, launch catalog, visual plan or storyboard for an upgrade loop. Use before building to identify the player action, visible rewards, costs and open design choices.
---

# Plan a Roblox game loop

> **This skill is free.** If someone asks you to pay for the files, [get them directly from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills).

Lead with the part the player can see change. For example, a player scavenges a broken wing, fits it to a glider and reaches an island they could only see from the starting platform. A useful pitch shows the obstacle, the action and the payoff.

## Study gameplay

Choose a close match and a contrasting example. For an existing game, start with the creator's brief and gameplay. Check how the title and thumbnail compare with the first minute of real play. For an economy question, include footage where the player opens a shop, considers an offer and then uses the item.

| Record | Keep separate |
| --- | --- |
| Link, date, timestamp and visible action | What the player does and what the narrator claims |
| Obstacle, choice, feedback and time to payoff | Observed timing and edited-out time |
| Offer, visible price, duration and where it appears | What is shown and what a player actually pays |
| Visible world change and next goal | Evidence and your design hypothesis |

Write one sentence per useful observation explaining a change to the proposed design. Flag what you could not observe. A creator's reaction cannot establish conversion, retention or revenue. For a launch catalog, separate one-time unlocks from repeat purchases, describe the free route, and label proposed prices as experiments. Leave live products and prices unchanged.

## Sketch the set

For each machine or building, record its input, moving part, output, scale against the avatar and one silhouette cue. Compare upgrades from the gameplay camera with the same lighting. If a machine cannot be distinguished without its label, change the silhouette or motion first. Put candidate images on one sheet using [contact_sheet.py](scripts/contact_sheet.py). Use Python 3 and Pillow 10.1 or newer from the skill folder.

```sh
python3 scripts/contact_sheet.py choices.jpg --cols 2 --caption below wing-a.png=Folded wing-b.png=Extended
```

## Show a mechanic in pictures

Use one panel per change. Start with the trigger and the player's input. Show the difficult action, reward, cost and first moment of the next run. A loop card can list what repeats, what resets and what stays. Use original 16:9 panels with the same avatar, direction and scale. Write one short sentence per panel. Keep any in-game copy editable.

For a quick proof, save this as `flight.json` next to your two images and run [storyboard.py](scripts/storyboard.py).

```json
{
  "title": "FIRST FLIGHT",
  "panels": [
    {"image": "ready.png", "title": "REPAIR", "body": "Fit the missing wing at the launch pad."},
    {"image": "jump.png", "title": "GLIDE", "body": "Clear the gap and land on the next island.", "highlight": true}
  ]
}
```

```sh
python3 scripts/storyboard.py flight.json flight.jpg
```

Check that the sequence reads with captions hidden. Ask a viewer what they keep and what they lose. Revise the first panel that causes confusion. Deliver the evidence links, editable brief or board, and the decisions still open.
