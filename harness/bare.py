"""No HTTP client at all: a socket that connects, asks and reads. What ends it here is the kernel."""
import socket, sys
h, p = sys.argv[1].split("/")[2].split(":")
s = socket.socket(); s.connect((h, int(p)))
s.sendall(b"GET / HTTP/1.1\r\nHost: x\r\n\r\n")
buf = b""
while b"\r\n\r\n" not in buf:
    d = s.recv(65536)
    if not d: sys.exit(3)
    buf += d
head, body = buf.split(b"\r\n\r\n", 1)
n = int([l for l in head.split(b"\r\n") if l.lower().startswith(b"content-length")][0].split(b":")[1])
while len(body) < n:
    d = s.recv(65536)
    if not d: sys.exit(4)
    body += d
print(body.decode())
