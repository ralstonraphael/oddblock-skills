# Where the evidence is

Checked against Roblox's and Glitchless's documentation on 2026-12-24. Lines marked (tried) were also run that day.

## What each source shows and misses

| Source | Shows | Misses |
|---|---|---|
| Creator Hub > Monitoring > Error Report | Every client and server error and warning with count, first seen, stack; filters for place, version, platform, severity and "New errors since" a version; CSV export | How many players; frame rate. In each 6-hour window it counts at most 500 different errors and 500 different warnings |
| Creator Hub > Monitoring > Observability > Sessions | One row per real session: device, version, averaged fps, memory, length, how it ended, that device's own errors | Freezes: its "lowest fps" never fell under 47 in 516 sessions of a game with known freezes of over a second. Also why a frame was slow |
| Creator Hub > Performance | Fps, crash rate, memory and server frame rate by platform and version | Needs 100 daily players; averages hide single long frames |
| Creator Hub > Monitoring > Crashes | Server crashes and out-of-memory snapshots | Phone app crashes (use Sessions, exit reason Crashed) |
| Glitchless | Every long frame with render, GPU, physics and new objects; time to first frame; ping; sessions by version | Refused assets, and crashes of the Roblox app. "0 errors" means script errors only |
| Studio, MicroProfiler, Script Profiler | Which code or engine work costs the time | What real players hit; real asset permissions |

Always read at least one source that lists errors and one that lists frames. If two sources disagree, say so, use the one with more sessions for that number, and name it.

## Getting the data

**By hand (always works):** Error Report, choose the place and "Last 24 hours", export "Errors and warnings by count" as CSV, then run `rank` on it. Choose a version before you judge a version.

For `compare`, a hand-made CSV works too: one row per session, a version column, a device column, and any numbers such as long frames per minute after the first 60 seconds.

**By script:**

    python3 scripts/livecheck.py fetch --universe U --place P --hours 24 --out DIR --via key
    python3 scripts/livecheck.py rank DIR/errors.json --new-since-version V --out LEDGER.md

`--via key` needs a read-only Open Cloud key with two permissions on that one game: `universe.analytics:read` (errors, metrics) and `universe:read` (play sessions). It is read from the environment variable `ROBLOX_ANALYTICS_KEY`, or on a Mac from the Keychain item `roblox-analytics-key`. Never reuse an upload key and never print a key.

This link opens the form with both permissions filled in (replace U with the universe id):

    https://create.roblox.com/dashboard/credentials?prefill=1&scope=universe.analytics%3AU%3Aread&scope=universe%3AU%3Aread

Run `python3 scripts/store_key.py` in the background: it opens a small window on the Mac. The owner presses "Copy Key To Clipboard" on the page, pastes into that window and presses Store. The key goes to the Keychain and nowhere else. Take no screenshot and read no text of the page while the key is on it. If the key lands in the chat anyway, press Regenerate on the key's Edit page and store the new one.

Roblox switches a key off after 60 days without use; turning "Enable Key" off and on revives it.

`--via studio` uses the login of the open Studio (tried). It worked for the game that was open and answered 403 for another game of the same owner.

### Endpoints, all on https://apis.roblox.com

| For | Request |
|---|---|
| Error counts (tried) | `POST /analytics-query-api/v1/universes/{U}/metrics` with metric `ErrorCount`, granularity `None`, breakdown `["MessageHash"]`, a time range and filters. Each filter needs `dimension`, `values` and `operation: "In"`. `PlaceVersion` only works together with `Place`. A 202 answer means: poll `GET /analytics-query-api/{path}` |
| Error text (tried) | `GET /universe-performance-raqi/v1/events/logging/universe/{U}/log-details?messageHashIds=A&messageHashIds=B&placeId={P}` |
| Sessions (tried) | `POST /universe-session-metadata-service/v1/universes/{U}/play-sessions/query` with `placeIds`, `placeVersions`, `platforms`, `minFps: {"max": 20}`, `exitReasons: ["Crashed"]`, `startTime`, `endTime`. At most 500 rows. Studio editing sessions are listed too: no client version, no fps, hours long |
| One player's errors (tried) | `GET /server-management/v1/universes/{U}/places/{P}/game-servers/{jobId}/client-sessions/{sessionId}/logs`, with `jobId` and `playSessionId` from the sessions. Read 30 to 60 sessions per version and count how many players have the error: that separates a real jump from one noisy player. One answer seems to stop at 25 lines, so counts per player are "at least" |
| One server's errors | `GET /server-management/v1/universes/{U}/places/{P}/versions/{V}/game-servers/{jobId}/logs` |

Performance metrics (`ClientFpsP10`, `ClientCrashRate15m` and so on) answer "not available for Universe" below 100 daily players (tried).

**Glitchless for an agent:** hosted server `https://api.glitchless.gg/mcp`; the owner adds it and signs in, without the delete permission. Then triage, read the evidence, compare versions. Leave out sessions marked as tests.

## Alarms

Creator Hub alerts need 100 daily players, allow 20 per game, and post to a webhook such as Discord. The owner sets them up. Start with these:

| Alert | Limit | For |
|---|---|---|
| Client crash rate, split by platform | above 3% | 5 checks in a row |
| Client fps, 10th percentile, phones | below 25 | 5 checks in a row |
| Server frame rate | below 50 | 3 checks in a row |
| Server memory | above 50% | 5 checks in a row |

Crash rates of a few players jump around: with 5 players online one crash is 20%. Look at the session list before calling it a trend.

Alerts do not cover errors, and `livecheck.py` does not watch by itself. Read the Error Report with "New errors since" the new version 15 minutes and 2 hours after every publish.

## Make the game easier to read

- Keep ids, names and numbers out of error messages. Each different text takes one of the 500 places.
- Ignore rules only hide an error. Use them for rows with the verdict NOT OURS.
- Wrap suspect code in `debug.profilebegin("Name")` and `debug.profileend()`: the profiler otherwise shows script work without the script's name.
- Send one custom event for "ready to play" with the seconds it took, so slow loading shows up per version.
