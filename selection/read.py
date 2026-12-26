"""Takes the numbers that select.py needs out of the registries' saved answers and writes counts.json: for each answer its address, when it was saved, the SHA-256 of what was saved, and the counts.
The saved answers are the registries' own content and are not in the public copy. Run: python3 selection/read.py FOLDER-WITH-THE-SAVED-ANSWERS"""
import datetime, hashlib, json, pathlib, re, sys
D = pathlib.Path(sys.argv[1]); H = pathlib.Path(__file__).parent; out = []
def take(file, address, get, kept="the whole answer"):
    p = D / file; b = p.read_bytes(); at = datetime.datetime.fromtimestamp(p.stat().st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    out.append({"registry": address.split("/")[2], "address": address, "saved": at, "what was saved": kept, "sha256": hashlib.sha256(b).hexdigest(), "counts": get(b.decode())})
J = json.loads
want = ("urllib3", "requests", "httpx", "httpcore", "aiohttp", "httplib2", "curl-cffi", "niquests")
take("pypi-b.json", "https://hugovk.dev/top-pypi-packages/top-pypi-packages.min.json", lambda t: {k: v for k, v in ((r["project"], r["download_count"]) for r in J(t)["rows"]) if k in want})
for n in ("undici", "node-fetch", "gaxios", "axios", "follow-redirects", "got", "cross-fetch", "superagent", "request", "ky"): take(f"npm-{n}.json", f"https://api.npmjs.org/downloads/point/last-month/{n}", lambda t: {n: J(t)["downloads"]})
for m in ("github.com/go-resty/resty/v2", "github.com/valyala/fasthttp", "github.com/hashicorp/go-retryablehttp", "github.com/parnurzeal/gorequest", "github.com/imroc/req/v3", "github.com/dghubble/sling"):
    take(f"go-{m.replace('/', '_')}.html", f"https://pkg.go.dev/{m}", lambda t: {m: int(re.search(r"Imported by: ?([\d,]+)", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)))[1].replace(",", ""))}, "the line of the page with the version and the counts")
def maven(t):
    seen = {"Apache HttpClient": 16235, "OkHttp": 13397, "retrofit": 6413, "commons-httpclient": 3446}  # copied by hand from the page; each number must stand in it
    assert all(f"{v:,}" in t for v in seen.values()); return seen
take("mvn-wb.html", "https://web.archive.org/web/20251123202237/https://mvnrepository.com/open-source/http-clients", maven)
take("crates.json", "https://crates.io/api/v1/crates?category=web-programming::http-client&sort=recent-downloads&per_page=25", lambda t: {c["name"]: c["recent_downloads"] for c in J(t)["crates"]}, "name, recent downloads and version of each crate")
for n in ("faraday", "excon", "httpclient", "httparty", "rest-client", "typhoeus", "http"): take(f"gem-{n}.json", f"https://rubygems.org/api/v1/gems/{n}.json", lambda t: {n: J(t)["downloads"]})
for n in ("guzzlehttp/guzzle", "symfony/http-client", "amphp/http-client", "rmccue/requests", "laminas/laminas-http"): take(f"packagist-{n.replace('/', '__')}.json", f"https://packagist.org/packages/{n}.json", lambda t: {n: J(t)["package"]["downloads"]["monthly"]})
for f, q in (("httpclient", "http+client"), ("restclient", "rest+client"), ("taghttp", "tags:http")): take(f"nuget-{f}.json", f"https://azuresearch-usnc.nuget.org/query?q={q}&take=100&prerelease=false", lambda t: {r["id"]: r["totalDownloads"] for r in J(t)["data"] if r["id"] in ("Microsoft.Extensions.Http", "RestSharp", "Refit", "Flurl.Http", "RestEase")}, "name, version and downloads of each package")
for n in ("libwww-perl", "Mojolicious", "WWW-Mechanize", "Furl"): take(f"cpan-{n}.json", f"https://fastapi.metacpan.org/v1/reverse_dependencies/dist/{n}?size=1", lambda t: {n: J(t)["total"]}, "the total")
(H / "counts.json").write_text(json.dumps(out, indent=1) + "\n"); print(len(out), "answers read")
