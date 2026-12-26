# Roblox Smooth Release

Find what lags or breaks for your real players, fix it, and know if it's safe to publish. Your game can run fine in Studio and still be broken on somebody's phone, so this skill starts from the errors real players already hit.

**[Free from Oddblock Studios](https://github.com/ralstonraphael/oddblock-skills) · [Agent instructions](SKILL.md) · [Lag symptoms and causes](references/causes.md) · [Where the data is](references/sources.md)**

## Get your error report (1 minute)

1. Open [Creator Hub](https://create.roblox.com/dashboard/creations) and pick your game.
2. Go to **Monitoring > Error Report** and set the date range to the last day.
3. Export **Errors and warnings by count** as a CSV and put it in your project folder.

No live game yet? Use [examples/sample-errors.csv](examples/sample-errors.csv). It's made up, so you can see how the skill works.

## Try it in Claude Code or Codex

Open your place in Roblox Studio with the Studio MCP server connected. You also need Python 3.9 or newer. Then paste this from your project folder:

```text
Clone https://github.com/ralstonraphael/oddblock-skills in a temporary folder and read skills/roblox-smooth-release/SKILL.md. Copy that whole skill folder into .claude/skills/ for Claude Code or .agents/skills/ for Codex in this project. Keep any existing version.

Then use it on [my Roblox game], which is open in Roblox Studio. My error report is [errors.csv]. Rank every error and tell me what the player sees for each one. Fix the worst three in Studio and measure before and after. Finish with the full list and tell me if I can publish: yes, yes with open problems, or no. Don't publish.
```

## What is inside

- **A ranked list of what hurts players.** Lost saves and frozen servers come first, even if they only happened once. An error with a big count can still be the smaller problem.
- **A verdict for every error**: fixed, not ours, accepted or open. "It was already there" doesn't count as an answer.
- **A frame probe** ([frames.luau](scripts/frames.luau)) that finds the long frames while you play and says what loaded in them. Use it in a test copy and delete it afterwards.
- **A version comparison** that checks if an update made things better or worse for real players.

## Good to know

- Studio runs on your computer, so it can't tell you the fps on a phone. Test on a real cheap phone before you call a phone problem fixed.
- The CSV export is all you need. Pulling the data by script is optional and needs a read-only Open Cloud key. Never paste a key into a chat.
- The window that stores the key ([store_key.py](scripts/store_key.py)) only works on a Mac. On Windows, set the environment variable `ROBLOX_ANALYTICS_KEY`.
- Tested on a Mac with Claude Code.

You may use this on free and paid games. The files themselves may not be resold. See [the license](ODDBLOCK-LICENSE.txt).

[Stuck? Ask in the Oddblock Discord](https://discord.gg/hyUh2VCseQ).
