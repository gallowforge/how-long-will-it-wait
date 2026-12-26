# The documentation behind each program and each line

Opened on 26 December 2026, for the version that was run where the address allows it. Looked for: that the call of the `plain` program is one the documentation shows, and that the
printed line is current: described there and not marked as deprecated. No printed line is marked as deprecated on these pages.

| Client | Call without a timeout | The printed line |
|---|---|---|
| curl | `curl URL`: curl.se/docs/manpage.html | `--max-time`, same page: "maximum time in seconds that you allow each transfer to take" |
| wget | `-O`: the manual in the source of 1.25.0 (`doc/wget.texi`; the page at gnu.org did not answer) | `timeout`: man7.org/linux/man-pages/man1/timeout.1.html. The manual's own `--timeout` sets the limits for name, connection and reading, not for the whole call |
| urllib.request | `urlopen` in a `with` block: docs.python.org/3/library/urllib.request.html | `signal.alarm(5)` … `signal.alarm(0)`: docs.python.org/3/library/signal.html, whose example has both; "Availability: Unix" |
| urllib3 | `urllib3.request("GET", …)`: urllib3.readthedocs.io/en/stable/ | as above |
| requests | `requests.get(…)`: requests.readthedocs.io, Quickstart, which says that `timeout` "is not a time limit on the entire response download" | as above |
| httpx | `httpx.get(…)`: python-httpx.org/quickstart/ | `asyncio.timeout`: docs.python.org/3/library/asyncio-task.html (Python 3.11 and later); `AsyncClient`: python-httpx.org/async/ |
| aiohttp | `ClientSession`, `session.get`: docs.aiohttp.org/en/stable/ | `ClientTimeout(total=…)`: docs.aiohttp.org, Client Quickstart: "the whole operation" |
| fetch (Node.js) | `await fetch(…)`: nodejs.org/docs/latest-v26.x/api/globals.html | `AbortSignal.timeout(delay)`, same page |
| http.get | `http.get(url, callback)`: nodejs.org/docs/latest-v26.x/api/http.html | option `signal`, same page: "may be used to abort an ongoing request" |
| undici | `await request(…)`: README of 8.14.1 | option `signal`: docs/api/Dispatcher.md of 8.14.1 |
| node-fetch | `await fetch(…)`: README of 3.3.2 | section "Request cancellation with AbortSignal", same page |
| gaxios | `request({url: …})`: README of 8.4.0 | option `signal`, same page: "Enables aborting via AbortController" |
| axios | `await axios.get(…)`: README of 1.23.0 | option `signal`, same page; it is `CancelToken` that is deprecated there |
| net/http | `http.Get`: pkg.go.dev/net/http@go1.27.5 | `Client.Timeout`, same page: includes "reading the response body" |
| resty | `client.R().Get`: README of 2.17.2 | `client.SetTimeout`, same page |
| fasthttp | `fasthttp.Get`: pkg.go.dev, 1.84.0 | `fasthttp.GetTimeout`, same page |
| go-retryablehttp | `retryablehttp.Get`: README of 0.7.8 | `NewRequestWithContext`: pkg.go.dev, 0.7.8 |
| HttpClient (Java) | `client.send(request, BodyHandlers.ofString())`: API of Java 27, `HttpClient`; its example also sets a connect timeout, left out here | `HttpRequest.Builder.timeout`: API of Java 27: "to, at least, the instant an HttpResponse is constructed", and in a note that the built-in client counts "to the instant the response body is consumed". The page of Java 25 has no such note; the change is JDK-8208693, fixed in 26 |
| HttpURLConnection | `openConnection`: API of Java 27, `URLConnection` | none for the whole call. `Timer.schedule` and `cancel`: API of Java 27, `Timer` |
| Apache HttpClient | `HttpClients.createDefault()`, `execute(httpget, response -> …)`: the project's example `ClientAbortMethod.java` at 5.7 | `abort()`: API of `HttpUriRequestBase`, "Aborts execution of the request". The same example schedules `httpget::cancel` |
| OkHttp | `client.newCall(request).execute()`: README of 5.5.1 | `callTimeout`: docs/recipes.md and the comment in `OkHttpClient.kt` of 5.5.1: "spans the entire call" |
| reqwest | `reqwest::get(…)`: docs.rs, 0.13.5 | `ClientBuilder::timeout`: docs.rs, 0.13.5: "until the response body has finished" |
| ureq | `ureq::get(…).call()`: docs.rs, 3.6.0 | `timeout_global`: docs.rs, 3.6.0: "end-to-end" |
| Net::HTTP | `Net::HTTP.get(uri)`: docs.ruby-lang.org | `Timeout.timeout`: docs.ruby-lang.org, `Timeout`: "cannot be relied on to enforce timeouts for untrusted blocks" |
| Faraday | `Faraday.get(…)`: docs/getting-started/quick-start.md of 2.17.0 | as above |
| Excon | `Excon.get(…)`: README of 1.24.0 | `timeout`, same page: "if the entire request takes longer than" |
| httpclient | `clnt.get_content(…)`: comment in lib/httpclient.rb of 2.11.0 | as Net::HTTP |
| HTTParty | `HTTParty.get(…)`: README of 0.25.1 | as Net::HTTP |
| file_get_contents | example 1: php.net/manual/en/function.file-get-contents.php | `pcntl_alarm`: php.net/manual/en/function.pcntl-alarm.php; the book's introduction: "should not be enabled within a web server environment" |
| curl extension | `curl_exec`: php.net/manual/en/function.curl-exec.php | `CURLOPT_TIMEOUT`: php.net/manual/en/curl.constants.php |
| Guzzle | `$client->request('GET', …)`: docs.guzzlephp.org, Quickstart | `timeout`: docs.guzzlephp.org, Request Options: "total timeout of the request" |
| Symfony HttpClient | `$client->request('GET', …)`: symfony.com/doc/current/http_client.html | `max_duration`, same page: "the time a full request/response can last" |
| HttpClient (.NET) | `GetStringAsync`: learn.microsoft.com, `HttpClient`, .NET 11 | `HttpClient.Timeout`: learn.microsoft.com, .NET 11 |
| RestSharp | `client.GetAsync(request)`: restsharp.dev/docs/intro/ | `Timeout`: restsharp.dev/docs/advanced/configuration |
| HTTP::Tiny | `HTTP::Tiny->new->get(…)`: its documentation on CPAN | `alarm`: perldoc.perl.org/functions/alarm: 0 cancels it; the page shows a gentler form with `eval` |
| LWP::UserAgent | `$ua->get(…)`: its documentation on CPAN; its first example sets a timeout of 10 s, left out here | as above |
