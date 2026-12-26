"""The bench and the reading of its events, measured on programs whose behaviour is known (harness/planted.py). Run: python3 -m unittest discover tests"""
import copy, json, pathlib, sys, unittest
H = pathlib.Path(__file__).parent.parent; sys.path.insert(0, str(H))
import analyse, judge
ROWS = {(r["client"], r["server"]): r for r in analyse.read(H / "data/planted/planted-1")}
G, S, O, C = "gave up", "still waiting", "answered", "handed over a cut answer as whole"
#            what became of it on A B C D E O, seconds on A..D, requests on B
TRUTH = {"idle3": ((G, G, G, G, S, O), 3, 1), "whole4": ((G, G, G, G, G, O), 4, 1), "again": ((G, G, G, G, S, O), 6, 2), "cut": ((G, G, C, C, S, O), 3, 1), "never": ((S, S, S, S, S, O), None, 1), "leaves": (("never began",) * 6, None, 0)}
class Truth(unittest.TestCase):
    def test_what_became(self):
        for c, (want, _, _) in TRUTH.items():
            self.assertEqual(tuple(ROWS[c, k]["became"] for k in "ABCDEO"), want, c)
    def test_seconds_and_requests(self):
        for c, (_, sec, asks) in TRUTH.items():
            self.assertEqual(ROWS[c, "B"]["requests"], asks, c)
            for k in "ABCD":
                if sec: self.assertAlmostEqual(ROWS[c, k]["wait"], sec, delta=.15, msg=f"{c} {k}")
                else: self.assertNotIn("wait", ROWS[c, k])
        self.assertAlmostEqual(ROWS["whole4", "E"]["wait"], 4, delta=.15); self.assertAlmostEqual(ROWS["again", "B"]["first_wait"], 3, delta=.15)
def made(b=1000.0, e="still waiting", long_end=None):
    """Invented records for the judge: 36 clients, three runs."""
    rows = []
    for i in range(36):
        for run in ("c1", "c2", "c3"):
            for k in "BE":
                w = b if k == "B" and i >= 18 else None
                rows.append({"run": run, "variant": "plain", "client": f"k{i}", "server": k, "became": "gave up" if w else "still waiting", **({"wait": w} if w else {"watched": 1210.0})})
        for run in ("u1", "u2", "u3"): rows.append({"run": run, "variant": "usual", "client": f"k{i}", "server": "E", **({"became": "still waiting", "watched": 301.0} if i < 12 else {"became": "gave up", "wait": 5.0})})
        rows.append({"run": "l1", "variant": "plain", "client": f"k{i}", "server": "B", **({"became": "still waiting", "watched": 19810.0} if long_end is None or i else {"became": "gave up", "wait": long_end})})
    return rows
def turn(row, w): row.pop("watched", None); row.update(became="gave up", wait=w)  # the record of a pair that ended
class Judge(unittest.TestCase):
    def test_all_hold_at_their_edge(self): self.assertEqual({h: v["held"] for h, v in judge.judge(made()).items()}, dict.fromkeys(("H1", "H2", "H3", "H4"), True))
    def test_each_can_fail(self):
        r = made(); turn(next(x for x in r if x["client"] == "k3" and x["run"] == "c2" and x["server"] == "B"), 900.0); self.assertFalse(judge.judge(r)["H1"]["held"])
        r = made()
        for i in range(6): turn(next(x for x in r if x["client"] == f"k{i}" and x["run"] == "c1" and x["server"] == "E"), 300.0)
        self.assertFalse(judge.judge(r)["H2"]["held"])
        r = made(); turn(next(x for x in r if x["client"] == "k1" and x["run"] == "u3"), 30.0); self.assertFalse(judge.judge(r)["H3"]["held"])
        self.assertFalse(judge.judge(made(long_end=7875.0))["H4"]["held"])
if __name__ == "__main__": unittest.main()
