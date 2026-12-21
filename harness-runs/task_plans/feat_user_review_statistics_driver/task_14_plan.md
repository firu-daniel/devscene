### Task 14 — Drive a round's statistics end to end, with stubbed agents

**Goal:** Show through the real engine loop what the branch promises for an uninterrupted round: the gates pass, the statistics land in one pushed commit with their entry ticked, and the drive hands off at the right entry whatever the writer does.

**Depends on:**

- Task 12, `tests/review_gates_drive_run.py` → `ReviewGatesRun`, `plant_round(…, docs_mark=…)`, writing `R5d`'s mark with `R5s`, `R5o`, `R5c` and `R5` open, and `gates_drive`, whose planted graph hash follows the tables.
- Task 13, after which `PHASE_TABLES["user_review"]` ends with `REVIEW_RUN_GATES_PHASE` (owning `RG`) and `REVIEW_STATISTICS_PHASE` (owning `R5s`, narrating `[roundstats-drive] `).
- Task 10, whose row dispatches `statistics-plan-writer` with the prompt `Update branch statistics. Branch: feat_x. Story index: <state>/story_plans/feat_x_story_plan.md. User reviews: all <state>/user_reviews/feat_x_review*.md. Output: <state>/branch_statistics/feat_x/statistics.md.`. It commits through `--artifact statistics-update --flip R5s --push`, subject `chore: Update branch statistics for feat_x`, and otherwise ticks `R5s` alone in `chore: Flow progress R5s for feat_x`. Its log lines are `host/statistics_step.py`'s: `D: no branch statistics: <cause>`, `D: the statistics writer failed: <reason>`, `D: the branch statistics were not committed: <cause>` and `D: branch statistics committed: <sha> <subject>`.

**Where this task stops.** It adds one support module and one suite, and changes no source. A fault it finds in an earlier task's code is reported, not worked around in the test. The interruptions are Task 15's, which imports this task's support module.

### Targets

- `devscene-flow-host/tests/review_statistics_drive_run.py` (new)
- `devscene-flow-host/tests/test_user_review_statistics_drive.py` (new)

**Work:**

- [ ] **The support module.** `review_statistics_drive_run.py` opens with *"The rule this module exists to enforce"*. It gives a `ReviewGatesRun` whose round carries the task run's committed `statistics.md` and the round's review file, planted with `docs_mark`. One drive passes the gates at once and scripts the statistics writer through `fake_planning_agent.py`, its file given through `writes`. The commit wrapper commits for real in the planted repository: `--artifact statistics-update` with the ledger's `--flip` tick, `ledger-flip` alone, exit `3` with nothing changed, or a planted refusal. Each call's arguments are recorded. Import from `review_gates_drive_run.py` and `fix_item_drive_run.py`; never edit them.
- [ ] **The promised drives:**
  - `R5d` `[-]`: one drive passes the gates, dispatches the writer once with the prompt above, and makes one commit holding exactly `statistics.md` and the ledger with `R5s` `[x]`, from a call carrying `--push`. It answers `(0, "consumed:\nnext: R5o\n", "")`.
  - `R5d` open: the drive answers `next: R5d`, with no writer session and no statistics commit. After `R5d` is ticked in a planted commit, the next drive writes and commits the statistics and answers `next: R5o`.
- [ ] **The failing writer.** Four cases: the writer returns `not_written`; every attempt's return fails its schema; it returns `written` and leaves the file as `HEAD` holds it; the statistics commit is refused. In each, the log holds the cause line, no commit holds `statistics.md`, `R5s` is ticked in its own `chore: Flow progress R5s for feat_x` commit, no question file exists, and the drive answers `next: R5o`.
- [ ] **After the commit.** A drive started with `R5s` `[x]` and no saved walk runs no writer, makes no commit, and answers `next: R5o`.
- [ ] **The header** states the rule and what it does not cover: a real launcher round, a real model session, the engine session's own ticks, which are instruction prose, and the interruptions, which are `tests/test_user_review_statistics_interruptions.py`'s.

**Verification:**

- `tests/test_user_review_statistics_drive.py` passes, every expected line, commit subject and file list a literal.
- The writer's session count in every case is read from the fake agent's call log.

**Deviations from plan:**

- **After the commit:** the plan says the drive "makes no commit". A run's first drive creates `state/improvement_observations/feat_x.md` and commits it as `chore: Log improvement observations for feat_x` (`host/observations.py` → *"present only once it has an entry or when this drive created the file"*), which is documented driver behaviour and not a fault. The case asserts that this is the drive's only commit, holding only that file, and that it makes no statistics or `R5s` call. The suite header says so.
- **Assumption:** the module plants the round again only when `docs_mark` is not `" "`. `FixItemRun.__init__` already planted it with `R5d` open, so planting it again with the same mark has nothing to commit and `git commit` refuses. This is reversible.
- **Assumption:** the module records each wrapper call by adding one recording wrapper in front of `ReviewGatesRun`'s, which it renames to `commit-gates.sh` and runs with `exec`. A refusal plants `fix_plan_drive_run.py`'s `refuse_at` file as `statistics-update`, because `gates_drive` passes no `refusing`. Neither earlier module was edited. This is reversible.
