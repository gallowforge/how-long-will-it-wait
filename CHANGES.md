# Changes

## Version 1.1: corrections

The wording was corrected where it was wrong, said too much or left out a limit. No data, prediction, count or result changed.

- **The lines marked †** end the whole program. They fit a script, not a server.
- **Ruby's `Timeout`:** its documentation says it "cannot be relied on" for untrusted blocks.
- **httpx:** the tested line changes the program to the async client.
- **Limits:** 17 of 36 is not a share of programs in use. The calls were GET over HTTP/1.1, with no proxy and no name lookup. 10 of the 17 had TCP keep-alive switched on and might end the call if the machine itself vanished; that was not tried. Version 1.0 said "some clients would notice".
- **README:** the same, and that `./night` takes about 7 hours, not 8, and that 4 of the 34 program files have no `plain|` mark.
- **`PLAN.md`:** the times of the notes are given in UTC, like the run log. The stamped text, `PLAN-as-stamped.md`, is unchanged.

Version 1.0 stays at its tag, `v1.0`.
