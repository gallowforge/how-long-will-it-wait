"""Everything the page says in numbers, from data/pairs.json. Nothing is typed that was measured."""
import csv, json, re, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
COUNTED, REAL, USUAL = ("c1", "c2", "c3"), ("r1", "r2", "r3"), ("u1", "u2", "u3")
CANCELLED = ("s1", "s2", "s3")  # the runs of the lines marked line| in clients/src/, which replaced the ones of r1 to r3 after the review
sys.path.insert(0, str(ROOT / "clients"))
import variants
SERVERS = "ABCDE"
THEIRS = {"urllib": "urllib.request", "urllib3": "urllib3", "requests": "requests", "httpx": "httpx", "aiohttp": "aiohttp", "node-fetch-builtin": "fetch", "axios": "axios", "java-httpclient": "java.net.http",
          "okhttp": "okhttp", "apache-httpclient": "apache-httpclient5", "go-nethttp": "net-http", "resty": "resty", "retryablehttp": "go-retryablehttp"}
LANGS = ["Shell", "Python", "Node.js", "Go", "Java", "Rust", "Ruby", "PHP", ".NET", "Perl"]


def printed(i):
    """The variant whose line the page prints, and the runs that tested it."""
    f = next((ROOT / "clients/src").glob(f"{i}.*"), None)
    return ("line", CANCELLED) if f and variants.printed(f.read_text()) == "line" else ("real", REAL)


def source(c, variant):
    """The program of a client as it was run: its file without the lines of the other variants."""
    if c["lang"] == "Shell":
        return c["run"][variant].replace("/lab/env/root/bin/", "").replace("{url}", "url")
    f = next((ROOT / "clients/src").glob(f'{c["id"]}.*'))
    return variants.program(f.read_text(), variant).strip("\n")


def bare(s):
    for a in ("sys.argv[1]", "process.argv[2]", "os.Args[1]", "$ARGV[0]", "ARGV[0]", "$argv[1]", "args[0]"):
        s = s.replace(a, "url")
    return re.sub(r"\s+|java\.util\.|std::time::", "", s)


def tested(c, line):
    """The line on the page must stand, piece by piece, in the program that was run."""
    whole, at = bare(source(c, printed(c["id"])[0])), 0
    for piece in line.split("…"):
        at = whole.find(bare(piece), at)
        assert at >= 0, f'{c["id"]}: {piece!r} is not in the program that was tested'


def clock(s):
    if s < 119.5:
        return f"{s:.0f} s"
    if s < 3600:
        m, r = divmod(round(s), 60)
        return f"{m} min {r} s" if r and m < 15 else f"{round(s / 60)} min"
    h, m = divmod(round(s / 60), 60)
    return f"{h} h {m} min" if m else f"{h} h"


def seen(rows, i, s):
    """The counted runs of a pair. On A the start of the wait is read from the kernel's table, and the bench leaves out the ports of its own fillers there: a client that
    was given such a port has no start. That reading is lost, not zero; the others count, and two are needed."""
    three = [rows[r, i, s] for r in COUNTED]
    kept = [r for r in three if not (s == "A" and r.get("became") == "never began")]
    assert len(kept) >= 2, (i, s, "fewer than two readings")
    return kept


def load(pairs):
    rows = {(r["run"], r["client"], r["server"]): r for r in json.loads(Path(pairs).read_text())}
    clients = json.loads((ROOT / "harness/clients.json").read_text())
    lines, versions = json.loads((HERE / "lines.json").read_text()), json.loads((HERE / "versions.json").read_text())
    long = sorted({r for r, _, _ in rows if r.startswith("l")})
    assert len(long) == 1, f"one long run is expected, not {long}"
    out, watched = [], []
    for i, c in clients.items():
        if i == "bare" or c.get("extra"):
            continue
        c = c | {"id": i}
        tested(c, lines[i])
        e = {"id": i, "name": c["name"], "lang": c["lang"], "version": versions[i], "line": lines[i], "plain": source(c, "plain"), "real_program": source(c, printed(i)[0]), "at": {}, "limit": {}, "usual": {}}
        for s in SERVERS:
            three = seen(rows, i, s)
            kinds = {r["became"] for r in three}
            assert not {k for k in kinds if k not in ("still waiting", "gave up", "handed over a cut answer as whole")}, (i, s, kinds)
            last = rows[long[0], i, s]
            if kinds == {"still waiting"}:
                p = {"waiting": last["became"] == "still waiting", "s": last.get("wait") or last["watched"], "from": "long run"}
                if p["waiting"]:
                    watched.append(last["watched"])
                r = last
            else:
                w = [r["wait"] for r in three if "wait" in r]
                p = {"waiting": False, "s": statistics.median(w), "lo": min(w), "hi": max(w), "from": "three runs" if len(three) == 3 else "two runs", "mixed": len(kinds) > 1}
                r = three[0]
            p |= {"requests": max(x["requests"] for x in [*three, last]), "connections": max(x["connections"] for x in [*three, last]), "cut": any("cut" in x["became"] for x in [*three, last]), "first": r.get("first_wait"), "keepalive": last.get("keepalive")}
            e["at"][s] = p
        for name, runs in (("limit", printed(i)[1]), ("usual", USUAL)):
            for s in "BE":
                three = [rows[r, i, s] for r in runs]
                assert name == "usual" or max(r.get("wait", 999) for r in three) < 6.5 and all(r["became"] == "gave up" for r in three), f"{i} on {s}: the line does not hold"
                if name == "limit":  # an alarm that nobody handles ends the program (signal 14); so does System.exit
                    e["ends"] = e.get("ends", False) or any(r.get("code") == -14 for r in three) or "exit(" in lines[i]
                e[name][s] = None if any(r["became"] == "still waiting" for r in three) else statistics.median(r["wait"] for r in three)
        lives = rows["k1", i, "O"]
        assert lives["became"] == "went on", f"{i}: with the printed line a healthy program did not live on"
        out.append(e)
    group = lambda e: 0 if e["at"]["B"]["waiting"] else 1 if e["at"]["E"]["waiting"] else 2
    assert not any(e["at"]["B"]["waiting"] and not e["at"]["E"]["waiting"] for e in out), "a client that waits on B and gives up on E needs a group of its own"
    out.sort(key=lambda e: (group(e), -round(0 if e["at"]["B"]["waiting"] else e["at"]["B"]["s"]), LANGS.index(e["lang"])))
    for e in out:
        e["group"] = group(e)
    d = [rows[r, "java-urlconnection", "E"]["wait"] for r in REAL]
    return {"slow": f"{min(d):.0f} to {max(d):.0f}", "java": java(rows), "rows": out, "watched": min(watched), "compare": compare(rows)}


def java(rows):
    """The tested program of Java's HttpClient on three Javas: seconds until it gave up, None if it still waited after 5 minutes in all three runs."""
    out = {}
    for v, i in (("25", "java-httpclient-25"), ("26", "java-httpclient-26"), ("27", "java-httpclient")):
        for s in "BDE":
            three = [rows[r, i, s] for r in ("j1", "j2", "j3")]
            assert len({r["became"] for r in three}) == 1 and three[0]["became"] in ("gave up", "still waiting"), (v, s, [r["became"] for r in three])
            out[v, s] = statistics.median(r["wait"] for r in three) if three[0]["became"] == "gave up" else None
    return out


def compare(rows):
    """Our three runs beside the study's rows for GET. A difference: another outcome, or more than 5 percent and more than 1 s apart."""
    t = {r["library"]: r for r in csv.DictReader((ROOT / "data/theirs/table_ix.csv").read_text().splitlines()) if r["program"] == "GET"}
    out = []
    for i, lib in THEIRS.items():
        for s, col in (("A", "S1"), ("B", "S3"), ("E", "S4")):
            cell = t[lib][col]
            m = re.match(r"error after ([\d.]+) s", cell)
            theirs = float(m[1]) if m else None
            assert m or cell.startswith("no return in 330 s"), cell
            ours = [r.get("wait") for r in seen(rows, i, s)]
            ours = None if any(x is None for x in ours) else statistics.median(ours)
            a, b = theirs, ours if ours is not None and ours <= 330 else None
            same = a is None and b is None or a is not None and b is not None and (abs(a - b) <= 1 or abs(a - b) <= .05 * a)
            out.append({"client": i, "server": s, "theirs": theirs, "ours": ours, "same": same})
    return out
