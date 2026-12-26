"""From the raw events of the bench to one line per run and pair, data/pairs.json. No outcome is typed; every rule is here.

  python3 analyse.py [folder with runs] [file to write]"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).parent

def one(events, out, err, kind):
    """What became of one pair in one run. `events` are its events in order of time."""
    at = lambda w: [e for e in events if e["e"] == w]
    syn = [e for e in events if e["e"] == "socket" and e["state"] == "SYN-SENT"]; gone = [e for e in events if e["e"] == "socket" and e["state"] == "gone"]
    begin = {"A": syn, "E": at("sent"), "O": at("sent")}.get(kind, at("silent from here"))
    r = {"connections": len(syn) if kind == "A" else len(at("taken")), "requests": len(at("asked"))}
    ex, alive = at("exit"), at("still waiting at the end")
    if ex: r["code"] = ex[0]["code"]
    if not begin: return r | {"became": "never began" if not alive else "alive, no call seen"}
    t0 = begin[0]["t"]; shut = [e["t"] for e in (gone if kind == "A" else [e for e in events if e["e"] in ("client closed", "client reset")])]
    r["began"] = t0
    if shut: r["first_wait"] = round(shut[0] - t0, 4)
    if alive:
        r["socket"] = alive[0]["socket"]
        return r | {"became": "still waiting"}
    end = max(shut) if len(shut) >= r["connections"] else ex[0]["t"]  # a connection the server closed itself leaves no such event
    r["wait"] = round(end - t0, 4)
    quiet = r["code"] == 0 and not err.strip() and not out.strip("x.\n ")
    if kind == "O": return r | {"became": "answered" if r["code"] == 0 and "hello from the server that answers" in out else "failed"}
    return r | {"became": "handed over a cut answer as whole" if quiet and kind in "CDE" else "gave up"}

def read(run):
    meta = json.loads((run / "meta.json").read_text()); per = {}; timers = {}
    for l in open(run / "events.jsonl"):
        e = json.loads(l)
        if "pair" in e: per.setdefault(e["pair"], []).append(e)
        if e["e"] == "timers":
            for p, v in e["timers"].items(): timers.setdefault(p, []).extend(v)
    end = json.loads(l)["t"]
    for p, ev in per.items():
        c, k = p.split(); text = lambda s: (run / "log" / f"{c}.{k}.{s}").read_text(errors="replace")
        r = one(ev, text("out"), text("err"), k)
        if meta["variant"] in ("after", "uncancelled") and "began" in r:  # the program was to go on for 8 s after a good answer
            ex = [e["t"] for e in ev if e["e"] == "exit"]; lived = round(ex[0] - r["began"], 4) if ex else None
            r = {k: v for k, v in r.items() if k not in ("wait", "first_wait")} | {"lived": lived, "became": "went on" if r.get("code") == 0 and lived and lived >= 8 and "hello from" in text("out") and "still alive" in text("out") else "did not go on"}
        if r["became"] == "still waiting": r["watched"] = round(end - r["began"], 1)
        ka = [w for kind, w in timers.get(p, []) if kind == "02"]  # timer 02 on an open, idle connection: keep-alive
        r["keepalive"] = max(ka) if ka else None
        yield {"run": run.name, "variant": meta["variant"], "client": c, "server": k, **r}

if __name__ == "__main__":
    src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data/raw"; dst = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "data/pairs.json"
    rows = [r for d in sorted(src.iterdir()) if (d / "meta.json").exists() for r in read(d)]
    dst.write_text("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n"); print(len(rows), "pairs in runs", sorted({r["run"] for r in rows}))
