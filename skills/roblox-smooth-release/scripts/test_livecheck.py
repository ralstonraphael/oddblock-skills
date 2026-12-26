"""python3 test_livecheck.py: checks ranking, the gate and the version comparison on small made-up data."""
import json, subprocess, sys, tempfile
from pathlib import Path
TOOL = Path(__file__).with_name("livecheck.py")
def run(*a):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, a)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    # the real export has two columns without a name after Message, and stacks with line breaks
    (d / "e.csv").write_text('Count,Severity,Type,First seen at,Message,,\n'
        '900,Error,Client,Thu Dec 10 2026 17:19:30 GMT-0800 (Pacific Standard Time),Failed to load object. PBR textures may not be visible in game.,"Workspace.A\nWorkspace.B",\n'
        '40,Warning,Client,Thu Dec 24 2026 12:14:25 GMT-0800 (Pacific Standard Time),Asset 109062830304466 is not allowed to be forked.,,\n'
        '30,Warning,Client,Thu Dec 24 2026 12:14:25 GMT-0800 (Pacific Standard Time),Asset 87872953847768 is not allowed to be forked.,,\n'
        '5,Error,Client,Thu Dec 24 2026 12:14:25 GMT-0800 (Pacific Standard Time),"Shop:601: invalid argument #3 to \'clamp\' (a | b)",,\n'
        '1,Error,Server,Thu Dec 24 2026 13:36:00 GMT-0800 (Pacific Standard Time),Script has run for over 18.580 seconds,,\n')
    code, out = run("rank", d / "e.csv", "--new-since", "2026-12-24 12:10", "--out", d / "l.md")
    rows = [l for l in (d / "l.md").read_text().splitlines() if l.startswith("| ") and l[2].isdigit()]
    assert code == 0 and len(rows) == 7, out                       # both fork lines are one cause, then 3 lag rows to measure
    assert "server stall" in rows[0] and "PBR" in rows[1]           # one server stall beats 900 reports
    assert "| 70 | NEW |" in rows[2] and "(+1 alike)" in rows[2]
    assert "| 900 |  |" in rows[1] and "Workspace.A" in rows[1] and "Shop:601" in rows[3]
    assert run("rank", d / "e.csv", "--out", d / "l.md")[0] != 0    # never writes over a ledger with verdicts

    def ledger(*tails): (d / "g.md").write_text("\n".join(r.removesuffix(" |  |  |  |") + t for r, t in zip(rows, tails)))
    assert all("| measure |" in r and "| lag |" in r for r in rows[4:]); lag = rows[4:]; rows = rows[:4]
    (d / "day.csv").write_text("Count,Message,First seen\n3,old thing,2026-12-23\n4,new thing,2026-12-24\n")
    (d / "k.csv").write_text("Count,Message\n9,Film:149 no plot 81/61\n2,Script has run for over 5 seconds\n1,Data:283 Profile still open\n")
    out = run("rank", d / "k.csv")[1]; assert "| 1 | 1 |  | player data" in out and "| 2 | 2 |  | server stall" in out and "| 3 | 9 |  | script error" in out, out
    out = run("rank", d / "day.csv", "--new-since", "2026-12-24 12:10")[1]; assert "| 4 | NEW |" in out and "| 3 |  |" in out  # dates without a time
    (d / "g.md").write_text(lag[1].removesuffix(" |  |  |  |") + " | stutters | FIXED | 9 to 2 a minute |"); assert "no number" in run("gate", d / "g.md")[1]
    good = " | the server freezes | FIXED | 18 s before, 0.2 s after |"
    ledger(good, " | animals are white | ACCEPTED | owner said yes 14:00 |", good, good); assert run("gate", d / "g.md")[0] == 0
    ledger(good, " | not new | ACCEPTED | owner said yes |", good, good); assert "not a verdict" in run("gate", d / "g.md")[1]
    ledger(good, " | animals are white | ACCEPTED | looks minor |", good, good); assert "owner's yes" in run("gate", d / "g.md")[1]
    ledger(good, " |  |  |  |", good, good); code, out = run("gate", d / "g.md"); assert code == 1 and "3 of 4" in out

    s = lambda v, plat, fps, n: [{"placeVersion": v, "platform": plat, "minFps": fps, "clientRobloxVersion": "0.7", "durationMilliseconds": 90000, "exitReason": "Ended"}] * n
    studio = [{"placeVersion": 2, "platform": "Phone", "minFps": None, "clientRobloxVersion": None, "durationMilliseconds": 9e7}] * 30
    (d / "s.json").write_text(json.dumps({"playSessions": s(1, "Phone", 12, 25) + s(2, "Phone", 40, 3) + s(1, "Computer", 60, 25) + s(2, "Computer", 60, 25) + studio}))
    code, out = run("compare", d / "s.json", "--before", 1, "--after", 2)
    assert code == 2 and "Phone: NO VERDICT" in out and "Computer: enough" in out and "30 Studio" in out, out
    (d / "s.csv").write_text("session,version,device,later\n" + "".join(f"a{i},1,phone,{i}\nb{i},2,phone,{i // 2}\n" for i in range(20)) + "c,1,computer,0\n")
    code, out = run("compare", d / "s.csv", "--before", 1, "--after", 2)
    assert code == 2 and "phone: 20 sessions on 1, 20 on 2: enough" in out and "computer: 1 sessions on 1, 0 on 2: NO VERDICT" in out, out
with tempfile.TemporaryDirectory() as t:
    d = Path(t)
    for v, plays, n in (("v1", 40, 40), ("v2", 20, 100), ("v3", 3, 3)):
        (d / v).mkdir(); (d / v / "errors.json").write_text(json.dumps([{"count": n, "message": "Asset 123456789 refused"}]))
        (d / v / "sessions.json").write_text(json.dumps({"playSessions": [{"minFps": 60, "clientRobloxVersion": "2"}] * plays + [{"minFps": None}] * 5}))
    code, out = run("rates", d / "v1", d / "v2"); assert code == 0 and "       100        500  Asset <id> refused" in out, out
    code, out = run("rates", d / "v1", d / "v3"); assert code == 2 and "NO VERDICT for v3" in out, out
print("all checks passed")
