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
