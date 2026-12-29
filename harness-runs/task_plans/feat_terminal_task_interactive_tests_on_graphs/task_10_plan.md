### Task 10 — Note what went wrong in the tests

**Goal:** Three things the session notes today reach the run's observations from the flow host, each once however many calls and sessions take part: a blocked test with its cause, a dev server that could not be checked, and three or more failed rounds.

**How observations are kept.** `host/observations.py` → `Observations.add_once(category, problem, evidence, cost)` adds nothing when the file or the run's record already holds the line `## <problem>`. The run's observations step commits them later. The session's own notes file goes on being read there (`host/observations_step.py`), for what the session notes while it makes the fixes. That step adds each note with `add_once` too, so a note under the same heading as an entry made here is not added again.

**Where this task stops.** Task 11 calls these functions.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_observations.py` (new)
- `devscene-flow-host/tests/test_test_observations_host.py` (new)

**Work:**

- [ ] `note_blocked(observations, repo_root, state_dir, branch, *, test, cause)`: `tooling-gap`, problem `UI test <N> was blocked`, the cause as evidence. A test blocked in two rounds with the same number is noted once. It adds nothing when a note of the session's already reports that test as blocked, by the rule below.
- [ ] `note_unchecked_server(observations)`: `tooling-gap`, problem `The dev server of the interactive tests could not be checked`, with the reason that the process table could not be read.
- [ ] `note_rounds(observations, failed)`: from three failed rounds on, `optimization`, problem `The interactive tests needed three or more QA rounds`, the heading the session uses today, with the number of failed rounds as evidence. It is called once, when the tests are over, so the number is final.
- [ ] The rule by which a note reports test `N` as blocked. A session that began the tests from today's instructions noted a blocked test under a heading of its own, which `add_once` cannot match. `note_blocked` therefore reads the task run's notes with `records/session_notes.py` → `read_session_notes(repo_root, state_dir, branch)`. The docstring states the rule, with its limit that a note which names test `N` and calls something else blocked counts too:
  - The word `blocked`, in any case, stands in the note's `problem` or `evidence`, and the note names test `N`.
  - A note names the tests whose numbers follow `test` or `tests`, in any case: one number, or several joined by commas, `and` or `&`. Nothing, a space, `_`, `-` or `#` may stand before a number, so `ui_test_3.md` names test 3. Numbers are compared whole.
  - When the `problem` names a test, only the tests it names count. Otherwise those the `evidence` names do.
  - Notes that cannot be read, a `RecordError` or an `OSError`, count as none, and the entry is added.
- [ ] The suite: each entry's four lines as literals, each called twice, and two failed rounds, which add nothing. For the session's notes: a free heading that names the test; a free heading without a number and the test in the evidence; a list of tests; and the cases that still add the entry, which are a heading about another test whose evidence names this one, test 13 for test 3, a note on this test without `blocked`, and a file that is not UTF-8.

**Verification:**

- Every category is one of `CATEGORIES`.
- The file name of the suite does not collide with `tests/test_observations.py` or `tests/test_terminal_observations.py`.
