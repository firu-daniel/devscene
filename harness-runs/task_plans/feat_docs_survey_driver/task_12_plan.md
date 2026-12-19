### Task 12 — Test the docs survey through whole drives

**Goal:** Add one suite that drives `run_engine` from the Run gates row through the docs-survey row to the statistics row, with real git commits, and holds the behaviour this branch promises.

**Depends on:** Task 11, which puts `DOCS_SURVEY_PHASE` in `host/phases.py` and hands off at `Dd` when the row leaves it open. Log lines come from Tasks 8 and 9: `docs phase: no product-code changes — skipped`, `D: docs target list committed: …`, `D: the docs target list was not committed: …`, `D: the docs survey failed: …`.

### Targets

- `devscene-flow-host/tests/test_docs_survey_drive.py` (new)

**Work:**

- [ ] Build the fixture in the manner of `devscene-flow-host/tests/test_statistics_drive.py`: the real graphs and plugin, the table `(RUN_GATES_PHASE, DOCS_SURVEY_PHASE, STATISTICS_PHASE)`, `fake_launcher`, `fake_planning_agent` returning scripted `docs-writer` and `statistics-plan-writer` answers, and a commit wrapper stub that really commits, here also the kind `docs-targets` with an optional `--flip Dd`. Plant a local `main` branch as the base, `phases.docs` true and `docs.root` `docs`.
- [ ] The drives that end well:
  - a product change and two targets: one `docs-writer` session, one list commit, hand-off at `Dd` with `Dd` open, no statistics;
  - a survey that finds nothing: the list commit holds the reason and the `Dd` tick, and the same drive goes on to the statistics;
  - only listed paths changed: the same, with no `docs-writer` session;
  - listed paths and one path not on the list: surveyed.
- [ ] The failures: a survey whose every return is refused, and a list commit the wrapper refuses. Each logs its cause, ticks `Dd` in a commit of its own, raises no question and goes on to the statistics. After the refused commit the list is neither on disk nor in `git status --porcelain`.
- [ ] The resumes:
  - a second drive after the list was committed starts no session, makes no commit and hands off at `Dd`;
  - a drive stopped between the write and the commit (the fake agent writes `STOP`), and a list left on disk with no saved walk, each end after the next drive with one `docs-writer` session at most and exactly one `## Survey — task` line in the committed list;
  - the same stop with the list then deleted, as when a job ends, surveys again and commits one section.
- [ ] With `Dd` `[-]` and `phases.docs` false: no `docs-writer` session and no list, and the drive goes on to the statistics. With `Dd` `[ ]` and `phases.docs` false: no `docs-writer` session, no list and no commit of `Dd`, and the drive hands off at `Dd` with `Dd` still open. With `phases.docs` then set to true, the next drive surveys.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_drive.py` passes.
- Every expected list, subject and log line is a literal written from the rules, never the output of the code under test.
