import sys
import urllib3
real|import signal; signal.alarm(5)
plain|resp = urllib3.request("GET", sys.argv[1])
usual|resp = urllib3.request("GET", sys.argv[1], timeout=5)
real|resp = urllib3.request("GET", sys.argv[1])
line|import signal
line|signal.alarm(5)
line|try: resp = urllib3.request("GET", sys.argv[1])
line|finally: signal.alarm(0)
print(resp.data.decode())
after|import time; time.sleep(8); print("still alive")
