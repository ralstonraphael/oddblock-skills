# From symptom to cause

## Whose lag is it?

| What players say | Who is slow | Measure |
|---|---|---|
| "It lags for me", others are fine | That device | Client frame times by device |
| Everyone in the server freezes together | The server | Server heartbeat (tops out at 60), "Script has run for over" |
| One player reacts late, fps is fine | The connection | Ping |
| The first minute is slow | Loading and streaming | Time to first frame, objects arriving per frame |
| It gets worse the longer they play | Memory that only grows | Lua memory at 1, 5 and 15 minutes |
| "Gameplay Paused" on screen | Streaming cannot keep up | Speed of the player against the streaming radius |
| White, black or silent things | Refused assets or settings | Error Report, asset owner, Experience Settings > Security |

A frame has 16.7 ms at 60 fps. Over 50 ms players feel a stutter. Over 33 ms on the server, the server is late.

## What a long frame is made of

Take the long frames and compare the parts:

- Render or GPU fills most of it: draw calls, transparent layers, shadows, particles.
- Physics fills most of it: unanchored parts, precise collision shapes.
- Many new objects in that frame: a large model arrives or is cloned at once. Put it in over several frames, or keep a pool.
- None of these: scripts, or the engine reacting to what scripts changed. Use the Script Profiler for time per function and the MicroProfiler for engine work.

Slow joining is mostly the download. Everything in ReplicatedStorage is sent to every player before they play, and so are models set to Persistent. The collision shapes of meshes count too: in one game they were most of what ReplicatedStorage weighed. Give meshes that nobody touches the collision fidelity Box, move what the client never reads to ServerStorage, and compare the received megabytes of one join before and after.

A listener on `workspace.DescendantAdded` runs once for every arriving object. Ten of them turn an arrival of 2,000 objects into 20,000 calls. Use one shared listener.

## Tools

| Question | Tool | Limit |
|---|---|---|
| Which frames are long, when, what arrived | `scripts/frames.luau` in this skill | Test copy only, never publish it |
| Which function costs the time | Script Profiler (`ScriptProfilerService`) | Scripts only, no engine work |
| Which engine work costs the time | MicroProfiler, Ctrl+Alt+F6, or Studio's `rbx-perf-profiling` skill | Holds the last 256 frames; stop it right after the hitch |
| What fills memory, what leaks | Studio's `rbx-scene-analysis` skill, `/scene-health` and `/fix-leaks` | Runs only during Play |
| What makes joining heavy | Studio setting "Print Join Size Breakdown" | |
| Bad connection | Studio's `rbx-network-simulator` skill | Delay, jitter and loss, no bandwidth cap |
| Weak processor | `BURN_MS` in `frames.luau`: extra work in every frame | Does not copy phone memory or GPU |

Studio runs server and client on one fast computer, so its numbers compare before with after and say nothing about a phone's fps. About 65% of a typical game's players are on Android, most with 2 to 4 GB of memory. Test on one cheap real phone, or say that nobody did: publish the TEST game, never the live one, and open it in the Roblox app on the phone with an account that may edit it.

## Reproduce it the way players hit it

1. Take device, version, second of play and place from a bad session.
2. Play that same stretch: same area, same speed, same upgrades. High-level players hit problems that new test accounts never see.
3. Write down the number, change one thing, measure the same stretch again.
4. If it cannot be reproduced, add a measurement to the next release. Do not ship a guess as a fix.

## Errors that often stay hidden in Studio

| Message | Check |
|---|---|
| "PBR textures may not be visible", "Failed to load object" | Roblox packs the maps of a SurfaceAppearance into one file, and its servers can lack the version a device needs, for hours after an update with many new skins. The surface then stays empty and the model shows one flat colour. The error report hides the object; the player's own log names it. Keep a plain painted texture under every skin, and put the skin on only after it has loaded. Studio draws its own preview, so try new skins in a published test game first |
| "does not have permission", "not authorized to access Asset" | For a group game, the group needs access, not only your account |
| "EditableImage / EditableMesh is not accessible" | Experience Settings > Security of the LIVE game |
| "is not allowed to be forked" | The asset belongs to someone else; copying its mesh or picture in code is refused |

Test these in a private server of the published game with an account that does not own the assets.

## Release checks

- Join on a phone, play 5 minutes, leave, join again: progress is still there.
- Play the busiest moment with other players and the best upgrades.
- Lua memory is flat between minute 5 and minute 15.
- Compare the settings of the test game and the live game. A switch that is on in one and off in the other gives errors that only live players see.
- Write down the version to go back to before publishing. Running servers keep the old version until they close or the owner restarts them.
