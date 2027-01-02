"""The page, from data/pairs.json: page/build [--data FILE] [--draft "words"] [--out FOLDER]. One sheet for print and one web page.
The colours, the typefaces and the canvas are those of the paper kit, which is used as it is."""
import argparse, base64, html, json, math, os, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = Path(os.environ["PAPER_KIT"])
sys.path[:0] = [str(KIT), str(HERE)]
import facts, words as W
from kit.figures import theme as T
from kit.figures.canvas import Canvas, text_width
from kit.source import tool

ap = argparse.ArgumentParser()
ap.add_argument("--data", default=str(HERE.parent / "data/pairs.json")); ap.add_argument("--draft", default=""); ap.add_argument("--out", default=str(HERE / "public"))
a = ap.parse_args()
OUT = Path(a.out); OUT.mkdir(parents=True, exist_ok=True)
D = facts.load(a.data)
ROWS = D["rows"]
END = 19800.0
assert D["watched"] >= END - 1, f'the long run was watched for {D["watched"]} s only'
WATCH = "5.5 hours"
TICKS = [(1, "1 s"), (10, "10 s"), (60, "1 min"), (300, "5 min"), (3600, "1 h"), (END, "5.5 h")]
share = lambda s: math.log(min(max(s, 1), END)) / math.log(END)
esc = lambda s: html.escape(s, quote=False)
S = facts.SERVERS


# ---------------------------------------------------------------- the sentences that depend on the data
def differ():
    d = [x for x in D["compare"] if not x["same"]]
    n, name = len(D["compare"]), {e["id"]: f'{e["lang"]} {e["name"]}' for e in ROWS}
    if not d:
        timed = [x for x in D["compare"] if x["theirs"] is not None and x["ours"] is not None]
        assert all(abs(x["ours"] - x["theirs"]) <= .05 * x["theirs"] for x in timed)
        return f"All {n} results both have agree: {n - len(timed)} times neither ended within 330 s, {len(timed)} times the times are within 5%."
    said = lambda v, w: facts.clock(v) if v else w
    one = [f'{name[x["client"]]}, {"no answer to the connection" if x["server"] == "A" else "nothing said" if x["server"] == "B" else "drip"}: {said(x["ours"], "over 20 min")} here, {said(x["theirs"], "over 330 s")} there' for x in d]
    return f"Of {n} results that both have, {n - len(d)} agree. " + "; ".join(one) + "."


reading = sum(e["usual"]["E"] is None for e in ROWS)
usual = f"With the timeout its documentation shows first, also 5 s, {reading} clients still read the drip after 5 minutes."
J = D["java"]
assert all(J[v, s] for v in ("26", "27") for s in "BDE"), "on Java 26 or 27 the line did not end the call"
late = [s for s in "BDE" if J["25", s] is None]
assert late == ["D", "E"], late
V = {"n": len(ROWS), "java": "On Java 25 its line ended neither the drip nor the half answer.", "watch": WATCH, "more": len(ROWS) - len(facts.THEIRS), "differ": differ(), "usual": usual}
ONLY = {"java-httpclient": "from Java 26"}  # a line that needs a newer runtime than many people run
for e in ROWS:
    assert e["limit"]["B"] and e["limit"]["E"], f'{e["id"]}: the tested line did not end the call'
V["still"] = sum(e["at"]["B"]["waiting"] for e in ROWS)
V["alive"] = sum(e["at"]["B"]["waiting"] and e["at"]["B"]["keepalive"] is not None for e in ROWS)
V["ends"] = sum(bool(e["ends"]) for e in ROWS)
counts = [sum(e["group"] == g for e in ROWS) for g in range(3)]
heads = [t.format(**V) for t in W.GROUPS]


def says(e):
    """The words beside the lines of a client: how long it waited on a server that says nothing."""
    b = e["at"]["B"]
    return "" if b["waiting"] else facts.clock(b["s"])


def signs(e):
    """The signs beside a name: how often it asked, and ½ if it passed half an answer on as whole."""
    n = e["at"]["B"]["requests"]
    return " ".join(([f"×{n}"] if n > 1 else []) + (["½"] if e["at"]["D"]["cut"] else []))


# ---------------------------------------------------------------- print
def sheet(mode="print"):
    c = Canvas(764, mode)
    x0, x1, xl, xb, xe = 184, 424, 443, 727, 764
    X = lambda s: x0 + share(s) * (x1 - x0)
    P, H = 3.1, 18.2

    def strand(x, y, p, h):
        end = x1 + 5 if p["waiting"] else X(p["s"])
        if p["waiting"]:
            c.path(f"M{x:.1f} {y:.2f}H{end - 3:.1f}L{end:.1f} {y + h / 2:.2f}L{end - 3:.1f} {y + h:.2f}H{x:.1f}Z", fill="alert")
        else:
            c.rect(x, y, end - x, h, "ink")

    # how to read a row: the first client, enlarged
    e, y = ROWS[0], 0
    c.text(0, 10, "How to read a row", "small", 600)
    c.text(0, 24, f'the first one, {e["lang"].replace("Shell", "").strip()} {e["name"]}'.replace("  ", " "), "small", color="muted")
    for j, s in enumerate(S):
        yy = 3 + 14.2 * j
        strand(x0, yy, e["at"][s], 8)
        c.text(xl, yy + 7.8, ("The server " if s == "A" else "… ") + W.SERVERS[s], "small", 500, "body")
    kx, ky = 0, 38
    c.path(f"M{kx} {ky}h19l3 3l-3 3h-19Z", fill="alert"); c.text(28, ky + 6.6, "still waiting at the end", "small", 600, "alert")
    c.rect(kx, ky + 14, 14, 6, "ink"); c.text(28, ky + 20.6, "gave up by itself", "small", 600)
    c.text(4, ky + 34.6, "×2", "small", 600, "alert"); c.text(28, ky + 34.6, "asked again: 2 requests", "small", 600)
    c.text(6, ky + 48.6, "½", "small", 600, "alert"); c.text(28, ky + 48.6, "passed half as whole", "small", 600)
    y = 98
    # heads of the columns
    w = c.text(xl, y - 13, "One line that ends the call", "small", 600); c.text(xl + w + 5, y - 13, "tested with 5 s", "small", color="muted")
    w = c.text(xl, y, "†", "small", 600, "alert"); c.text(xl + w + 4, y, W.ENDS, "small", color="muted")
    c.text(xe, y - 13, "with this line, s", "small", 600, anchor="end"); c.text(xb, y, "silent", "small", color="muted", anchor="end"); c.text(xe, y, "drip", "small", color="muted", anchor="end")
    axis = y
    y += 7
    top, g = y, -1
    grid = len(c.out)
    for i, e in enumerate(ROWS):
        if e["group"] != g:
            g = e["group"]
            y += 5 if i else 0
            c.line(0, y, c.w, y, "ink", 1.3)
            c.rect(0, y + 1, 30 + text_width(heads[g], 11.5, 600), 21, "surface")
            w = c.text(0, y + 17, str(counts[g]), "big", 600, "alert" if g < 2 else "ink")
            c.text(w + 7, y + 16.4, heads[g], "label", 600)
            y += 23
        c.line(0, y, c.w, y, "line")
        t = y + 12.8
        w = c.text(0, t, e["lang"], "small", color="muted")
        w += 4 + c.text(w + 4, t, e["name"], "small", 600)
        if signs(e):
            c.text(w + 5, t, signs(e), "small", 600, "alert")
        ys = y + (H - 4 * P - 2.3) / 2
        for j, s in enumerate(S):
            strand(x0, ys + P * j, e["at"][s], 2.3)
        note = says(e)
        if note:
            xn = max(X(e["at"][s]["s"]) for s in S if not e["at"][s]["waiting"]) + 6
            nw = text_width(note, 10.5, 500)
            if nw > x1 - xn:                                  # no room to the right of the end: on the lines, near their end
                xn = x0 + 3                                    # at their beginning, so that what follows is one piece and ends where the call ended
            c.rect(xn - 3, y + 1.4, nw + 6, H - 5.9 if e["at"]["E"]["waiting"] else H - 2, "surface")
            c.text(xn, t - (1.2 if e["at"]["E"]["waiting"] else 0), note, "small", 500)
        c.text(x0 - 9, t, e["version"], "small", color="muted", anchor="end")
        w = c.text(xl, t - .4, e["line"], 9.6, mono=True)
        if e["ends"]:
            c.text(xl + w + 5, t, "†", "small", 600, "alert")
        if e["id"] in ONLY:
            c.text(xl + w + 9, t, ONLY[e["id"]], "small", 600, "alert")
        c.text(xb, t, f'{e["limit"]["B"]:.1f}', "small", anchor="end"); c.text(xe, t, f'{e["limit"]["E"]:.1f}', "small", anchor="end")
        y += H
    c.line(0, y, c.w, y, "ink", 1.3)
    under = []
    for s, t in TICKS:
        q = Canvas(764, mode); q.line(X(s), axis + 3, X(s), y, "line2" if s < END else "ink", .7); under += q.out
        c.text(X(s) if s < END else x1 + 6, axis, t, "small", color="muted", anchor="middle" if s < END else "end")
    c.out[grid:grid] = under
    c.h = y + 2
    bad = c.problems()
    assert not bad, bad
    return c


def typ(s):
    s = re.sub(r"([#$@<>\\])", r"\\\1", s)
    s = re.sub(r"`([^`]+)`", lambda m: "#raw(" + json.dumps(m[1].replace("\\", ""), ensure_ascii=False) + ")", s)
    s = re.sub(r"\*([^*]+)\*", r"#emph[\1]", s)
    return s.replace("[doi]", f'#link("{W.STUDY[1]}")[{W.STUDY[2]}]').replace("[data]", f'#link("{W.STUDY_DATA[0]}")[{W.STUDY_DATA[1]}]').replace("[here]", f'#link("{W.HERE[0]}")[{W.HERE[1]}]')


notes = [(h, t.format(**V)) for h, t in W.NOTES]
plainly = " ".join([W.TITLE, W.SUB.format(**V), *(f"{h} {t}" for h, t in notes)]).replace("[doi]", W.STUDY[2]).replace("[data]", W.STUDY_DATA[1]).replace("[here]", W.HERE[1])
count = len(plainly.split())
print(count, "words")
assert count <= W.LIMIT, f"{count} words, the limit is {W.LIMIT}"

work = HERE / "work"; work.mkdir(exist_ok=True)
c = sheet()
(work / "chart.svg").write_text(c.svg())
alt = f"{len(ROWS)} HTTP clients in {len({e['lang'] for e in ROWS}) - 1} languages and the shell. " + " ".join(f"{n} {h}." for n, h in zip(counts, heads))
M, PW = 30, 595.28
draft = f'#place(top + right, text(size: 8pt, weight: 600, fill: rgb("#b8480b"), {json.dumps(a.draft)}))' if a.draft else ""
(work / "sheet.typ").write_text(f'''#set document(title: {json.dumps(W.TITLE)}, author: "Ali Husain", description: {json.dumps(alt)}, date: datetime(year: 2026, month: 12, day: 26))
#set page(paper: "a4", margin: (x: {M}pt, top: 20pt, bottom: 16pt))
#set text(font: "Geist", size: 7.4pt, fill: rgb("#36404d"), lang: "en", hyphenate: false)
#set par(leading: 3pt, spacing: 4.4pt, justify: false)
#show raw: set text(font: "JetBrains Mono", size: 1.12em, features: (calt: 0))
#show link: set text(fill: rgb("#0b0e13"))
{draft}
#block(below: 8pt, {{text(size: 21pt, weight: 600, fill: rgb("#0b0e13"), tracking: -0.028em)[#title[#text(size: 21pt, weight: 600)[{W.TITLE}]]]}})
#block(below: 8pt, text(size: 10pt, weight: 500, fill: rgb("#0b0e13"))[{typ(W.SUB.format(**V))}])
#block(below: 9pt)[{typ(notes[0][1])}]
#image("chart.svg", width: 100%, alt: {json.dumps(alt)})
#v(3pt)
#grid(columns: (1fr, .86fr, 1.28fr), column-gutter: 16pt, ..({", ".join("[" + " ".join(f'#block(breakable: false, below: 6pt)[#text(weight: 600, fill: rgb("#0b0e13"))[{notes[i][0]}.] {typ(notes[i][1])}]' for i in col) + "]" for col in ((1,), (2, 5), (3, 4)))}))
#place(bottom, text(size: 7pt, fill: rgb("#5a6370"))[Ali Husain · gallowforge.dev · 26 December 2026 · {W.STATE} · {W.VERSION}])
''')
pdf = OUT / "how-long-will-it-wait.pdf"
subprocess.run([tool("typst"), "compile", "--ignore-system-fonts", "--font-path", str(KIT / "fonts/print"), "--creation-timestamp", "1798243200", str(work / "sheet.typ"), str(pdf)], check=True)
from pypdf import PdfReader
pages = len(PdfReader(pdf).pages)
print("pages", pages, "chart height", round(c.h * (PW - 2 * M) / c.w), "pt")
assert pages == 1 or a.draft, f"{pages} pages"

import cards
cards.write(OUT, work, D, V, counts, ROWS, share, says, KIT)
import web
web.write(OUT, D, V, counts, heads, notes, TICKS, share, says, signs, WATCH, KIT, a.draft, ONLY)
