---
name: roblox-smooth-release
description: Use when a Roblox game lags, stutters, freezes, pauses, crashes or loads slowly for players, when players report glitches or missing things that work fine in Studio, when reading the Creator Hub error report, Observability sessions or Glitchless data, before publishing a Roblox update, and after publishing to find out whether a fix worked for real players.
---

# Roblox smooth release

**Real players decide what is broken. Studio only helps you find out why.**

A fix is done when real sessions on the new version show it, on the devices that had the problem. Until then, say "fixed in Studio, not yet confirmed by players".

The script is `scripts/livecheck.py` in this skill's folder. If the project has notes on its own measuring scripts, use those too.

## The loop

1. **Collect** the last 24 hours from both sides, before opening any code: the Creator Hub error report AND the frame data (Observability sessions or Glitchless). Each is blind to what the other sees. Where to click, endpoints and blind spots: [references/sources.md](references/sources.md).
2. **Rank** into a ledger: `python3 scripts/livecheck.py rank ERRORS.csv --new-since "2026-12-24 12:10" --out LEDGER.md`. Use the time the current live version went out. Three lag rows are added for you: replace "measure" with the number per device.
3. **Fill "What the player sees"** for every row before choosing what to fix. Open the thing the error names and look: a white animal, a silent sound, a button that does nothing. If you have not looked, write your guess with "not looked at yet" and the verdict OPEN. Then order the list: lost progress and frozen servers, then what players complain about, then the rest by how many players it hits and how bad it looks to them.
4. **Find whose lag it is**, then reproduce it with a number. Symptom table and profiling tools: [references/causes.md](references/causes.md). Split frames into the first 60 seconds and later, and by device.
5. **Fix the cause** and measure the same scene before and after. For several causes at once, give each agent one lane: [references/swarm.md](references/swarm.md).
6. **Gate**: `python3 scripts/livecheck.py gate LEDGER.md`. READY plus the owner's yes to this publish means publish. NOT READY means use the three answers below.
7. **Confirm** after publishing: errors first seen since this version at 15 minutes and 2 hours. Then `fetch --version` the old and the new version and run `python3 scripts/livecheck.py rates DIR_OLD DIR_NEW` (errors per 100 plays: an old error can jump) and `compare` (devices, early leavers, crashes). Frames come from Glitchless. Update the ledger.

## Verdicts

Every ledger row ends with one of these. There is no fifth.

| Verdict | Proof it needs |
|---|---|
| FIXED | Before publishing: the reproduction that failed and now passes, or the number before and after. After publishing: real sessions agree |
| NOT OURS | Why it comes from Roblox or the player's network, and that players lose nothing |
| ACCEPTED | What the player sees, plus the owner's yes |
| OPEN | None. The gate stays NOT READY |

**The age of an error is not a verdict.** "Not new", "there before the update" and "nothing ties it to the lag" describe an error; they do not say what it does to players. An old error with the top count has hurt the most players for the longest time. This holds when the deadline is close, too: put the row in the answer, say what the player sees, and call it OPEN if you do not know.

## The three answers to "can I publish?"

Compare the new version with the one that is live now, not with a perfect game.

| Answer | When |
|---|---|
| No | The new version adds a problem or makes a row worse. Or it changes saving and nobody tested leaving and joining again. Or nobody has played it from joining to its busiest moment, on a real phone if phones are the complaint |
| Yes, with open rows | It makes nothing worse and fixes something. Holding it back would keep a known problem live. The owner sees the open rows, what players will notice, and the version to go back to, and says yes |
| Yes | The gate says READY |

Repairs that need no code come first when time is short: asset ownership, asset permissions and the live game's Experience Settings can often be put right without publishing.

## What to hand the owner

1. One of the three answers, and the one reason.
2. The ranked list. Every ledger row appears, small ones grouped, each with what the player sees and its verdict.
3. What was tested, on which device, and what was not.
4. After publishing: which numbers get checked, when, and the version to go back to.

## Thoughts that mean stop

| Thought | What is true |
|---|---|
| "That error is not new" | See Verdicts. Write down what the player sees. |
| "The monitoring tool says 0 errors" | It counts script errors. Refused skins, sounds and meshes only show in the Creator Hub report. |
| "It does not happen in Studio, so it is noise" | Under your own account Studio loads assets that players are refused, and the live game has its own settings. The report may be the only witness. |
| "Smooth in the phone emulator" | The emulator copies the screen, not the speed or the memory. |
| "The freeze is fixed, so the lag is fixed" | Joining and playing are separate rows. Count the long frames after the first minute. |
| "It is only one line" | "Script has run for over N seconds" once means everyone on that server froze. |
| "The numbers fell after the update" | Below 20 sessions per device on each version, say "no verdict yet". An error missing from a small sample proves little. |
| "3,695 against 170, so it is 20 times worse" | Counts are reports, and an older error had more hours to collect them. Compare per session over the same hours. |
