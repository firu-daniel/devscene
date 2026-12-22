### Task 14 — Drive a round's closing observations end to end, with stubbed agents

**Goal:** Show through whole `devscene-run-driver --engine user_review` drives, with every agent stubbed, that once a headless round's `R5s` is resolved the driver writes the round's closing observations under the round's label after its own sections, commits them with `R5o` ticked in one pushed commit and hands off at `R5c`; that every earlier block is left as it was; that only this round's units produce entries; that a repeated drive adds nothing; that a failed write or commit is logged with `R5o` still ticked; and that no committed observation holds a machine path.

**Depends on:**

- Task 13, which puts `user_review_improvement_observations` last in `PHASE_TABLES["user_review"]`, narrating `[roundobs-drive] `, resolved by `R5o` and a saved `Call`.
- Task 12: `review_gates_drive_run.py` → `ReviewGatesRun.plant_round(*fixes, number=…, test_fixes=…, gate_round=…, docs_mark=…, observations_mark=…)`, and `review_statistics_drive_run.py` → `ReviewStatisticsRun(tmp_path, monkeypatch, *, docs_mark="-", observations_mark="x")` with `tick(*entries)` and `statistics_drive(…)`.
- Task 11's runner: its narration `REWRITE_LINE`; `host/observations_step.py`'s `NOT_WRITTEN_LINE` (`D: closing observations not written: {cause}`), `NOT_COMMITTED_LINE` (`D: the improvement observations were not committed: {cause}`) and `OBSERVATIONS_COMMITTED_LINE` (`D: improvement observations committed: {sha} {subject}`), each under `[roundobs-drive] `.
- Task 9's conditions and label: `# User-review fix round <n>`, then ` — ` and the fix-plan titles joined by `; `; problems `A unit needed three or more review rounds`, `A phase or reviewer changed nothing`, `A unit's commit changed only its index`, `A unit was closed without a fix`.
- The commit subjects of `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact`: `chore: Log improvement observations for <branch>`, `chore: Flow progress R5o for <branch>`.

**Where this task stops.** Stops, pauses, kills, budgets and lost drives are Task 15's, which imports this task's harness and never edits it. What each condition counts in every case is Task 9's unit suite; this suite shows the drive carries them.

### Targets

- `devscene-flow-host/tests/review_observations_drive_run.py` (new)
- `devscene-flow-host/tests/test_user_review_observations_drive.py` (new)

**Work:**

- [ ] **The harness.** `ReviewObservationsRun` is `ReviewStatisticsRun` with `observations_mark=" "`, an active round 2 and, committed before it in this order: the task run's observations file — a `# Run driver — <time>` section, the `# Task run (Phase D)` label and an engine entry beneath it headed `## A unit was closed without a fix` — and its `Test fix 1` unit commit recording a disposition; round 1, planted by `plant_round(number=1)`, with a `fix: User review finding 1 — …` commit recording a disposition, three Must Fix review files in the fixes' `item_1/` folder, and the block `# User-review fix round 1 — <title>` with an entry headed `## A unit needed three or more review rounds`. Round 2 is planted with `RG` and `R5s` ticked as planted commits (`tick`), unless a case asks for `R5s` open. `plant_condition(...)` commits one of round 2's conditions — a fix with three Must Fix review files in the same `item_1/` folder, a disposition or index-only `User review finding 1` commit — and `observations_drive(...)` runs one drive and returns its answer, wrapper calls, log lines, ledger marks and every committed version of the observations file. The module opens with its rule, as `review_statistics_drive_run.py` does.
- [ ] **The hand-off and the layout.** A drive with `R5s` `[x]` and one round-2 condition: one `--artifact observations --flip R5o --push` call, one `chore: Log improvement observations for feat_x` commit holding the file and the ledger with `R5o` `[x]`, the answer `consumed:` / `next: R5c`, and in the committed file the planted text as a byte-identical prefix, then this drive's `# Run driver — ` section, then `# User-review fix round 2 — <title>` and that condition's entry, last. With `R5s` open and `docs_mark="-"`, one drive writes the statistics, then the observations, and hands off at `R5c`.
- [ ] **Only this round, and once.** With no round-2 condition planted, the round block holds no entry, though the task run's and round 1's planted conditions are in the history and the folder; with one, the entry's evidence names round 2's unit only. A second drive with the same history makes no observations commit holding a second copy of any round-2 heading.
- [ ] **Failures go on.** A refused observations commit, the wrapper's first `--artifact observations` call exiting 1, narrates `NOT_COMMITTED_LINE`, makes the `chore: Flow progress R5o for feat_x` commit, leaves no committed version holding the round label and hands off at `R5c`. A write that fails — the observations directory left unwritable, as `tests/test_observations_drive.py` leaves it for a task run — is logged on an `observations: ` line, `R5o` is still ticked in a commit and the drive hands off at `R5c`.
- [ ] **No machine path.** One fix-plan title names the run copy's absolute path. No committed version of the observations file holds the run copy's root, the main checkout's root or the planted home directory, as `observed_run.py` → `assert_no_machine_path` checks. The header states the rule and leaves out: a real launcher, a real model session, and the engine session's own `R5c` and `R5` ticks, which are prose.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_observations_drive.py` passes, every expected answer, line, subject and file text a literal.
- No case reads an expected value from the code under test.

**Deviations from plan:**

- The harness creates a local `main` at the branch's first commit. `records/unit_commits.py` → `read_branch_commits` reads `origin/main..HEAD` or `main..HEAD`, and `FixPlanRun`'s repository has neither. Without `main`, each of round 2's conditions is one `NOT_DERIVED_LINE` and no entry.
- `ReviewObservationsRun` skips the two round plantings its parents make in their constructors (`FixItemRun.__init__` and `ReviewStatisticsRun.__init__` both call `plant_round`). That way the task run's observations file and its `Test fix 1` commit land before round 1, in the order the plan gives.
- **Assumption:** the planted home directory is `tmp_path/home`, set as `HOME` through `monkeypatch`, because `FixPlanRun` plants none. This is reversible: it is test-only.
- Every drive's section holds `## Agent sessions of this drive`, because the setup row's screening session runs on every drive. The cases assert that heading alone and not the session row, whose duration varies.
- "one `--artifact observations --flip R5o --push` call": the drive also makes `Observations.finish`'s `--artifact observations --push` call at its end. That call finds nothing to commit after a landed closing commit. The hand-off case asserts both calls in order, and one `chore: Log improvement observations for feat_x` commit.
- `Commit.files` is in path order, so the closing commit's files are asserted as `(LEDGER, OBSERVATIONS)`.
- The round's label ends `Centre the button.`, with the period. The planted index writes `Centre the button. _(layer: app)_`, and `records/readiness.py` keeps the text before the tag.
- On the write failure, the line is `[run-drive] observations: cannot write '<rel>': …` (the drive's own narration). `R5o` is ticked by the closing `chore: Log improvement observations for feat_x` commit, which holds only the ledger, since the file is as `HEAD` holds it. No separate `R5o` tick is made.
