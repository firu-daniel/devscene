### Task 5 — Let the completion check and its park serve a round's ledger

**Goal:** Make `check_completion` answer for either engine's ledger, and make the park of a failed check name the entry that stays open: `D` for a task run, `R5` for a round. A round's park also tells its operator to commit the correction before answering.

**What must not change.** With the defaults, the task run's check, its detail lines and its park's title and body are byte for byte what they are now. No existing case's expectation is edited.

**Where this task stops.** The function that runs the check is Task 8's, and the runner that passes the round's entry Task 9's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/completion_check.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_complete_park.py`
- `devscene-flow-host/src/devscene_flow_host/host/run_complete_templates/incomplete_park.md`
- `devscene-flow-host/src/devscene_flow_host/host/run_complete_templates/round_commit_step.md` (new)
- `devscene-flow-host/src/devscene_flow_host/host/call_failures.py`
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/tests/test_completion_check.py`
- `devscene-flow-host/tests/test_call_failures.py`

**Work:**

- [ ] **`completion_check.py`.** `check_completion(repo_root, state_dir, branch, *, engine: str = TASK_ENGINE)`. A new `TERMINAL_ENTRIES: Final` mapping gives each engine its last entry: `TASK_ENGINE` to `RUN_COMPLETE_ENTRY`, `USER_REVIEW_ENGINE` to `ROUND_COMPLETE_ENTRY`; the check leaves that entry out. The disagreements read `SEEDED_BY_PHASE[engine]`, in which `user_review` has no `parity` key: a flag that gates no entry gives `()` and never a `KeyError`. `completion_detail` renders an empty `entries` as `no entry`, so the line reads `- phases.parity: recorded false, live true — gates no entry`. `CHECKED_ENGINE` goes. The docstring states all of it.
- [ ] **The park.** `incomplete_park(node, detail, entry)`: in the template, the two spellings of `` `D` `` become `` `<entry>` ``, replaced in the same single pass as `<node>` and `<detail>`.
  - The blank line between the last disposition and `## Q1` becomes the token `<commit_step>`, replaced in that pass too: by nothing for `D`, which leaves the blank line as it is, and for `ROUND_COMPLETE_ENTRY` by a newline, the text of the new template `round_commit_step.md` and a newline.
  - That template is one line: *"Before you answer, commit each correction to the branch: in the run's working copy for a local run, or pushed to the branch for a GitHub job. While `devscene.config.json` is modified in the run's working copy and not committed, the next launch parks on the modified file and does not run the check."* A round needs it because every launch checks the working tree before any row runs; a task run has no such check. The module's docstring states this.
- [ ] **The way to it.** `function_failure_park(node, result, *, entry: str = RUN_COMPLETE_ENTRY)` passes `entry` to `incomplete_park` and uses it nowhere else. `run_single_row` gains the keyword `terminal_entry: str = RUN_COMPLETE_ENTRY` and hands it through `_act` to `function_failure_park`. Both docstrings name it.
- [ ] **Tests.** `test_completion_check.py`, over a planted round ledger with `engine="user_review"`: everything but `R5` resolved passes; `R5s` open is unresolved with its text, `R5` never listed; `phases.docs` differing gates `R5d`, `phases.qa` gates `RU` and `R4`; `phases.parity` differing fails the check with entries `()` and the literal line above. `test_call_failures.py`: with `entry="R5"` the body opens *"The completion check at `check` found the run not complete. Every entry but `R5` must be"* and says `` `R5` stays open``, and the text from *"- The entry is stale, for a reason you name."* to the `## Q1` heading equals a literal holding the commit paragraph above with one blank line on each side. A new case with the default entry asserts that the same stretch is the disposition, one blank line and the heading; the task run's existing expectations stay unedited. Each header names the round.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_completion_check.py` passes, and so does the same command with `tests/test_call_failures.py`.
- `git grep -n "CHECKED_ENGINE" -- devscene-flow-host` prints nothing.
