#!/usr/bin/env python3
"""Real-player evidence for a Roblox game: fetch it, rank it, gate on it, compare versions.

  livecheck.py fetch   --universe U --place P [--version V] [--hours 24] --out DIR [--via key|studio]
  livecheck.py rank    ERRORS.csv|errors.json [--new-since "2026-12-24 12:10" | --new-since-version 1505] [--out LEDGER.md]
  livecheck.py gate    LEDGER.md
  livecheck.py compare SESSIONS.json|SESSIONS.csv --before 1511 --after 1514 [--min 20]
  livecheck.py rates   DIR_OLD DIR_NEW [DIR ...] [--min 20]

rates takes one fetch folder per version (fetch --version V) and shows each error per 100 play sessions.
fetch --via key     reads a read-only Open Cloud key from the environment variable ROBLOX_ANALYTICS_KEY, or on a Mac from the
                    Keychain item "roblox-analytics-key". It is never printed.
fetch --via studio  asks the open Roblox Studio. It answered 403 for a game that was not the one open in Studio.
rank reads the Creator Hub export ("Errors and warnings by count.csv") or the errors.json that fetch writes.
"""
import argparse, csv, datetime as dt, json, os, re, statistics, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

# Order matters: the first match wins. Lower number = handle first.
KINDS = [
    (1, "player data", r"profile|datastore|data store|\[data\]|acquire", "Players can lose progress. Blocks the release until explained."),
    (1, "server stall", r"script has run for over|exhausted allowed execution", "Everyone on that server froze for that long. One line in the report is enough to matter."),
    (2, "asset or setting", r"not accessible|permission|forked|failed to load|could not fetch|editable(image|mesh)|\bmesh\b.*(offset|chunk)|unable to download",
        "Often stays hidden in Studio, where your own account may load everything. Check who owns the asset, its permissions, and Experience Settings > Security of the LIVE game."),
    (3, "load order", r"infinite yield", "Something the code waits for never arrived on that device."),
    (3, "script error", r"[a-z_\]]:\d+\b|attempt to|invalid argument", "That feature stopped working for that player."),
    (4, "other", r"", "Read it and find out what the player sees."),
]
VERDICTS = ("FIXED", "NOT OURS", "ACCEPTED", "OPEN")
EMPTY = {"", "-", "?", "todo", "tbd", "none", "n/a", "unknown", "measure"}
LAG = ("Joining: time to first frame, long frames in the first 60 s", "Playing: long frames after the first 60 s", "Memory: Lua memory at 1, 5 and 15 minutes")
EXCUSE = re.compile(r"\b(not new|already there|was there before|pre-?existing|old error|known issue)\b", re.I)


def die(msg): sys.exit("STOP: " + msg)
def kind(msg): return next(k for k in KINDS if re.search(k[2], msg, re.I))
def group(msg):
    """Asset ids and runtime numbers differ per row but share one cause. Script line numbers (:149:) stay."""
    msg = re.sub(r"\d{6,}", "<id>", msg)
    return re.sub(r"(?<![:\d.])\d+(\.\d+)?(/\d+)*(?![:\d])", "<n>", msg).strip()


def when(text):
    text = re.sub(r"\s*\(.*\)$", "", (text or "").strip())
    text = re.sub(r"GMT([+-]\d{4})", r"\1", text).replace("Z", "+00:00")
    for f in ("%a %b %d %Y %H:%M:%S %z", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try: d = dt.datetime.strptime(text, f); break
        except ValueError: d = None
    if d is None:
        try: d = dt.datetime.fromisoformat(text)
        except ValueError: return None
    return d if d.tzinfo else d.astimezone()


def load_errors(path):
    p = Path(path)
    if p.suffix == ".json": return json.loads(p.read_text())
    with p.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    head = [h.strip().lower() for h in rows[0]] if rows else []
    def col(*names):
        return next((i for n in names for i, h in enumerate(head) if h == n), None) if head else None
    c, m = col("count"), col("message")
    if c is None or m is None: die(f"{p.name} needs the columns Count and Message, found {head}")
    sev, src = col("severity"), col("type", "source")
    seen, ver = col("first seen at", "first seen"), col("first seen version")
    get = lambda r, i: r[i].strip() if i is not None and i < len(r) else ""
    out = []
    for r in rows[1:]:
        if len(r) <= max(c, m): continue
        where = get(r, m + 1) if head[m + 1:m + 2] == [""] else ""  # the export leaves the stack column without a name
        out.append({"count": int(re.sub(r"\D", "", r[c]) or 0), "message": r[m].strip(), "severity": get(r, sev), "source": get(r, src),
                    "firstSeen": get(r, seen), "firstVersion": int(get(r, ver) or 0), "stack": where})
    return out


def rank(a):
    since = when(a.new_since) if a.new_since else None
    if a.new_since and not since: die("could not read --new-since, use 2026-12-24 12:10")
    groups = {}
    for e in load_errors(a.file):
        g = groups.setdefault(group(e["message"]), {"count": 0, "rows": 0, "new": False, "example": e["message"], "where": "", "src": set()})
        g["count"] += e["count"]; g["rows"] += 1; g["src"].add(e.get("source") or "?")
        g["where"] = g["where"] or (e.get("stack") or "").split("\n")[0]
        t = when(e.get("firstSeen"))
        if t and since and len(e["firstSeen"].strip()) <= 10: t = t.replace(hour=23, minute=59)  # a date without a time counts as that whole day
        if (since and t and t >= since) or (a.new_since_version and (e.get("firstVersion") or 0) >= a.new_since_version): g["new"] = True
    order = sorted(groups.values(), key=lambda g: (min(KINDS.index(kind(g["example"])), 2), -g["count"]))
    clean = lambda s: re.sub(r"\s+", " ", s).replace("|", "/")[:150]
    lines = ["# Error ledger", "", f"Source: {Path(a.file).name}. {len(order)} causes, {sum(g['count'] for g in order)} reports.",
             "Every row needs a verdict (FIXED, NOT OURS, ACCEPTED, OPEN), what the player sees, and proof. ACCEPTED also needs the owner's yes in the proof.",
             "A count is reports, not players: one player can send thousands. Look the players up in the session logs.", "",
             "| # | Reports | New | Kind | Error (example) | Where | What the player sees | Verdict | Proof |", "|---|---|---|---|---|---|---|---|---|"]
    for i, g in enumerate(order, 1):
        more = f" (+{g['rows'] - 1} alike)" if g["rows"] > 1 else ""
        lines.append(f"| {i} | {g['count']} | {'NEW' if g['new'] else ''} | {kind(g['example'])[1]} | {clean(g['example'])}{more} | {clean(g['where'])} |  |  |  |")
    lines += [f"| {len(order) + i} | measure |  | lag | {t} | by device and version |  |  |  |" for i, t in enumerate(LAG, 1)]
    lines += ["", "## What the kinds mean", *(f"- {k[1]}: {k[3]}" for k in KINDS), "- lag: Replace \"measure\" with the number from the frame data."]
    text = "\n".join(lines) + "\n"
    if a.out:
        if Path(a.out).exists(): die(f"{a.out} exists, it may hold verdicts. Pick another name.")
        Path(a.out).write_text(text); print(f"{len(order)} causes written to {a.out}")
    else: print(text)


def gate(a):
    bad, seen = [], 0
    for line in Path(a.file).read_text().splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 9 or not cells[0].isdigit(): continue
        seen += 1
        n, error, player, verdict, proof = cells[0], cells[4], cells[6], cells[7].strip("*` ").upper(), cells[8]
        why = []
        if cells[1].lower() in EMPTY: why.append("no number")
        if verdict not in VERDICTS: why.append("no verdict (FIXED, NOT OURS, ACCEPTED or OPEN)")
        if verdict == "OPEN": why.append("still open")
        if player.lower() in EMPTY: why.append("what the player sees is empty")
        if proof.lower() in EMPTY: why.append("no proof")
        if EXCUSE.search(player + " " + proof): why.append('"not new" is not a verdict: old errors hurt players too')
        if verdict == "ACCEPTED" and "owner" not in proof.lower(): why.append("ACCEPTED needs the owner's yes in the proof")
        if why: bad.append(f"row {n} ({error[:60]}): " + "; ".join(why))
    if not seen: die("no ledger rows found in " + a.file)
    print("\n".join(bad)); print(f"GATE: {'NOT READY' if bad else 'READY'}: {seen - len(bad)} of {seen} rows settled")
    sys.exit(1 if bad else 0)


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None
def summary(ss):
    share = lambda f: 100 * sum(map(bool, map(f, ss))) / len(ss) if ss else None
    return {"sessions": len(ss), "lowest fps (averaged)": med([s["minFps"] for s in ss]),
            "% under 30 fps (averaged)": share(lambda s: s["minFps"] < 30), "% gone within 60 s": share(lambda s: s["durationMilliseconds"] < 60000),
            "% crashed": share(lambda s: s.get("exitReason") == "Crashed"), "memory MB, median": med([s.get("clientUsedMemoryMegabytes") for s in ss])}


def compare_csv(a):
    """Any table with one row per session: a version column, a device column, and numbers."""
    with open(a.file, encoding="utf-8-sig", newline="") as f: rows = list(csv.DictReader(f))
    head = list(rows[0]) if rows else []
    pick = lambda *names: next((h for h in head if h.strip().lower() in names), None)
    ver, dev = pick("version", "place version", "placeversion"), pick("device", "platform")
    if not ver or not dev: die(f"{a.file} needs a version and a device column, found {head}")
    def num(x):
        try: return float(x)
        except (TypeError, ValueError): return None
    thin = False
    for d in sorted({r[dev] for r in rows}):
        old, new = ([r for r in rows if r[dev] == d and r[ver].strip() == str(v)] for v in (a.before, a.after))
        ok = min(len(old), len(new)) >= a.min; thin |= not ok
        print(f"\n{d}: {len(old)} sessions on {a.before}, {len(new)} on {a.after}: " + ("enough to judge" if ok else f"NO VERDICT, needs {a.min} on each side"))
        for h in head:
            if h == ver or not any(num(r[h]) is not None for r in rows): continue
            b, c = med([num(r[h]) for r in old]), med([num(r[h]) for r in new])
            print(f"  median {h:24} {a.before}: {'-' if b is None else round(b, 1):>8}   {a.after}: {'-' if c is None else round(c, 1):>8}")
    sys.exit(2 if thin else 0)


def players(data):
    # Studio edit sessions are listed too: no client version, no fps, hours long.
    return [s for s in data if s.get("minFps") is not None and s.get("clientRobloxVersion")]


def rates(a):
    cols, table = [], {}
    for d in map(Path, a.dirs):
        ss = players(json.loads((d / "sessions.json").read_text())["playSessions"]); cols.append((d.name, len(ss)))
        for e in json.loads((d / "errors.json").read_text()):
            row = table.setdefault(group(e["message"]), {}); row[d.name] = row.get(d.name, 0) + e["count"]
    if len({n for n, _ in cols}) < len(cols): die("the folders need different names, for example v1500 and v1505")
    print("Reports per 100 play sessions. One player can send thousands, so check who sent them before calling a jump real.")
    print(" ".join(f"{n:>10}" for n, _ in cols)); print(" ".join(f"{str(c) + ' plays':>10}" for _, c in cols))
    for msg, row in sorted(table.items(), key=lambda t: -max(t[1].get(n, 0) / max(1, c) for n, c in cols)):
        print(" ".join(f"{100 * row.get(n, 0) / c:10.0f}" if c else f"{'-':>10}" for n, c in cols), "", " ".join(msg.split())[:110])
    thin = [n for n, c in cols if c < a.min]
    if thin: print(f"NO VERDICT for {', '.join(thin)}: fewer than {a.min} play sessions")
    sys.exit(2 if thin else 0)


def compare(a):
    if a.file.endswith(".csv"): return compare_csv(a)
    data = json.loads(Path(a.file).read_text()); data = data.get("playSessions", data)
    real = players(data)
    print(f"{len(real)} player sessions, {len(data) - len(real)} Studio or unfinished ones left out")
    thin = False
    for plat in sorted({s["platform"] for s in real}):
        b, c = (summary([s for s in real if s["platform"] == plat and s["placeVersion"] == v]) for v in (a.before, a.after))
        ok = min(b["sessions"], c["sessions"]) >= a.min; thin |= not ok
        print(f"\n{plat}: " + ("enough sessions to judge" if ok else f"NO VERDICT, needs {a.min} sessions on each side"))
        for k in b: print(f"  {k:26} {a.before}: {'-' if b[k] is None else round(b[k], 1):>8}   {a.after}: {'-' if c[k] is None else round(c[k], 1):>8}")
    print("\nThis fps is averaged and hides freezes of a second or two. It can show a slow device, never a smooth one: use Glitchless or frames.luau for that.")
    seen = {s["platform"] for s in real if s["placeVersion"] == a.after}
    if "Phone" not in seen: print("\nPhone: NO VERDICT, no phone session on the new version yet"); thin = True
    sys.exit(2 if thin else 0)


def studio_caller():
    exe = "/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"
    if not Path(exe).exists(): die("Studio's MCP program was not found, use --via key")
    p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    n = 0
    def rpc(method, params):
        nonlocal n; n += 1
        p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n, "method": method, "params": params}) + "\n"); p.stdin.flush()
        for line in p.stdout:
            try: m = json.loads(line)
            except ValueError: continue
            if m.get("id") == n: return m.get("result") or {}
        die("Studio stopped answering")
    rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "livecheck", "version": "1"}})
    p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n'); p.stdin.flush()
    text = lambda tool, args: "\n".join(c.get("text", "") for c in rpc("tools/call", {"name": tool, "arguments": args}).get("content", []))
    for _ in range(20):
        studios = json.loads(text("list_roblox_studios", {}) or "{}").get("studios", [])
        if studios: break
        time.sleep(.5)
    else: die("no open Studio found")
    def call(method, path, body, scope):
        out = text("open_cloud_invoke", {"studio_id": studios[0]["id"], "method": method, "endpoint": path, "scopes": [scope], **({"body": json.dumps(body)} if body is not None else {})})
        head, _, rest = out.partition("\n\n")
        code = re.search(r"-> (\d+)", head)
        return int(code.group(1)) if code else 0, rest or out
    call.close = p.kill
    return call


def key_caller():
    key = os.environ.get("ROBLOX_ANALYTICS_KEY")
    if not key and sys.platform == "darwin":
        key = subprocess.run(["security", "find-generic-password", "-s", "roblox-analytics-key", "-w"], capture_output=True, text=True).stdout.strip()
    if not key: die("no key found. Set ROBLOX_ANALYTICS_KEY, or store it in the Mac Keychain as roblox-analytics-key")
    def call(method, path, body, scope):
        req = urllib.request.Request("https://apis.roblox.com" + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"x-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r: return r.status, r.read().decode()
        except urllib.error.HTTPError as e: return e.code, e.read().decode()
    call.close = lambda: None
    return call


def fetch(a):
    call = studio_caller() if a.via == "studio" else key_caller()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    def ask(method, path, body, scope):
        code, text = call(method, path, body, scope)
        if code == 403: die(f"403 for {path.split('?')[0]}: this login may not read universe {a.universe}. {text[:160]}")
        if code == 401: die(f"401 for {path.split('?')[0]}: the key is wrong, expired, or lacks this permission. Keys nobody uses for 60 days expire")
        if code not in (200, 202): die(f"{code} for {path.split('?')[0]}: {text[:300]}")
        return json.loads(text)
    end = dt.datetime.now(dt.timezone.utc); iso = lambda d: d.strftime("%Y-%m-%dT%H:%M:%SZ"); start = end - dt.timedelta(hours=a.hours)
    flt = [{"dimension": "Place", "values": [str(a.place)], "operation": "In"}]
    if a.version: flt.append({"dimension": "PlaceVersion", "values": [str(a.version)], "operation": "In"})
    try:
        r = ask("POST", f"/analytics-query-api/v1/universes/{a.universe}/metrics", {"metric": "ErrorCount", "granularity": "None", "startTime": iso(start), "endTime": iso(end),
                "breakdown": ["MessageHash"], "filter": flt, "limit": 100}, "universe.analytics:read")
        for _ in range(30):
            if r.get("done"): break
            time.sleep(1); r = ask("GET", "/analytics-query-api/" + r["path"], None, "universe.analytics:read")
        else: die("the error count did not finish in 30 s, try fewer hours")
        counts = {v["breakdowns"][0]["value"]: sum(p["value"] for p in v["dataPoints"]) for v in r["response"]["values"]}
        info, hashes = {}, list(counts)
        for i in range(0, len(hashes), 20):
            q = "&".join("messageHashIds=" + h for h in hashes[i:i + 20])
            d = ask("GET", f"/universe-performance-raqi/v1/events/logging/universe/{a.universe}/log-details?{q}&placeId={a.place}", None, "universe.analytics:read")
            info.update({v["id"]: v for v in d.get("values", [])})
        errs = [{"count": int(c), "message": info.get(h, {}).get("message", f"(no text for hash {h})"), "severity": info.get(h, {}).get("logSeverity", ""),
                 "source": info.get(h, {}).get("logSource", ""), "firstSeen": info.get(h, {}).get("firstSeenUtc", ""),
                 "firstVersion": info.get(h, {}).get("firstSeenPlaceVersion", 0), "stack": info.get(h, {}).get("stacktrace") or ""} for h, c in counts.items()]
        (out / "errors.json").write_text(json.dumps(errs, indent=1))
        s = ask("POST", f"/universe-session-metadata-service/v1/universes/{a.universe}/play-sessions/query",
                {"placeIds": [a.place], "startTime": iso(start), "endTime": iso(end), **({"placeVersions": [a.version]} if a.version else {})}, "universe:read")
        (out / "sessions.json").write_text(json.dumps(s, indent=1))
    finally: call.close()
    n = len(s.get("playSessions", []))
    print(f"{len(errs)} errors and {n} sessions of the last {a.hours} h written to {out}" + (". 500 sessions is the most one request gives: fetch one version at a time with --version" if n >= 500 else ""))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True)
    f = s.add_parser("fetch"); f.add_argument("--universe", type=int, required=True); f.add_argument("--place", type=int, required=True); f.add_argument("--version", type=int)
    f.add_argument("--hours", type=int, default=24); f.add_argument("--out", required=True); f.add_argument("--via", choices=("key", "studio"), default="key"); f.set_defaults(fn=fetch)
    r = s.add_parser("rank"); r.add_argument("file"); r.add_argument("--new-since"); r.add_argument("--new-since-version", type=int); r.add_argument("--out"); r.set_defaults(fn=rank)
    g = s.add_parser("gate"); g.add_argument("file"); g.set_defaults(fn=gate)
    c = s.add_parser("compare"); c.add_argument("file"); c.add_argument("--before", type=int, required=True); c.add_argument("--after", type=int, required=True)
    c.add_argument("--min", type=int, default=20); c.set_defaults(fn=compare)
    t = s.add_parser("rates"); t.add_argument("dirs", nargs="+"); t.add_argument("--min", type=int, default=20); t.set_defaults(fn=rates)
    a = p.parse_args(); a.fn(a)

if __name__ == "__main__": main()
