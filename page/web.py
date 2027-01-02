"""The web page: the same rows as on the sheet, drawn with the browser's own boxes. A row opens its program and its record. Nothing is fetched."""
import base64, html, re, subprocess
from urllib.parse import quote

import facts, words as W
from kit import render
from kit.figures import theme as T

esc = lambda s: html.escape(s, quote=False)

CSS = """
.sheet { padding-bottom: 8px; }
.post-head { padding-bottom: 26px; } .post-head h1 { margin-top: 18px; }
.sub { margin-top: 14px; color: var(--ink); font-size: clamp(17px, 1.8vw, 22px); font-weight: 500; line-height: 1.35; }
.dated { margin-top: 20px; color: var(--muted); font-size: 14px; } .ask { padding-top: 6px; color: var(--ink); font-size: 15px; font-weight: 500; } .fix { display: none; } .line em { font-style: normal; font-weight: 600; font-size: 13px; color: var(--k-alert); white-space: nowrap; }
.credit { margin-top: 14px; max-width: 76ch; }
.credit a, .notes a { color: var(--ink); text-decoration: underline; text-underline-offset: 3px; text-decoration-color: var(--line-3); }
.sheet, .key { --cols: 236px minmax(240px, 1fr) 392px 54px 54px; }
.row, .axis, .key { display: grid; grid-template-columns: var(--cols); column-gap: 26px; align-items: center; }
.key { padding: 20px 0 6px; color: var(--ink); font-size: 14px; font-weight: 500; }
.key .how b { display: block; font-weight: 600; } .key .how span { display: flex; align-items: center; gap: 9px; line-height: 21px; }
.key .how small { display: block; font-size: 14px; color: var(--muted); font-weight: 400; margin-bottom: 4px; }
.key .how i { flex: none; width: 24px; height: 8px; } .key .how em { flex: none; width: 24px; font-style: normal; font-weight: 600; color: var(--k-alert); }
.big { position: relative; } .big .s { height: 10px; margin: 0 0 11px; } .big .s:last-child { margin: 0; }
.big + ol { line-height: 21px; grid-column: 3 / -1; }
.s { display: block; font-style: normal; height: 3px; margin: 0 0 1.4px; background: var(--k-ink); width: var(--w); }
.s:last-child { margin: 0; }
.on { background: var(--k-alert); width: calc(100% + 8px); clip-path: polygon(0 0, calc(100% - 4px) 0, 100% 50%, calc(100% - 4px) 100%, 0 100%); }
.axis { position: sticky; top: var(--bar-h, 57px); z-index: 5; padding: 10px 0 7px; background: var(--bg); border-bottom: 1.5px solid var(--ink); font-size: 13px; color: var(--muted); }
.axis b { color: var(--ink); font-weight: 600; } .axis .ends { grid-column: 4 / -1; text-align: right; display: grid; grid-template-columns: 1fr 1fr; column-gap: 20px; line-height: 1.35; } .axis .ends b { grid-column: 1 / -1; white-space: nowrap; }
.axis .line { line-height: 1.35; } .axis .line > span { display: block; } .key .how .slim { display: none; }
.ticks { position: relative; height: 18px; align-self: end; } .ticks span { position: absolute; left: var(--x); transform: translateX(-50%); white-space: nowrap; line-height: 18px; } .ticks span:first-child { transform: none; } .ticks span:last-child { transform: translateX(-80%); }
.group { display: flex; align-items: baseline; gap: 10px; margin: 0; padding: 26px 0 9px; color: var(--ink); font-size: 17px; font-weight: 600; line-height: 1.3; letter-spacing: -.01em; }
.group b { font-size: 30px; line-height: 1; font-weight: 620; } .group.hot b { color: var(--k-alert); }
.r { border-top: 1px solid var(--line-2); } .r:last-of-type { border-bottom: 1px solid var(--line-2); }
.r summary { list-style: none; cursor: pointer; padding: 6px 0; } .r summary::-webkit-details-marker { display: none; }
.r summary:hover, .r[open] summary { background: var(--tint); box-shadow: -12px 0 0 var(--tint), 12px 0 0 var(--tint); }
.who { display: flex; align-items: baseline; gap: 6px; font-size: 14.5px; line-height: 22px; min-width: 0; } .who b { color: var(--ink); font-weight: 600; white-space: nowrap; } .who i { font-style: normal; color: var(--muted); }
.who em { font-style: normal; font-weight: 600; color: var(--k-alert); } .who small { margin-left: auto; font-size: 13px; color: var(--muted); }
.bars { position: relative; }
.bars .wl { position: absolute; left: var(--x); top: 50%; transform: translateY(-50%); margin-top: -2px; padding: 0 5px; background: var(--bg); color: var(--ink); font-size: 13px; font-weight: 500; line-height: 16px; white-space: nowrap; }
.bars .wl.near { left: 0; padding-left: 0; }
.r summary:hover .wl, .r[open] .wl { background: color-mix(in srgb, var(--bg) 93%, var(--k-ink)); }
.line code { font: 400 13px/1.5 var(--mono); font-feature-settings: "calt" 0; color: var(--ink); overflow-wrap: anywhere; }
.num { text-align: right; font-size: 14px; color: var(--ink); font-variant-numeric: tabular-nums; } .num span { display: none; }
.open { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 22px 32px; padding: 16px 0 26px; }
.open h3 { font-size: 13.5px; font-weight: 600; color: var(--ink); margin: 0 0 8px; }
.open pre { margin: 0 0 16px; padding: 12px 14px; background: var(--bg-1); border: 1px solid var(--line); border-radius: 8px; overflow-x: auto; font: 400 12.5px/1.55 var(--mono); font-feature-settings: "calt" 0; color: var(--ink); white-space: pre; tab-size: 4; }
.open table { width: 100%; border-collapse: collapse; font-size: 13.5px; font-variant-numeric: tabular-nums; } .open th { text-align: left; font-weight: 500; color: var(--muted); }
.open th, .open td { padding: 6px 12px 6px 0; border-bottom: 1px solid var(--line); vertical-align: top; } .open td { color: var(--ink); } .open td.hot { color: var(--k-alert); font-weight: 600; } .open td:last-child, .open th:last-child { text-align: right; padding-right: 0; }
.also { margin-top: 14px; font-size: 14px; } .notes { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 300px), 1fr)); gap: 26px 40px; padding-top: 44px; font-size: 15px; } .notes .repo { overflow-wrap: anywhere; } .notes h2 { font-size: 15px; font-weight: 600; color: var(--ink); margin: 0 0 6px; letter-spacing: 0; } .notes code { font: 400 .92em var(--mono); color: var(--ink); overflow-wrap: anywhere; }
.top nav a.cta { white-space: nowrap; }
@media (max-width: 1180px) { .sheet, .key { --cols: 214px minmax(180px, 1fr) 346px 44px 44px; } .row, .axis, .key { column-gap: 16px; } .line code { font-size: 12.5px; } }
@media (max-width: 1080px) {
  .sheet, .key { --cols: 1fr auto auto; }
  .key { grid-template-columns: 1fr; row-gap: 12px; } .key .big { margin-right: 10px; } .key .big .s { height: auto; background: none; clip-path: none; width: auto; margin: 0 0 7px; font-size: 14px; line-height: 20px; }
  .key .big .s::after { content: ""; display: block; height: 7px; width: var(--w); background: var(--k-ink); } .key .big .s.on::after { width: calc(100% + 8px); background: var(--k-alert); clip-path: polygon(0 0, calc(100% - 4px) 0, 100% 50%, calc(100% - 4px) 100%, 0 100%); } .key .big .s span { display: inline; } .big + ol { display: none; } .key .how .slim { display: flex; }
  .axis { padding-right: 10px; grid-template-columns: 1fr; } .axis .line, .axis .ends, .axis > span:first-child { display: none; }
  .row { padding: 10px 0 12px !important; row-gap: 5px; } .who, .bars { grid-column: 1 / -1; } .bars { margin-right: 10px; } .bars .s { height: 4px; }
  .num { font-size: 13px; color: var(--muted); } .num span, .fix { display: inline; } .fix { color: var(--ink); font-size: 13px; font-weight: 600; }
  .open { grid-template-columns: minmax(0, 1fr); }
}
.big .s span { display: none; }
@media (max-width: 1080px) { .big .s span { display: inline; color: var(--ink); } }
@media (max-width: 520px) { .brand-role { display: none; } .row { --cols: auto auto 1fr; column-gap: 14px; } .line { grid-column: 1 / -1; } .num { justify-self: start; } .row .num:nth-last-child(2) { grid-column: 1; } }
"""


def code(s):
    s = esc(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s.replace("[doi]", f'<a href="{W.STUDY[1]}">{W.STUDY[2]}</a>').replace("[data]", f'<a href="{W.STUDY_DATA[0]}">{W.STUDY_DATA[1]}</a>').replace("[here]", f'<a class="repo" href="{W.HERE[0]}">{W.HERE[1]}</a>')


def became(p):
    if p["waiting"]:
        return "still waiting after " + facts.clock(p["s"])
    t = ("handed over a cut answer as whole after " if p["cut"] else "gave up after ") + (f'{p["s"]:.1f} s' if p["s"] < 119.5 else facts.clock(p["s"]))
    if p["from"] == "long run":
        return t + ", in the one long run"
    return t + (f', {p["lo"]:.1f} to {p["hi"]:.1f} s in {p["from"]}' if p["hi"] - p["lo"] >= .1 else f' in all {p["from"]}' if p["from"] == "three runs" else " in two runs") + (" (one reading lost)" if p["from"] == "two runs" else "")


def limits(u):
    b, d = (f"ended after {u[s]:.1f} s" if u[s] else "still waiting after 5 minutes" for s in "BE")
    return f"{b} on both servers" if b == d else f"on the silent server {b}, on the drip {d}"


def more_of(e, D):
    """What only the record of a row says."""
    if e["id"] == "java-urlconnection":
        return f' Tried first: <code>disconnect()</code> from a timer. It ended the drip only after {D["slow"]} s.'
    if e["id"] == "java-httpclient":
        J = D["java"]
        said = lambda v: ", ".join(f'{n} {f"{J[v, s]:.1f} s" if J[v, s] else "still waiting after 5 minutes"}' for s, n in (("B", "silence"), ("D", "half an answer"), ("E", "drip")))
        return f' The program with the tested line on older Javas. Java 25: {said("25")}. Java 26: {said("26")}.'
    return ""


def write(out, D, V, counts, heads, notes, ticks, share, says, signs, watch, kit, draft, only):
    pc = lambda s: f"{100 * share(s):.2f}%"
    strand = lambda p, inner="": f'<i class="s{" on" if p["waiting"] else ""}" style="--w:{pc(p["s"])}">{inner}</i>'
    first = D["rows"][0]
    more = max(e["at"]["B"]["requests"] for e in D["rows"]) > 1
    key = (f'<div class="key"><div class="how"><b>How to read a row</b><small>the first one, {esc(first["name"])}</small><span><i class="s on"></i>still waiting at the end</span><span><i class="s"></i>gave up by itself</span>'
           + ('<span><em>×2</em>asked again: 2 requests</span>' if more else "") + '<span><em>½</em>passed half as whole</span>' + f'<span class="slim"><em>†</em>{W.ENDS}</span>' + '</div><div class="big">'
           + "".join(strand(first["at"][s], f'<span>{"The server " if s == "A" else "… "}{W.SERVERS[s]}</span>') for s in "ABCDE") + "</div><ol>" + "".join(f'<li>{"The server " if s == "A" else "… "}{W.SERVERS[s]}</li>' for s in "ABCDE") + "</ol></div>")
    axis = ('<div class="axis" aria-hidden="true"><span></span><div class="ticks">' + "".join(f'<span style="--x:{pc(s)}">{t}</span>' for s, t in ticks)
            + '</div><span class="line"><span><b>One line that ends the call</b> tested with 5 s</span><span><em>†</em> ' + W.ENDS + '</span></span><span class="ends"><b>with this line, s</b><span>silent</span><span>drip</span></span></div>')
    rows, g = [], -1
    for e in D["rows"]:
        if e["group"] != g:
            g = e["group"]
            rows.append(f'<h2 class="group{" hot" if g < 2 else ""}"><b>{counts[g]}</b> {esc(heads[g])}</h2>')
        n, note = says(e), ""
        if n:
            x = max(e["at"][s]["s"] for s in "ABCDE" if not e["at"][s]["waiting"])
            inside = share(x) > .8
            note = f'<span class="wl{" near" if inside else ""}" style="--x:{pc(x)}">{esc(n)}</span>'
        told = "; ".join(f"{W.SERVERS[s]}: {became(e['at'][s])}" for s in "ABCDE")
        record = "".join(f'<tr><td>{W.SERVERS[s][0].upper() + W.SERVERS[s][1:]}</td><td{" class=hot" if e["at"][s]["waiting"] else ""}>{became(e["at"][s])}</td><td>{e["at"][s]["requests"]}</td></tr>' for s in "ABCDE")
        rows.append(f'<details class="r" id="{e["id"]}"><summary class="row"><span class="who"><i>{e["lang"]}</i> <b>{esc(e["name"])}</b>{f" <em>{signs(e)}</em>" if signs(e) else ""}<small>{e["version"]}</small></span>'
                    f'<span class="bars"><span class="sr">{esc(told)}</span><span aria-hidden="true">{"".join(strand(e["at"][s]) for s in "ABCDE")}{note}</span></span>'
                    f'<span class="line"><span class="fix">Fix: </span><code>{esc(e["line"])}</code>{" <em>†</em>" if e["ends"] else ""}{f" <em>{only[e["id"]]}</em>" if e["id"] in only else ""}</span><span class="num"><span>with it: silent </span>{e["limit"]["B"]:.1f}<span> s,</span></span><span class="num"><span>drip </span>{e["limit"]["E"]:.1f}<span> s</span></span></summary>'
                    f'<div class="open"><div><h3>The program, no timeout set</h3><pre tabindex="0">{esc(e["plain"])}</pre><h3>The same with the tested line</h3><pre tabindex="0">{esc(e["real_program"])}</pre></div>'
                    f'<div><h3>The record</h3><table><thead><tr><th scope="col">The server</th><th scope="col">The client</th><th scope="col">Requests</th></tr></thead><tbody>{record}</tbody></table><p class="also">With the timeout its documentation shows first, set to 5 s: {limits(e["usual"])}.{more_of(e, D)}</p></div></div></details>')
    body = (f'<header class="wrap post-head"><p class="sect-no">Reference chart{" · " + esc(draft) if draft else ""}</p><h1>{W.TITLE}</h1><p class="sub">{esc(W.SUB.format(**V))}</p><p class="dated"><time datetime="2026-12-26">26 December 2026</time> · {W.VERSION}</p><p class="credit">{code(notes[0][1])}</p></header>'
            f'<section class="wrap" aria-label="The chart"><p class="ask">Open a row for both programs and the full record.</p>{key}<div class="sheet">{axis}{"".join(rows)}</div></section>'
            f'<section class="wrap notes" aria-label="Notes">' + "".join(f"<div><h2>{h}</h2><p>{code(t)}</p></div>" for h, t in notes[1:]) + "</section>")
    t = (kit / "templates/paper.html").read_text()
    top, rest = t.split('<main id="main">')
    page = top + '<main id="main">' + body + "</main>" + rest.split("</main>")[1]
    face = lambda f: base64.b64encode((kit / "fonts/web" / f).read_bytes()).decode()
    fonts = "".join(f'@font-face{{font-family:"{n}";font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{face(f)}) format("woff2")}}' for n, w, f in (("Geist", "100 900", "geist.woff2"), ("JetBrains Mono", "400 500", "jetbrains-mono.woff2")))
    light = re.search(r'light = \((.*?)\+ T\.css_tokens\(T\.WEB_LIGHT\)\)', (kit / "kit/render.py").read_text(), re.S)[1]      # the kit's own light colours, so that they are not written twice
    light = "".join(re.findall(r'"([^"]*)"', light)) + T.css_tokens(T.WEB_LIGHT)
    css = (kit / "templates/paper.css").read_text().replace("/*DARK*/", T.css_tokens(T.DARK)).replace("/*LIGHTPAGE*/", light) + CSS
    js = (kit / "templates/paper.js").read_text().split("  // A small label beside a mark")[0] + "})();"
    keep = {"TITLE": W.TITLE, "AUTHOR": "Ali Husain", "LEDE": esc(W.ABOUT.format(**V)), "HOME": "https://gallowforge.dev/", "ROLE": "Software engineer and product designer", "ROBOTS": "", "SOCIAL": "", "FAVICON": quote(render.FAVICON), "FONTS": fonts, "CSS": css,
            "STATUS": f'<div class="status"><p class="wrap" role="note"><i aria-hidden="true"></i><b>{W.STATE}</b></p></div>', "PDF": "how-long-will-it-wait.pdf", "FOOT": "Ali Husain · Gallowforge · 26 December 2026", "JS": js}
    page = re.sub(r"\$([A-Z]+)\$", lambda k: keep[k[1]], page).replace('<div class="read" aria-hidden="true"><i></i></div>', "")
    (out / "index.html").write_text(page)
