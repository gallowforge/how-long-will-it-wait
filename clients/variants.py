"""Which lines of a file in src/ belong to which program. A line without a mark belongs to all.

plain        the call as the documentation shows it, no timeout set
usual        the timeout setting its documentation shows first, 5 s
real         a limit on the whole call, 5 s
hard         a second try at that, for HttpURLConnection, whose first one failed on the drip
line         the line printed on the page, where it is not `real`: with what cancels it after the call
after        the printed line, and then the program goes on for 8 s
uncancelled  the earlier line without its cancel, and then the program goes on for 8 s"""
import re
MARK = re.compile(r"(plain|usual|real|hard|line|after)\|(.*)")
UNCANCELLED = ("urllib", "urllib3", "requests", "lwp", "http-tiny", "php-streams", "java-urlconnection", "apache-httpclient")
V = ("plain", "usual", "real", "hard", "line", "after", "uncancelled")
def has(text, mark): return re.search(rf"^{mark}\|", text, re.M) is not None
def exists(name, text, v): return name in UNCANCELLED if v == "uncancelled" else v not in ("hard", "line") or has(text, v)
def printed(text): return "line" if has(text, "line") else "real"
def program(text, v):
    take = {"after": ("after", printed(text)), "uncancelled": ("after", "hard" if has(text, "hard") else "real")}.get(v, (v,))
    return "\n".join(m[2] if (m := MARK.match(l)) else l for l in text.splitlines() if not (m := MARK.match(l)) or m[1] in take) + "\n"
