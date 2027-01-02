# How long will it wait?

36 HTTP clients, called with no timeout set, and a server that goes silent. Violetta Pidvolotska had already measured that most default calls do not end within 330 s on a dripping answer, and that a limit between bytes does not stop it (for "A Timeout Is Not a Deadline", code: [doi:10.5281/zenodo.24447081](https://doi.org/10.5281/zenodo.24447081), data: [doi:10.5281/zenodo.24447083](https://doi.org/10.5281/zenodo.24447083)). This chart adds 23 clients, a watch of 5.5 hours, two more kinds of silence, and one tested line for each client that ends the call.

**The chart:** [one sheet, PDF](public/how-long-will-it-wait.pdf). Reference chart, not peer reviewed. This is version 1.1; [what was corrected](CHANGES.md).

![17 of 36 HTTP clients with no timeout set were still waiting after 5.5 hours when the server said nothing](public/social.png)

## The answer

- **17** clients were still waiting after 5.5 hours when the server took the request and said nothing.
- **16** gave up on that server, but not on one that sends a byte every 2 s.
- **3** gave up by themselves on both.

**The limits.** A list, not a sample: the 36 were picked from what ships with each language and from usage counts, so 17 of 36 is not a share of programs in use. "Still waiting" ends where the watch ended. The 5.5 hours were watched once; three shorter runs lasted 20 minutes each. The server's machine stayed up; only its program went silent. 10 of the 17 had TCP keep-alive switched on and might end the call if the machine itself vanished. That was not tried. GET over HTTP/1.1, no proxy, no name lookup. Linux, loopback, no TLS, the newest stable versions of 25 December 2026. The drip promised 1,000,000 bytes; a stream without a length was not tried.

## The lines to copy

Each line was run three times on the silent server and on the drip, and ended the **whole call** after about 5 s (medians: 5.0 to 5.6 s); put in your own number. 7 lines (†) end the whole program, not only the call: they fit a script, not a server. 4 use Ruby's `Timeout`, which Ruby's documentation says "cannot be relied on to enforce timeouts for untrusted blocks". For httpx the line changes the program to the async client. After a good answer the program must also live on, and with each of these lines it did. An honest slow answer is cut as well. "Still waiting" means after 5.5 hours.

| Client | Version | Nothing set, silence | Nothing set, drip | The line | With it: silence, drip |
|---|---|---|---|---|---|
| Shell curl | 8.24.0 | **still waiting** | **still waiting** | `curl --max-time 5 url` | 5.0 s, 5.0 s |
| Python [urllib.request](clients/src/urllib.py) | 3.15.3 | **still waiting** | **still waiting** | `signal.alarm(5) … signal.alarm(0)` † | 5.0 s, 5.0 s |
| Python [requests](clients/src/requests.py) | 2.34.2 | **still waiting** | **still waiting** | `signal.alarm(5) … signal.alarm(0)` † | 5.0 s, 5.0 s |
| Node.js [http.get](clients/src/node-http.mjs) | 26.15.1 | **still waiting** | **still waiting** | `signal: AbortSignal.timeout(5000)` | 5.0 s, 5.0 s |
| Node.js [node-fetch](clients/src/node-fetch.mjs) | 3.3.2 | **still waiting** | **still waiting** | `signal: AbortSignal.timeout(5000)` | 5.0 s, 5.0 s |
| Node.js [gaxios](clients/src/gaxios.mjs) | 8.4.0 | **still waiting** | **still waiting** | `signal: AbortSignal.timeout(5000)` | 5.0 s, 5.0 s |
| Node.js [axios](clients/src/axios.mjs) | 1.23.0 | **still waiting** | **still waiting** | `signal: AbortSignal.timeout(5000)` | 5.0 s, 5.0 s |
| Go [net/http](clients/src/go-nethttp.go) | 1.27.5 | **still waiting** | **still waiting** | `http.Client{Timeout: 5 * time.Second}` | 5.0 s, 5.0 s |
| Go [resty](clients/src/resty.go) | 2.17.2 | **still waiting** | **still waiting** | `client.SetTimeout(5 * time.Second)` | 5.0 s, 5.0 s |
| Go [fasthttp](clients/src/fasthttp.go) | 1.84.0 | **still waiting** | **still waiting** | `fasthttp.GetTimeout(nil, url, 5*time.Second)` | 5.0 s, 5.0 s |
| Go [go-retryablehttp](clients/src/retryablehttp.go) | 0.7.8 | **still waiting** | **still waiting** | `context.WithTimeout(…, 5*time.Second)` | 5.0 s, 5.0 s |
| Java [HttpClient](clients/src/java-httpclient.java) | 27.0.1 | **still waiting** | **still waiting** | `.timeout(Duration.ofSeconds(5))` ‡ | 5.0 s, 5.0 s |
| Java [HttpURLConnection](clients/src/java-urlconnection.java) | 27.0.1 | **still waiting** | **still waiting** | `schedule(… exit(1) …, 5000); … cancel()` † | 5.3 s, 5.3 s |
| Rust [reqwest](clients/src/reqwest.rs) | 0.13.5 | **still waiting** | **still waiting** | `.timeout(Duration::from_secs(5))` | 5.0 s, 5.0 s |
| Rust [ureq](clients/src/ureq.rs) | 3.6.0 | **still waiting** | **still waiting** | `.timeout_global(Some(Duration::from_secs(5)))` | 5.3 s, 5.0 s |
| PHP [curl extension](clients/src/php-curl.php) | 8.6.1 | **still waiting** | **still waiting** | `curl_setopt($ch, CURLOPT_TIMEOUT, 5);` | 5.0 s, 5.0 s |
| PHP [Guzzle](clients/src/guzzle.php) | 8.8.1 | **still waiting** | **still waiting** | `['timeout' => 5]` | 5.0 s, 5.0 s |
| Shell wget | 1.25.0 | 5 h 2 min | **still waiting** | `timeout 5 wget -O - url` | 5.0 s, 5.0 s |
| Node.js [fetch](clients/src/node-fetch-builtin.mjs) | 26.15.1 | 5 min 2 s | **still waiting** | `signal: AbortSignal.timeout(5000)` | 5.0 s, 5.0 s |
| Node.js [undici](clients/src/undici.mjs) | 8.14.1 | 5 min 2 s | **still waiting** | `signal: AbortSignal.timeout(5000)` | 5.0 s, 5.0 s |
| Java [Apache HttpClient](clients/src/apache-httpclient.java) | 5.7 | 3 min | **still waiting** | `schedule(… abort() …, 5000); … cancel()` | 5.0 s, 5.0 s |
| Perl [LWP::UserAgent](clients/src/lwp.pl) | 6.83 | 3 min | **still waiting** | `alarm 5; … alarm 0;` † | 5.0 s, 5.0 s |
| Ruby [Net::HTTP](clients/src/net-http.rb) | 4.1.0 | 2 min | **still waiting** | `Timeout.timeout(5) { … }` | 5.0 s, 5.0 s |
| Ruby [HTTParty](clients/src/httparty.rb) | 0.25.1 | 2 min | **still waiting** | `Timeout.timeout(5) { … }` | 5.0 s, 5.0 s |
| Ruby [Faraday](clients/src/faraday.rb) | 2.17.0 | 60 s | **still waiting** | `Timeout.timeout(5) { … }` | 5.0 s, 5.0 s |
| Ruby [Excon](clients/src/excon.rb) | 1.24.0 | 60 s | **still waiting** | `Excon.get(url, timeout: 5)` | 5.0 s, 5.0 s |
| Ruby [httpclient](clients/src/httpclient.rb) | 2.11.0 | 60 s | **still waiting** | `Timeout.timeout(5) { … }` | 5.0 s, 5.0 s |
| PHP [file_get_contents](clients/src/php-streams.php) | 8.6.1 | 60 s | **still waiting** | `pcntl_alarm(5); … pcntl_alarm(0);` † | 5.0 s, 5.0 s |
| PHP [Symfony HttpClient](clients/src/symfony.php) | 8.2.2 | 60 s | **still waiting** | `['max_duration' => 5]` | 5.0 s, 5.0 s |
| Perl [HTTP::Tiny](clients/src/http-tiny.pl) | 0.096 | 60 s | **still waiting** | `alarm 5; … alarm 0;` † | 5.0 s, 5.0 s |
| Python [urllib3](clients/src/urllib3.py) | 2.8.1 | 12 s | **still waiting** | `signal.alarm(5) … signal.alarm(0)` † | 5.0 s, 5.0 s |
| Java [OkHttp](clients/src/okhttp.java) | 5.5.1 | 10 s | **still waiting** | `.callTimeout(Duration.ofSeconds(5))` | 5.0 s, 5.0 s |
| Python [httpx](clients/src/httpx.py) | 0.29.0 | 5 s | **still waiting** | `asyncio.timeout(5): … httpx.AsyncClient() …` | 5.0 s, 5.0 s |
| Python [aiohttp](clients/src/aiohttp.py) | 3.14.5 | 5 min | 5 min 1 s | `timeout=aiohttp.ClientTimeout(total=5)` | 5.6 s, 5.4 s |
| .NET [HttpClient](clients/src/dotnet-httpclient.cs) | 11.0 | 100 s | 100 s | `client.Timeout = TimeSpan.FromSeconds(5);` | 5.0 s, 5.0 s |
| .NET [RestSharp](clients/src/restsharp.cs) | 114.1.0 | 100 s | 100 s | `Timeout = TimeSpan.FromSeconds(5)` | 5.0 s, 5.0 s |

† ends the whole program, not only the call. `alarm` needs Unix, and `pcntl_alarm` is for command-line PHP. Cancel alarms and timers after the call, as shown: without the cancel, 7 of the 8 lines we tried ended a healthy program 5 s later. Ruby's `Timeout` can interrupt cleanup code. For HttpURLConnection we found no gentle limit; better use HttpClient.

‡ from Java 26. On Java 25 the same line ended the silent call, but on the drip and on half an answer the client was still waiting after 5 minutes, three times out of three.

`…` stands for code of your own; the name in the first column opens the whole program. In those files `plain|` marks the call without a timeout (4 of the 34 have no such mark: there the call is the same in every program), and `line|`, or `real|` where there is no `line|`, the tested line.

## Make the page again

```
./rebuild
```

It unpacks the recorded runs, works out every number, runs the tests, and writes `public/`, byte for byte as it is here. Needs Linux on x86-64 with `systemd`, Python 3.12 or later and [`uv`](https://docs.astral.sh/uv/); the first time it fetches the pinned tools of `paper-kit/`.

## Run the clients again

```
env/install.sh                              # runtimes and libraries, from nothing; or only some: env/install.sh node python go
./run try 20 BEO plain curl requests axios  # a short look: 20 s, silent server, drip, and one that answers
python3 show.py data/raw/try
```

```
./night                                     # the whole programme, about 7 hours, into data/raw/
python3 analyse.py; python3 judge.py; page/build
```

Third-party code runs in a [bubblewrap](https://github.com/containers/bubblewrap) sandbox (`box`): the system read-only, a private home, one writable folder, and in a run no network but the loopback. Needs besides the above: `bwrap`, `gcc`, `make`, `pkg-config`, and the headers of OpenSSL, GnuTLS, zlib and libyaml. Tried on Arch Linux only.

**What is checked.** `env/fetch.sh` takes the runtimes from their makers' addresses and refuses a file whose SHA-256 is not the one in `env/SHA256SUMS`. On 26 December 2026 we compared those sums:

| | with |
|---|---|
| Node.js, Go, the three JDKs (Adoptium), PHP, Ruby, rustup, Composer, Perl | the checksum that the maker publishes |
| curl | the maker's signature (key 27ED EAF2 2F3A BCEB 50DB 9A12 5CC9 08FD B71E 12C2) |
| wget | the signature, by a key in the GNU keyring; that key has expired since |
| Python | the release manager's Sigstore signature, and the checksum in the SPDX file |
| dotnet-install.sh, cpanm | no checksum is published: the same file as in the project's own repository |

The libraries come from their registries in the versions of `env/locks/`. The locks of npm, Go, Cargo, RubyGems and Maven hold checksums; those of pip and Composer hold versions, and what LWP itself needs is the newest of the day.

**What was not repeated from nothing.** On 26 December 2026 we cloned this copy into an empty folder, on the same machine. `./rebuild` gave every file as it is here. `env/install.sh` installed all runtimes, libraries and clients, and all 36 clients ran again, once: 20 s with no timeout set on the silent server, the drip and the one that answers, 20 s with the printed lines, and the check that a program lives on. All agreed with the recorded runs. Not repeated that way: the three runs of 20 minutes, the run of 5.5 hours, the older Javas, and anything on another machine or another Linux.

## Add a client

1. Write `clients/src/NAME.EXT`, as small as the others: the lines that differ get the marks `plain|`, `usual|`, `real|` and `after|` (`clients/variants.py` says what each means).
2. Add it to `harness/clients.json`, and its library to the environment, for example `./box install /lab/env/py/bin/pip install NAME`.
3. `./box install python3 /lab/clients/make.py`, then `./run try2 20 BEO plain NAME`, `./run try3 20 BEO real NAME`, `./run try4 40 O after NAME`, and look with `python3 show.py data/raw/try2`.
4. For the chart: its line in `page/lines.json`, its version in `page/versions.json`, and `./night`. The build stops if the line is not in the program that was tested.

## Where things are

| | |
|---|---|
| `PLAN.md` | the plan, its predictions, and dated notes on all that changed; `PLAN-as-stamped.md` is its text before the counted runs, with an [OpenTimestamps](https://opentimestamps.org/) proof beside it |
| `selection/` | how the 36 were chosen: the counts, each with its address, its date and the SHA-256 of the answer; the registries' answers themselves are not here |
| `clients/` | one small program per client; `DOCS.md` names the documentation behind each |
| `harness/` | the silent servers and the bench |
| `data/recorded.tar.xz` | the raw events of every run; `data/pairs.json` is what `analyse.py` makes of them, `data/verdicts.json` the predictions, judged |
| `data/pilot.tar.xz` | what was tried before the plan; not counted |
| `data/planted/`, `tests/` | programs whose behaviour is known, and the tests that the bench finds it |
| `data/theirs/` | the table of the earlier study that ours is compared with (CC BY 4.0) |
| `page/`, `paper-kit/` | the page, and the kit it is drawn with |
| `CHANGES.md` | what was corrected after version 1.0 |
| `SHA256SUMS` | the hash of every file: `sha256sum -c SHA256SUMS` |

## Who

By Ali Husain, [gallowforge.dev](https://gallowforge.dev/). The author set the goals and the quality standard, directed and supervised the work through an agent harness, followed the runs and results throughout, and decided what was kept, changed or dropped. Language-model agents (Claude Opus 5.6) wrote code, ran the experiments and drafted the page.

Code: MIT (`LICENSE-CODE.txt`). Text, data and figures: CC BY 4.0 (`LICENSE-TEXT.txt`). To cite: `CITATION.cff`.
