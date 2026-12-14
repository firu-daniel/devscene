### Task 8 — Make `Observations` a file written at once and kept across a killed drive

**Goal:** Turn `host/observations.py` from a buffer flushed once into the owner of the branch's observations file: created on request, rewritten on every change, committed on request, and complete after a kill.

**Depends on:** Task 7, `host/machine_paths.py`: `machine_needles(worktree=…, main_repo=…, home=…, log=…)`, `rewrite_machine_paths(text, needles)`, which leaves no needle behind, and `scrub_absolute_paths(text)`, for the driver's own text only.

**Why a record outside the run copy.** The stall watchdog kills a hung drive and resets the run copy to its last commit (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_run_reset_var`). That discards an uncommitted change to a tracked file. So the uncommitted text is also kept beside the run log.

**Where this task stops.** Task 9 calls `bind`, `start` and `finish` from a drive. Until then `flush` keeps its signature and works as `bind` then `finish`, so `commands/run_driver.py` is not edited here.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/observations.py`
- `devscene-flow-host/tests/test_observations.py`
- `devscene-flow-host/tests/test_run_driver_control.py`

**Work:**

- [ ] **The target and the creation.** `ObservationsTarget` is a frozen dataclass: `repo_root`, `main_repo`, `state_dir`, `branch`, `wrapper`, `record` (the path of the record), `home`, `now`, `log`. `bind(target)` does no I/O. `start()` creates the file when it is missing, holding `# Run driver — <now, UTC>` and the closing label `# Task run (Phase D)`. On an unbound object `start()` and `finish()` do nothing and entries stay in memory, since many suites build a bare `Observations()`.
- [ ] **Entries.** `add(category, problem, evidence, cost)` keeps its signature and checks. `put(key, category, problem, evidence, cost)` adds this drive's entry for `key`, or replaces it in place. `add_once(category, problem, evidence, cost) -> bool` adds nothing and returns `False` when the file already has the line `## <problem>`. Once started, each writes the file before it returns, in one synchronous step, so reviewers running at the same time on the event loop lose nothing.
- [ ] **The file's shape.** What the file held before this drive, less a trailing closing label; then this drive's section, headed `# Run driver — <now>` and present only once it has an entry; then the label. A drive that created the file adds no second heading. The whole text passes through `rewrite_machine_paths`, and this drive's entries through `scrub_absolute_paths` first. The write is atomic, mode `0o644`. A failed write is one `observations: ` log line, never an exception, and the next change tries again. The real command writes the new heading from this task on, so in `test_run_driver_control.py` → `test_an_infrastructure_failure_is_re_dispatched_alone_and_observed` the assertion on `# Script-driven planning — ` becomes one on `# Run driver — `; nothing else in that file changes here.
- [ ] **The record.** A JSON object `{"text": …}` with every entry not yet committed, written atomically before the file. `start()` reads it: text the file lacks is put back, and text the file holds is left alone, so either way it appears once. An unreadable record is logged and ignored.
- [ ] **The commit.** `async commit(flip: str | None = None) -> CommitResult` calls `commit_artifact_retrying(wrapper, repo_root, "observations", flip=flip, push=True)` and lets `CommitPointError` out. After a landed commit, or the wrapper's nothing-to-commit, it removes the record, or keeps in it only what was added meanwhile. Later entries of the same drive follow under the same heading. `async finish()` writes what is unwritten and commits once started, or when it holds an entry. On failure it logs the cause, and when git tracks the file puts back the committed text (`records/git_tracked.py` → `committed_text`), because `refresh-branch.sh` refuses a dirty tracked file. The record keeps the entries, so the next drive commits them. It never raises.

**Verification:** `tests/test_run_driver_control.py` passes, and `git grep -n "# Script-driven planning — " -- devscene-flow-host/src devscene-flow-host/tests` prints nothing. `tests/test_observations.py` passes, its module docstring restating the rule, with cases for:

- the file existing after `start()` and before any entry, and an entry on disk right after `add` returns;
- two entries added from concurrent tasks, both present;
- an object dropped without `finish()`, then a second one bound to the same record: the entry is there once, with the file untouched, reset to its committed text, or removed;
- a drive with no entry adding no heading, and the label appearing once, at the end;
- a failed write and a refused commit: one log line each, no exception, the tracked file back at its committed text and the entry committed by the next object;
- an entry added after `commit(flip="Do")` reaching the file through `finish()`, with the earlier ones not repeated.

**Deviations from plan:**

- **Assumption:** an entry passes through `rewrite_machine_paths`, then `scrub_absolute_paths`, and only then does the whole text pass through the rewrite. Scrubbing first would turn `<worktree>/src/a.py` into `a.py (machine path)`. Reversible: one line, `Observations._rendered`.
- **Assumption:** a recorded entry counts as held only when the file's section of the same drive heading has it, so an identical entry of an earlier drive does not hide a lost one. Reversible: one function, `_with_recovered`.
- **Assumption:** `commit()` on an unbound object raises `CommitPointError`; the plan names only `start()` and `finish()`. Reversible: one line.
- **Assumption:** `flush` has no record path in its signature, so it binds a record in a temporary directory that ends with the call. Task 9 removes `flush`. Until then a refused commit in a real drive loses its entries when the file is tracked, as it did before.
