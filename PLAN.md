# Plan: how long will it wait?

**Question.** A program asks a server with its HTTP client as it comes, no timeout set. The server goes silent. How long does the client wait?

**Population.** 36 HTTP clients, chosen by `selection/select.py` before the counted run: for each of nine languages the clients that ship with it, and the most used third-party
client with every other one that has at least a third of its use, four at most; curl and wget for the shell. Newest stable versions of 25 December 2026. Program: the first example of
the client's own documentation. It is a list, not a sample: no share of programs in use follows from it. One bare socket runs beside them as a yardstick for the kernel alone.

**Servers** (loopback, own network namespace). A: never takes the connection. B: takes it, says nothing. C: headers, then nothing. D: headers and half of the promised body, then nothing.
E: headers, then one byte every 2 s without end. O: answers at once (control). E drips every 2 s, not 10: a gap must be shorter than the shortest limit between two bytes that is known (5 s).

**Measures,** all by program, from the server's clock and the kernel's socket table: seconds from the start of the silence until the client's last connection is closed; number of
connections and requests; exit code. A client that is there at the end "was still waiting after N". Exit code 0 on C, D or E counts as "handed over a cut answer as whole".

**Runs.** (1) Counted: all 36 x 5 pairs side by side, three times, 20 minutes each. Reason: the longest known limits on one wait are 131 s (Linux connect retries), 300 s (Node.js fetch, aiohttp) and
900 s (wget). (2) Long, once: every pair still waiting, 5 h 30 min. Reason: TCP keep-alive begins after 7,200 s and ends after 7,875 s; wget tries 20 times, about 5 h 2 min.
(3) Advice: the same clients with the timeout setting their documentation shows first, at 5 s, and with a limit on the whole call, at 5 s, on B, E and O, three times, 5 minutes each.

**Predictions.** Each is judged by a program in this wording.
- H1. On B at least 18 of the 36 clients are still waiting after 20 minutes in all three runs. *Wrong if* fewer are.
- H2. On E at most 5 of the 36 give up within 20 minutes in any run. *Wrong if* more do.
- H3. With the usual timeout setting at 5 s, at least 12 of the 36 are still reading from E after 60 s in all three runs. *Wrong if* fewer are.
- H4. No pair that was still waiting after 20 minutes on B, C, D or E ends within 5 h 30 min, wget apart. *Wrong if* one does.

**Controls.** On O every program must print the answer and exit 0; on B every limit on the whole call must stop its client. A client that fails O is left out and named. The bare socket must give up on A and nowhere else.

**Known before.** Three clients were run for 40 s, all pairs once for 62 s, and the usual setting for 45 s with an E of 10 s (`pilot/`, not counted). So every end within a minute was known; H1 and H2 were
written with that and with the documentation in mind. H3 with an E of 2 s, everything after 62 s, and H4 had not been seen.

**Left out.** A machine that vanishes (loopback answers keep-alive), TLS, names, proxies, HTTP/2, POST, other operating systems. A run that breaks off is repeated whole and named.

**Analysis.** Counts, medians and ranges of three; no test, no interval, because the list is counted whole. A pair whose three runs differ in kind is printed as such. The documentation's default is quoted
beside each measurement; whether they agree is worked out from the quoted number (within 10% or 1 s), not judged.

---

**Note of 25 December 2026, 18:02 (UTC, as are all times in these notes), before the counted run.** The scope was cut: no research paper comes out of this study, only a one-page reference chart. Reason: a search for earlier
work, finished after this plan was stamped, found the centre of the question already measured. Violetta Pidvolotska's study of timeouts in generated code (doi:10.5281/zenodo.24447081 and
10.5281/zenodo.24447083, 22 November 2026) ran the default call of 15 HTTP libraries, 13 of them on this list, against a server that takes the request and says nothing and one that drips, for up
to 330 s. It shows that most of those defaults do not end in that time and that a limit between two bytes does not stop a drip. We read its repository and data, not the manuscript.
The runs, the clients, the servers and the programs that judge them stay as planned. The predictions are still judged and kept in `data/verdicts.json`, but the page has no section on them.
Added: a comparison with that study for the shared clients. The text above this line is unchanged; `PLAN-as-stamped.md` is the file the time stamp belongs to.

**Note of 25 December 2026, 19:42, during the second counted run.** In run c1 the pair Apache HttpClient on A has no start: the kernel's table was read, but the bench leaves out the port numbers of its own
filler sockets, and a client that is given one of these numbers is left out with them. That is the likely reason; the client ended with code 1 after 135 s like its neighbours. The bench is not changed between counted
runs. Such a reading is left out and named, and the median is taken over the other two.

**Note of 25 December 2026, 20:41, after the advice runs, during the long run.** For Java's HttpURLConnection the limit on the whole call that this study had picked, `disconnect()` from a timer, did not hold: on E it
needed 6, 54 and 14 s, and the program then passed the cut answer on as whole. A second line, `System.exit(1)` from a timer, was tested the same way on B, E and O (runs x1 to x3) and held. The page shows the second line and names the
failure of the first. The other 35 lines ended the call in every run.

**Note of 26 December 2026, 02:11, after the long run.** `judge.py` as stamped counted for H4 every pair of the long run and printed "refuted, 57 of 140". The plan speaks only of pairs that were still waiting after 20 minutes; the
long run had started all pairs again, and those 57 are the clients that give up early in every run. With the plan's condition added, the program counts the pairs the sentence names. Both outcomes are reported.

**Note of 26 December 2026, 02:15.** The times of the four notes above are corrected. They were written by hand and said, in UTC, 18:10, 19:45, 20:50 and 02:20, each some minutes later than the commit that holds the note; now each has the time of
its commit (18:02, 19:42, 20:41, 02:11). No order changes: the scope was cut before the first counted trial, which began at 19:20.

**Note of 26 December 2026, 02:21, after a review of the finished page, before the runs it names.** A reader of our own who had not seen the work before recounted the results from the raw events (they match) and found faults in the advice, not in the
measurements. What is added because of that, and was not in the plan:
1. Runs j1 to j3 (305 s, servers B, D, E and O): the tested program of Java's HttpClient on Java 25, the newest long-term release, and on Java 26, beside Java 27.
2. Runs s1 to s3 (305 s, B, E and O): the lines that were never cancelled, now with their cancel after the call (`signal.alarm(0)`, `alarm 0`, `pcntl_alarm(0)`, `timer.cancel()`), and for httpx `asyncio.timeout` round its AsyncClient.
3. Run k1 (O): all 36 programs with the line that the page prints; after a good answer each goes on for 8 s and must end by itself with exit code 0. Run k0 is the counter-check: the earlier lines without their cancel.
4. In the long run `retryablehttp` on C has no socket in the last look at the kernel's table, though the server saw no close and the client was still running. The likely cause is the one of c1 above: its port was one of the bench's
fillers. What became of the pair does not rest on that look.
5. `analyse.py` rounds to four decimals instead of two, because the page rounded a second time: aiohttp's tested line on the drip is 5.449 s, printed as 5.5 and now as 5.4.

**Note of 26 December 2026, 02:30, after those runs.** Java 25: the line ended the call on B after 5 s; on D and E the client was still waiting after 5 minutes in all three runs. On Java 26 and 27 it ended all of them after 5 s, so the
page says "from Java 26". The nine new lines ended every call on B and E after about 5.0 s, HttpURLConnection after 5.3 s. In k1 all 36 programs lived on. In k0 seven of the eight earlier lines ended a healthy program after 5 s (Apache HttpClient's did
not), so the page prints the new ones. The page no longer says "the first example of each client's documentation": `clients/DOCS.md` gives the pages, and for some clients the first example sets a limit or another option, which we left out.
