"""The four predictions of PLAN.md, judged in their frozen wording from data/pairs.json. Writes data/verdicts.json."""
import json, pathlib
H = pathlib.Path(__file__).parent; WATCH = 1200; C, U = ("c1", "c2", "c3"), ("u1", "u2", "u3")
def judge(rows):
    rows = [r for r in rows if r["client"] != "bare" and r["run"][0] in "cul"]  # the runs of the plan
    clients = sorted({r["client"] for r in rows})
    get = {(r["run"], r["client"], r["server"]): r for r in rows}
    lasted = lambda r, s: r.get("watched", 0) >= s or r.get("wait", 0) > s  # still there s seconds after the silence began
    b = [c for c in clients if all(lasted(get[r, c, "B"], WATCH) for r in C)]
    e = [c for c in clients if any(not lasted(get[r, c, "E"], WATCH) for r in C)]
    u = [c for c in clients if all(lasted(get[r, c, "E"], 60) for r in U)]
    long = [r for r in rows if r["run"].startswith("l") and r["server"] in "BCDE" and r["client"] != "wget"
            and all(lasted(get[c, r["client"], r["server"]], WATCH) for c in C)]  # "still waiting after 20 minutes": this condition of the plan was missing until 26 December; see PLAN.md
    ended = [f"{r['client']} {r['server']}" for r in long if r["became"] != "still waiting"]
    return {"H1": {"held": len(b) >= 18, "n": len(b), "of": len(clients), "who": b}, "H2": {"held": len(e) <= 5, "n": len(e), "of": len(clients), "who": e},
            "H3": {"held": len(u) >= 12, "n": len(u), "of": len(clients), "who": u}, "H4": {"held": bool(long) and not ended, "n": len(ended), "of": len(long), "who": ended}}
if __name__ == "__main__":
    v = judge(json.loads((H / "data/pairs.json").read_text())); (H / "data/verdicts.json").write_text(json.dumps(v, indent=1)); [print(h, "held" if x["held"] else "REFUTED", x["n"], "of", x["of"], x["who"]) for h, x in v.items()]
