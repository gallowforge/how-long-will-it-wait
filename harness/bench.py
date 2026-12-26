"""The test bench. Runs inside `./box run`: own network namespace, loopback only. Starts the silent servers, one port for each pair of client and
server, starts the clients, and writes down what the servers, the kernel's socket table and the process table show. It judges nothing.

  bench.py RUN SECONDS KINDS VARIANT [client ...]      KINDS: letters of ABCDE and O (answers at once); VARIANT: see clients/variants.py

Written to /lab/out/RUN/: meta.json, events.jsonl (every event with its time in seconds since the start), log/ (what each client printed)."""
import errno, json, os, pathlib, selectors, signal, socket, subprocess, sys, time
RUN, SECONDS, KINDS, VARIANT, ONLY = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5:]
H = pathlib.Path("/lab/harness"); B = "/lab/env/built"; R = "/lab/env/root"
OUT = pathlib.Path("/lab/out") / RUN; (OUT / "log").mkdir(parents=True, exist_ok=False)
CLIENTS = json.loads((H / ("planted.json" if RUN.startswith("planted") else "clients.json")).read_text())  # planted: programs whose behaviour is known
HOW = {"py": "/lab/env/py/bin/python3 {d}/prog.py {url}", "mjs": "node /lab/env/js/run/{id}/{v}/prog.mjs {url}", "bin": "{d}/prog {url}",
       "class": "java -cp {d}:/lab/env/java-lib/* Main {url}", "rb": "ruby -rbundler/setup {d}/prog.rb {url}", "php": "php {d}/prog.php {url}",
       "cs": "dotnet {d}/bin/app.dll {url}", "pl": "perl {d}/prog.pl {url}"}
ENV = {k: os.environ[k] for k in ("PATH", "HOME", "LANG")} | {"BUNDLE_GEMFILE": "/lab/env/rb/Gemfile", "BUNDLE_APP_CONFIG": "/lab/env/rb/.bundle", "DOTNET_ROOT": R + "/dotnet"}
SPEED = 2.0; HALF, WHOLE, LONG = 500, 1000, 1_000_000
T0 = time.monotonic(); now = lambda: time.monotonic() - T0
ev = open(OUT / "events.jsonl", "w", buffering=1)
def log(what, pair=None, **k): ev.write(json.dumps({"t": round(now(), 4), "e": what, **({"pair": pair} if pair else {}), **k}) + "\n")
sel = selectors.DefaultSelector()
pairs = [(c, k) for c in CLIENTS if (c in ONLY if ONLY else not CLIENTS[c].get("extra")) for k in KINDS if not (c == "bare" and VARIANT != "plain")]
PORT = {p: 20000 + i for i, p in enumerate(pairs)}; NAME = {v: "%s %s" % k for k, v in PORT.items()}
head = lambda n: b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: %d\r\n\r\n" % n
HELLO = b"hello from the server that answers\n"

def sockets():
    """The kernel's own table, as [local port, remote port, state, timer kind, timer seconds]."""
    for l in open("/proc/net/tcp").readlines()[1:] + open("/proc/net/tcp6").readlines()[1:]:  # Java opens sockets of the newer kind
        f = l.split(); kind, when = f[5].split(":")
        yield int(f[1].split(":")[1], 16), int(f[2].split(":")[1], 16), f[3], kind, int(when, 16) / 100

keep = []; filler = set(); drip = []
for (c, k), port in PORT.items():
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", port))
    s.listen(0 if k == "A" else 64); s.setblocking(False); keep.append(s)
    if k != "A": sel.register(s, selectors.EVENT_READ, ("accept", c, k))
if "A" in KINDS:  # fill the queue of every listener that never answers
    for (c, k), port in PORT.items():
        if k == "A":
            for _ in range(3):
                f = socket.socket(); f.setblocking(False); f.connect_ex(("127.0.0.1", port)); keep.append(f); filler.add(f.getsockname()[1])
    time.sleep(.5)
    full = {}
    for lp, rp, st, *_ in sockets():
        if lp in filler: full.setdefault(rp, []).append(st)
    bad = [NAME[p] for (c, k), p in PORT.items() if k == "A" and "02" not in full.get(p, [])]
    assert not bad, f"queue not full: {bad}"
    log("queues are full", n=len(full), states=sorted({s for v in full.values() for s in v}))
sysctl = lambda n: open("/proc/sys/net/ipv4/" + n).read().strip()
meta = {"run": RUN, "seconds": SECONDS, "kinds": KINDS, "variant": VARIANT, "pairs": len(pairs), "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kernel": os.uname().release,
        "net": {n: sysctl(n) for n in "tcp_syn_retries tcp_syn_linear_timeouts tcp_keepalive_time tcp_keepalive_intvl tcp_keepalive_probes tcp_retries2".split()}, "env": ENV, "commands": {}}

class Conn:
    n = 0
    def __init__(self, s, c, k):
        Conn.n += 1; self.s, self.c, self.k, self.id, self.buf, self.asked, self.sent = s, c, k, Conn.n, b"", False, 0
        s.setblocking(False); sel.register(s, selectors.EVENT_READ, ("conn", self)); log("taken", f"{c} {k}", conn=self.id, port=s.getpeername()[1])
    def send(self, b):
        try: self.s.sendall(b); self.sent += len(b); return True
        except OSError as e: self.over("reset", errno.errorcode.get(e.errno)); return False
    def over(self, how, why=None):
        log("client closed" if how == "fin" else "client reset", f"{self.c} {self.k}", conn=self.id, why=why, sent=self.sent)
        sel.unregister(self.s); self.s.close(); self.s = None
    def ready(self):
        try: d = self.s.recv(65536)
        except OSError as e: return self.over("reset", errno.errorcode.get(e.errno))
        if not d: return self.over("fin")
        if not self.buf: log("first byte", f"{self.c} {self.k}", conn=self.id)
        self.buf += d
        while b"\r\n\r\n" in self.buf and self.s:
            req, self.buf = self.buf.split(b"\r\n\r\n", 1)
            log("asked", f"{self.c} {self.k}", conn=self.id, request=req.decode("latin1"))
            k = self.k
            ok = self.send({"B": b"", "C": head(WHOLE), "D": head(WHOLE) + b"x" * HALF, "E": head(LONG), "O": head(len(HELLO)) + HELLO}[k]) if k != "B" else True
            if ok: log("silent from here" if k in "BCD" else "sent", f"{self.c} {k}", conn=self.id)
            if k == "O" and ok and "connection: close" in req.decode("latin1").lower():  # what a client asks for in its request, a correct server does
                log("server closes as asked", f"{self.c} {k}", conn=self.id); sel.unregister(self.s); self.s.close(); self.s = None
            if k == "E" and ok: drip.append([now() + SPEED, self])

procs = {}
def start(c, k):
    d = f"{B}/{c}/{VARIANT}"; spec = CLIENTS[c]; url = f"http://127.0.0.1:{PORT[c, k]}/"
    t = spec["run"] if "run" in spec else HOW[spec["ext"]]; t = t[VARIANT] if isinstance(t, dict) else t
    cmd = t.format(url=url, d=d, id=c, v=VARIANT).split(); meta["commands"][f"{c} {k}"] = cmd
    base = OUT / "log" / f"{c}.{k}"
    p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=open(f"{base}.out", "wb"), stderr=open(f"{base}.err", "wb"), env=ENV, cwd="/tmp", start_new_session=True)
    fd = os.pidfd_open(p.pid); procs[c, k] = p; sel.register(fd, selectors.EVENT_READ, ("exit", c, k, fd)); log("started", f"{c} {k}", pid=p.pid)

todo = list(pairs); nxt = 0.0; look = 0.0; tick = 0.0; seen = {}; deadline = None
A = {p: f"{c} {k}" for (c, k), p in PORT.items() if k == "A"}
def look_at_kernel(full):
    cur = {}; timers = {}
    for lp, rp, st, kind, when in sockets():
        if rp in NAME and lp not in filler:
            if rp in A: cur[rp, lp] = st
            if full and st == "01": timers.setdefault(NAME[rp], []).append([kind, when])
    for key in cur.keys() | seen.keys():
        if cur.get(key) != seen.get(key): log("socket", A[key[0]], port=key[1], state={"02": "SYN-SENT", None: "gone"}.get(cur.get(key), cur.get(key)))
    seen.clear(); seen.update(cur)
    if full: log("timers", timers=timers)
while True:
    t = now()
    if todo and t >= nxt: start(*todo.pop(0)); nxt = t + (.12 if len(ONLY) != 1 else 0)
    if not todo and deadline is None: deadline = now() + SECONDS; log("all started")
    if deadline and (t >= deadline or not any(p.returncode is None for p in procs.values())): break
    if t >= look:
        full = t >= tick; look_at_kernel(full); look = t + .1
        if full: tick = t + 60
    for d in [d for d in drip if d[0] <= t]:
        drip.remove(d)
        if d[1].s and d[1].send(b"."): d[0] += SPEED; drip.append(d)
    for key, _ in sel.select(.04 if todo else .1):
        w = key.data
        if w[0] == "accept":
            s, _a = key.fileobj.accept(); Conn(s, w[1], w[2])
        elif w[0] == "conn": w[1].ready()
        elif w[0] == "exit":
            p = procs[w[1], w[2]]; p.wait(); log("exit", f"{w[1]} {w[2]}", code=p.returncode); sel.unregister(w[3]); os.close(w[3])
look_at_kernel(True)
state = {}
for l in sockets():
    if l[1] in NAME and l[0] not in filler and l[2] in ("01", "02"): state[NAME[l[1]]] = {"01": "ESTABLISHED", "02": "SYN-SENT"}[l[2]]
for (c, k), p in procs.items():
    if p.returncode is None:
        rss = [l for l in open(f"/proc/{p.pid}/smaps_rollup") if l.startswith("Pss:")][0].split()[1]
        log("still waiting at the end", f"{c} {k}", socket=state.get(f"{c} {k}"), pss_kb=int(rss))
for p in procs.values():
    if p.returncode is None: os.killpg(p.pid, signal.SIGKILL); p.wait()
meta["ended"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); meta["watched"] = round(now(), 1)
(OUT / "meta.json").write_text(json.dumps(meta, indent=1)); print(f"{RUN}: {len(pairs)} pairs, {now():.0f} s")
