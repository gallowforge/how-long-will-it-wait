import sys
import requests
real|import signal; signal.alarm(5)
plain|r = requests.get(sys.argv[1])
usual|r = requests.get(sys.argv[1], timeout=5)
real|r = requests.get(sys.argv[1])
line|import signal
line|signal.alarm(5)
line|try: r = requests.get(sys.argv[1])
line|finally: signal.alarm(0)
print(r.text)
after|import time; time.sleep(8); print("still alive")
