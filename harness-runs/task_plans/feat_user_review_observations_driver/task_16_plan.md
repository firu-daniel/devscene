### Task 16 — Describe the round's observations row in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` say what the round's observations row is, what it writes and where, what it reuses, what an interrupted drive leaves, and where the engine session takes over.

**Depends on:**

- Task 7: `records/unit_commits.py` → `commits_from`, `round_unit_commits`, `USER_REVIEW_FINDING_LABEL`; `records/review_rounds.py` → `round_review_path`.
- Task 8: `host/observations.py` → `ROUND_LABEL_PREFIX`, `Observations.add_closing`, `DROPPED_LINE`, and `finish` leaving an uncommitted round block out of its commit.
- Task 9: `host/round_closing_observations.py` → `round_closing_label`, `round_closing_entries`.
- Task 10: `ObservationsFunctions(…, entry=…, review_round=…)`.
- Task 11: `host/review_observations_flow.py` → `REVIEW_OBSERVATIONS_FLOW`; `host/review_observations_run.py` → `run_review_observations_row`, `REWRITE_LINE`, `NO_ROUND`; `host/single_row.py` → `uncommitted_call`.
- Task 13: `host/phases.py` → `REVIEW_OBSERVATIONS_PHASE`, last in the `user_review` table, owning `R5o`, narrating `[roundobs-drive] `; its `CORE_FOR_FLOW` and `_FUNCTION_TABLES` rows in `tests/core_agreement.py`.

**Where this task stops.** The watcher, config and decision documents are Tasks 17 to 19.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **`## The layers`.** The `host` row's module list and the `host` bullet under it gain `host/round_closing_observations.py`, `host/review_observations_flow.py` and `host/review_observations_run.py`, each in the form of its round-statistics neighbour; the `records` list gains `round_review_path`, `commits_from` and `round_unit_commits` where it names `records/unit_commits.py` and `records/review_rounds.py`.
- [ ] **A new paragraph, `**A user-review round's improvement observations.**`**, directly after **A user-review round's branch statistics.**, in its bullet form. **What it reuses**: `ObservationsFunctions` and `OBSERVATIONS_FUNCTIONS` over `R5o` and the round, the task graph's three functions. **What it does**: a script derives the round's four counted conditions over the round's units alone — the round's commits, from the one changing the round's review file, and the review files those commits first added — and writes them under `# User-review fix round <n>`, with ` — ` and the fix plan's titles where it has any, after the drive's section; one commit lands them with `R5o` ticked; a failed write or commit is logged and `R5o` ticked alone; `write` goes out whatever the time left only when no row ran before it in the drive. **What an interrupted drive left**: the drive-end commit, the record and the next drive's `start` never carry an uncommitted round block, and a saved `Call` at `commit` while `R5o` is open in `HEAD` starts again at `write` (`REWRITE_LINE`). **Where the engine session takes over**: at `R5c`.
- [ ] **The statistics paragraph's hand-off.** Where **A user-review round's branch statistics.** says the drive hands off at `R5o` after the statistics, it now goes on to the observations row.
- [ ] **The tables and lists.** **The phase table.** gains `REVIEW_OBSERVATIONS_PHASE` after `REVIEW_STATISTICS_PHASE`; **Check 15.** and **Check 11.** name the graph where they name the round statistics graph; the observations-file bullet says the round's closing block is left out of the drive-end commit; the log-prefix list and the `--log` row gain `[roundobs-drive] ` for the round's observations row after `[roundstats-drive] `.

**Verification:**

- `git grep -n "roundobs-drive" -- devscene-flow-host/README.md` prints the log list and the `--log` row.
- `git grep -n "REVIEW_OBSERVATIONS_PHASE\|user_review_improvement_observations" -- devscene-flow-host/README.md` prints the new paragraph, the phase table, check 11 and check 15.
- Every module, constant and function the README names exists under that name: `git grep -n -e "def round_closing_entries" -e "def run_review_observations_row" -e "def uncommitted_call" -e "def commits_from" -- devscene-flow-host/src` prints one line each.
  - **Deviations from plan:** The `host` bullet under **The run driver.** names no round-statistics module, so the three new modules follow the form of their neighbours there, `host/closing_observations.py`, `host/observations_step.py` and `host/observations_run.py`, placed directly after `host/observations_run.py`. The `host` row also gains `uncommitted_call` (`host/single_row.py`) and `ROUND_LABEL_PREFIX` / `DROPPED_LINE` (`host/observations.py`), and the `records` bullet under **The run driver.** gains `commits_from`, `round_unit_commits` and `round_review_path` beside `read_unit_commits`, because the new paragraph names them all.
