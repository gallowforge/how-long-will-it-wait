"""Two small pictures from the same data: social.png, 1200 by 630, for a link that is shared, and list.svg, 343 wide, for a list of works; that one takes its colours from the page it stands on."""
import subprocess

import facts, words as W
from kit.figures.canvas import Canvas, text_width
from kit.source import tool

SOCIAL = ("curl", "requests", "axios", "go-nethttp", "node-fetch-builtin", "net-http", "dotnet-httpclient")
LIST = (("curl", "requests", "axios", "go-nethttp"), ("node-fetch-builtin", "net-http", "okhttp", "httpx"), ("aiohttp", "dotnet-httpclient", "restsharp"))


def name(e):
    return e["name"] if e["lang"] == "Shell" else f'{e["lang"]} {e["name"]}'


def strand(c, x, y, w, h, p, share, tip):
    if p["waiting"]:
        c.path(f"M{x:.1f} {y:.2f}H{x + w:.1f}l{tip:.1f} {h / 2:.2f}l{-tip:.1f} {h / 2:.2f}H{x:.1f}Z", fill="alert")
        return x + w + tip
    c.rect(x, y, share(p["s"]) * w, h, "ink")
    return x + share(p["s"]) * w


def social(V, by, share, says):
    c, M = Canvas(1200, "print"), 56
    c.h = 630
    c.rect(0, 0, 1200, 630, "surface")
    c.text(M, 104, W.TITLE, 66, 600)
    n = c.text(M, 214, str(V["still"]), 96, 600, "alert")
    c.text(M + n + 20, 172, f'of {V["n"]} HTTP clients with no timeout set were still waiting', 31, 600)
    c.text(M + n + 20, 212, f'after {V["watch"]} when the server said nothing', 31, 500, "body")
    x, w, y, p = 420, 700, 258, 43
    for i in SOCIAL:
        e = by[i]
        c.text(M, y + 23, name(e), 30, 600)
        end = strand(c, x, y + 2, w, 22, e["at"]["B"], share, 14)
        if says(e):
            c.text(end + 14, y + 23, "gave up after " + says(e), 28, 500)
        y += p
    c.text(M, 602, "Bars on a log scale. " + W.STATE, 24, 500, "muted")
    c.text(1200 - M, 602, "gallowforge.dev", 24, 500, "muted", "end")
    return c


def small(V, by, counts, share, says):
    c = Canvas(343, "web")
    x, w = 146, 190
    c.text(0, 10, "upper line: the server says nothing", "small", color="muted")
    c.text(0, 24, "lower line: it sends one byte every 2 s", "small", color="muted")
    c.text(x, 42, "1 s", "small", color="muted")
    c.text(x + share(60) * w, 42, "1 min", "small", color="muted", anchor="middle")
    c.text(x + w + 5, 42, "5.5 h", "small", color="muted", anchor="end")
    y = 49
    for g, (ids, head) in enumerate(zip(LIST, (f'still waiting after {V["watch"]}, both lines', "gave up on silence, not on the drip", "gave up on both by themselves"))):
        c.line(0, y, 343, y, "ink", 1.2)
        n = c.text(0, y + 19, str(counts[g]), "big", 600, "alert" if g < 2 else "ink")
        c.text(n + 7, y + 18.4, head, "label", 600)
        y += 27
        for i in ids:
            e = by[i]
            assert e["group"] == g, (i, e["group"], g)
            c.line(0, y, 343, y, "line")
            c.text(0, y + 13.6, name(e), "label", 500)
            end = strand(c, x, y + 4, w, 4, e["at"]["B"], share, 4)
            strand(c, x, y + 11, w, 4, e["at"]["E"], share, 4)
            if says(e):
                c.text(max(end, x + share(e["at"]["E"]["s"]) * w if not e["at"]["E"]["waiting"] else end) + 5, y + (13.6 if g == 2 else 9.9), says(e), "small", 500)
            y += 19.5
        y += 9
    c.h = y - 6
    return c


def write(out, work, D, V, counts, rows, share, says, kit):
    by = {e["id"]: e for e in rows}
    s, n = social(V, by, share, says), small(V, by, counts, share, says)
    assert not s.problems() + n.problems(), s.problems() + n.problems()
    (work / "social.svg").write_text(s.svg())
    (work / "social.typ").write_text('#set page(width: 1200pt, height: 630pt, margin: 0pt)\n#image("social.svg", width: 1200pt)')
    subprocess.run([tool("typst"), "compile", "--ignore-system-fonts", "--font-path", str(kit / "fonts/print"), "--ppi", "72", str(work / "social.typ"), str(out / "social.png")], check=True)
    (out / "list.svg").write_text(n.svg(' class="n"') + "\n")
