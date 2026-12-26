"""Which clients are in the study. Numbers come from the registries' own answers of 25 December 2026, taken out by read.py into counts.json (those of Java are
copied from the archived page named there, because the live page refuses programs). The rule is applied here; every candidate that falls out is printed with its reason."""
import json, pathlib
H = pathlib.Path(__file__).parent
SHARE, MOST = 1 / 3, 4
NOT = {  # a property of the package, not of its behaviour when a server is silent
 "httpcore": "engine: its page sends authors of programs to a higher client", "hyper": "engine: its page sends authors of programs to a higher client", "hyper-util": "engine", "follow-redirects": "adds one feature to a built-in client on the list",
 "Microsoft.Extensions.Http": "part of the built-in client", "Refit": "needs a declared interface; takes no plain address", "retrofit": "needs a declared interface; takes no plain address",
 "Mojolicious": "a web framework", "cookie_store": "not a client"}
N = {}
for r in json.loads((H / "counts.json").read_text()):
    for k, v in r["counts"].items(): N.setdefault(r["registry"], {})[k] = v
def of(registry, *names): return {k: N[registry][k] for k in names}
C = {
 "Python": ("downloads in 30 days, PyPI (top-pypi-packages, 1 December 2026)", of("hugovk.dev", "urllib3", "requests", "httpx", "httpcore", "aiohttp", "httplib2", "curl-cffi", "niquests")),
 "Node.js": ("downloads last month, npm", N["api.npmjs.org"]),
 "Go": ("packages that import it, pkg.go.dev", N["pkg.go.dev"]),
 "Java": ("artifacts that use it, mvnrepository.com, archived copy of 23 November 2025; the newest line of the same project is run", N["web.archive.org"]),
 "Rust": ("downloads in 90 days, crates.io, category HTTP client", N["crates.io"]),
 "Ruby": ("downloads in all, RubyGems", N["rubygems.org"]),
 "PHP": ("installs last month, Packagist", N["packagist.org"]),
 ".NET": ("downloads in all, NuGet", of("azuresearch-usnc.nuget.org", "Microsoft.Extensions.Http", "RestSharp", "Refit", "Flurl.Http", "RestEase")),
 "Perl": ("distributions that depend on it, MetaCPAN", N["fastapi.metacpan.org"])}
BUILT_IN = {"Shell": ["curl", "wget"], "Python": ["urllib.request"], "Node.js": ["fetch", "http.get"], "Go": ["net/http"], "Java": ["HttpClient", "HttpURLConnection"], "Rust": [], "Ruby": ["Net::HTTP"], "PHP": ["file_get_contents", "curl extension"], ".NET": ["HttpClient"], "Perl": ["HTTP::Tiny"]}
def pick(cands):
    ok = {k: v for k, v in cands.items() if k not in NOT}; top = max(ok.values()); out = []; why = {k: NOT[k] for k in cands if k in NOT}
    for k, v in sorted(ok.items(), key=lambda x: -x[1]):
        if v < SHARE * top: why[k] = f"{v / top:.0%} of the first"
        elif len(out) == MOST: why[k] = "fifth"
        else: out.append(k)
    return out, why
if __name__ == "__main__":
    n = sum(map(len, BUILT_IN.values())); res = {}
    for l, (src, c) in C.items():
        got, why = pick(c); n += len(got); res[l] = {"source": src, "counts": c, "in": got, "out": why}; print(f"{l}: {', '.join(got)}   | out: {'; '.join(f'{k} ({w})' for k, w in why.items())}")
    print("clients:", n); (H / "selection.json").write_text(json.dumps({"built in": BUILT_IN, "third party": res, "clients": n}, indent=1))
