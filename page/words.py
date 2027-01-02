"""The words of the page. Numbers come in through the braces; page/build.py fills them from the facts and counts the words."""
TITLE = "How long will it wait?"
SUB = "{n} HTTP clients, no timeout set, and a server that goes silent"
SERVERS = {"A": "never takes the connection", "B": "takes it, then says nothing", "C": "sends the headers, then nothing", "D": "sends half the answer, then nothing", "E": "sends one byte every 2 s, without end"}
GROUPS = ["clients were still waiting after {watch} when the server said nothing", "gave up on a server that says nothing, but not on one that drips", "gave up by themselves on silence and on a drip"]
VERSION = "Version 1.1, corrected: see CHANGES.md in the repository"
STATE = "Reference chart, not peer reviewed"
ABOUT = "Of {n} HTTP clients with no timeout set, {still} were still waiting after {watch} when the server said nothing."
ENDS = "ends the whole program, not only the call"
STUDY = ("A Timeout Is Not a Deadline", "https://doi.org/10.5281/zenodo.24447081", "doi:10.5281/zenodo.24447081")
STUDY_DATA = ("https://doi.org/10.5281/zenodo.24447083", "doi:10.5281/zenodo.24447083")
HERE = ("https://github.com/gallowforge/how-long-will-it-wait", "github.com/gallowforge/how-long-will-it-wait")
# each note: a heading and its text; *…* is set in italics, `…` as code, [doi] and [data] are the links to the study's code and data, [here] the link to the data and code
NOTES = [
    ("Credit", "Violetta Pidvolotska had already measured that most default calls do not end within 330 s on a dripping answer, and that a limit between bytes does not stop it (for “A Timeout Is Not a Deadline”, code: [doi], data: [data]). "
               "We read its repository, not the manuscript. This page adds {more} clients, a watch of {watch}, two more kinds of silence, and a tested line each. {differ}"),
    ("What to do", "Limit the whole call: use the line in the table with your own number, and cancel alarms and timers after the call, as shown. The {ends} lines with † fit a script, not a server. {usual} Honest slow answers are cut as well. "
                   "`alarm` needs Unix, `pcntl_alarm` is for command-line PHP, and Ruby’s `Timeout` can interrupt cleanup code; its documentation says it “cannot be relied on” for untrusted blocks. For httpx the line changes the program to the async client. HttpURLConnection: no gentle limit found; better use HttpClient. {java}"),
    ("How it was measured", "The call that each client’s documentation shows, in a minimal program; newest stable versions of 25 December 2026, Linux, loopback, no TLS. The server’s clock counts, from the start of the silence. "
                            "All pairs ran three times for 20 minutes (times are medians) and once for {watch} (“still waiting”, and wget’s times). Each line ran three times; after a good answer, every program lived on."),
    ("What it cannot show", "A list, not a sample: {still} of {n} is not a share of programs in use. “Still waiting” ends where our watch ended. The drip promised 1,000,000 bytes; a stream without a length was not tried. GET over HTTP/1.1, no proxy, no name lookup. "
                            "On loopback the kernel answers keep-alive probes; a vanished machine would not, and the {alive} of the {still} with TCP keep-alive on might then end the call (not tried)."),
    ("Who did what", "The author set the goals and the quality standard, directed and supervised the work through an agent harness, followed the runs and results throughout, and decided what was kept, changed or dropped. "
                     "Language-model agents (Claude Opus 5.6) wrote code, ran the experiments and drafted this page. Nobody checked every line by hand."),
    ("Run it again", "[here]: `./rebuild` makes this page from the recorded runs."),
]
LIMIT = 460
