import sys
import urllib.request
real|import signal; signal.alarm(5)
plain|with urllib.request.urlopen(sys.argv[1]) as f:
usual|with urllib.request.urlopen(sys.argv[1], timeout=5) as f:
real|with urllib.request.urlopen(sys.argv[1]) as f:
plain|    print(f.read().decode())
usual|    print(f.read().decode())
real|    print(f.read().decode())
line|import signal
line|signal.alarm(5)
line|try:
line|    with urllib.request.urlopen(sys.argv[1]) as f:
line|        print(f.read().decode())
line|finally: signal.alarm(0)
after|import time; time.sleep(8); print("still alive")
