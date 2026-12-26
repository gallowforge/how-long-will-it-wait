"""Clients whose behaviour is known, to measure the bench itself. planted.py KIND URL
idle3: 3 s between two bytes (and to connect); whole4: 4 s for the whole call; again: idle 3, asks twice; cut: idle 3, prints what it has and says nothing; never: waits; leaves: goes away at once with code 0."""
import socket, sys, time
how, url = sys.argv[1:]; h, p = url.split("/")[2].split(":"); t0 = time.monotonic()
if how == "leaves": sys.exit(0)
def call(idle, whole=None):
    left = lambda: idle if whole is None else max(.001, whole - (time.monotonic() - t0))
    s = socket.socket(); s.settimeout(left()); s.connect((h, int(p))); s.sendall(b"GET / HTTP/1.1\r\nHost: x\r\n\r\n"); b = b""; need = None
    try:
        while need is None or len(b) < need:
            s.settimeout(left()); d = s.recv(65536)
            if not d: break
            b += d
            if need is None and b"\r\n\r\n" in b: hd, b = b.split(b"\r\n\r\n", 1); need = int(hd.lower().split(b"content-length: ")[1].split(b"\r\n")[0])
    except TimeoutError:
        s.close()
        if how == "cut": print(b.decode(), end=""); sys.exit(0)
        raise
    print(b.decode())
if how == "again":
    try: call(3)
    except TimeoutError: call(3)
else: call(*{"idle3": (3,), "cut": (3,), "whole4": (3, 4), "never": (None,)}[how])
