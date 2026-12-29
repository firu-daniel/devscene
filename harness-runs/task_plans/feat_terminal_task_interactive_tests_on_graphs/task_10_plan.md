### Task 10 — Note what went wrong in the tests

**Goal:** Three things the session notes today reach the run's observations from the flow host, each once however many calls and sessions take part: a blocked test with its cause, a dev server that could not be checked, and three or more failed rounds.

**How observations are kept.** `host/observations.py` → `Observations.add_once(category, problem, evidence, cost)` adds nothing when the file or the run's record already holds the line `## <problem>`. The run's observations step commits them later. The session's own notes file goes on being read there (`host/observations_step.py`), for what the session notes while it makes the fixes.

**Where this task stops.** Task 11 calls these functions.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_observations.py` (new)
- `devscene-flow-host/tests/test_test_observations_host.py` (new)

**Work:**

- [ ] `note_blocked(observations, test, cause)`: `tooling-gap`, problem `UI test <N> was blocked`, the cause as evidence. A test blocked in two rounds with the same number is noted once.
- [ ] `note_unchecked_server(observations)`: `tooling-gap`, problem `The dev server of the interactive tests could not be checked`, with the reason that the process table could not be read.
- [ ] `note_rounds(observations, failed)`: from three failed rounds on, `optimization`, problem `The interactive tests needed three or more QA rounds`, the heading the session uses today, with the number of failed rounds as evidence. It is called once, when the tests are over, so the number is final.
- [ ] Look at how `add_once` treats an entry the session's notes file already brought under the same heading. A branch on which a session began the tests in today's way must not get the entry twice; where `add_once` alone does not prevent that, say so in the docstring and prevent it here.
- [ ] The suite: each entry's four lines as literals, each called twice, and two failed rounds, which add nothing.

**Verification:**

- Every category is one of `CATEGORIES`.
- The file name of the suite does not collide with `tests/test_observations.py` or `tests/test_terminal_observations.py`.
