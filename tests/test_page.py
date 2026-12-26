"""The page's own arithmetic: the comparison with the other study, the clock, and the tested lines. python3 tests/test_page.py"""
import json, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "page"))
import facts

class Page(unittest.TestCase):
    def rows(self, wait):
        return {(r, i, s): {"wait": wait[s]} if wait[s] else {} for r in facts.COUNTED for i in facts.THEIRS for s in "ABE"}
    def test_compare_finds_differences(self):
        d = {(x["client"], x["server"]): x for x in facts.compare(self.rows({"A": 131.0, "B": None, "E": None}))}
        self.assertEqual(len(d), 39)
        self.assertTrue(d["urllib", "A"]["same"]); self.assertTrue(d["urllib", "B"]["same"])
        self.assertFalse(d["httpx", "B"]["same"])            # they: 5 s, we: still waiting
        self.assertFalse(d["java-httpclient", "A"]["same"])  # they: 262.5 s
    def test_beyond_their_watch_is_no_difference(self):
        d = {(x["client"], x["server"]): x for x in facts.compare(self.rows({"A": 131.0, "B": 900.0, "E": None}))}
        self.assertTrue(d["urllib", "B"]["same"])            # they stopped at 330 s
    def test_a_lost_reading_is_left_out(self):
        rows = self.rows({"A": 131.0, "B": None, "E": None}); rows["c1", "urllib", "A"] = {"became": "never began"}
        self.assertEqual(len(facts.seen(rows, "urllib", "A")), 2)
        self.assertTrue(next(x for x in facts.compare(rows) if (x["client"], x["server"]) == ("urllib", "A"))["same"])
        rows["c2", "urllib", "A"] = {"became": "never began"}
        with self.assertRaises(AssertionError): facts.seen(rows, "urllib", "A")
    def test_clock(self):
        self.assertEqual([facts.clock(x) for x in (5.02, 100, 131, 300, 18130, 19800)], ["5 s", "100 s", "2 min 11 s", "5 min", "5 h 2 min", "5 h 30 min"])
    def test_every_line_stands_in_its_program(self):
        c, l = json.loads((ROOT / "harness/clients.json").read_text()), json.loads((ROOT / "page/lines.json").read_text())
        self.assertEqual(set(l), {i for i in c if i != "bare" and not c[i].get("extra")})
        for i in l: facts.tested(c[i] | {"id": i}, l[i])
        with self.assertRaises(AssertionError): facts.tested(c["requests"] | {"id": "requests"}, "timeout=5")
    def test_programs_of_a_file(self):
        t = "a\nplain|b\nreal|c\nline|d\nafter|e\n"
        self.assertEqual([facts.variants.program(t, v) for v in ("plain", "real", "line", "after", "uncancelled")], ["a\nb\n", "a\nc\n", "a\nd\n", "a\nd\ne\n", "a\nc\ne\n"])
        self.assertEqual(facts.variants.program("a\nreal|c\nafter|e\n", "after"), "a\nc\ne\n")
    def test_a_program_lives_on(self):
        """With the printed line every program goes on after a good answer; the check can fail, because the earlier lines without a cancel do fail it."""
        rows = json.loads((ROOT / "data/pairs.json").read_text()); became = lambda run: {r["client"]: r["became"] for r in rows if r["run"] == run}
        k1, k0 = became("k1"), became("k0")
        self.assertEqual((len(k1), set(k1.values())), (36, {"went on"}))
        self.assertEqual({i for i, b in k0.items() if b != "went on"}, {"urllib", "urllib3", "requests", "lwp", "http-tiny", "php-streams", "java-urlconnection"})
unittest.main()
