### Task 9 — Carry the planted task run on to the reviews

**Goal:** The shared planted task run can review an implemented branch on both routes, and the suites on planning and implementation hold again now that a typed run goes on to `C2f`.

**Depends on:** Task 8. A typed run ends in `action: done` once `C2f` is resolved, and hands out the architecture reviewer at node `generate` right after `A`. Task 1's `--leave-out` is taken by `--unit review_item` and `--unit review_plan_file`. Task 5 has already reworded three causes of `host/terminal_loop.py` and their literals in `test_terminal_implementation_users_changes.py`; those literals stay as Task 5 left them.

### Targets

- `devscene-flow-host/tests/task_planning_run.py`
- `devscene-flow-host/tests/terminal_docs_run.py`
- `devscene-flow-host/tests/test_terminal_task_agreement.py`, `devscene-flow-host/tests/test_terminal_task_interruptions.py`, `devscene-flow-host/tests/test_terminal_task_users_changes.py`
- `devscene-flow-host/tests/test_terminal_implementation_agreement.py`, `devscene-flow-host/tests/test_terminal_implementation_interruptions.py`, `devscene-flow-host/tests/test_terminal_implementation_users_changes.py`

**Work:**

- [ ] `task_planning_run.py`, the stub commit wrapper answers the two review units through the real library: index kind, stage set, `--extra`, `--flip`, `--leave-out`, `--require-work`, subject, body record and return block. `kill_at_commit` takes a finding, by its review and number, and a review's own commit, each before the tick, after it, or after the commit landed.
- [ ] The same module: scripted answers for each reviewer and the meta-reviewer (clean, with findings, with questions, failing its check), whose index and finding files are in the form `records/readiness.py` reads; and `commit_implementation`, which plants a committed plan whose tasks are all `[x]` with the ledger's `A` ticked, so a review case need not play the implementation.
- [ ] The mark whose tick ends a headless drive is the caller's choice, `A` or `C2f`, `A` by default.
- [ ] `terminal_docs_run.py`: `drive_session` can end the session where a given node is handed out, before that agent starts, and answers that `dispatch`.
- [ ] The six suites end their typed runs where the architecture reviewer goes out, so each stays about its own phase. Their docstrings say so.

**Verification:**

- The six suites pass, each with the cases it had. Their diff touches the end of a run alone: the last action, and the entry it named.
- A review case of each kind runs once on both routes here, as a check of the planted run itself.

**Deviations from plan:**

- One file outside the targets is new: `devscene-flow-host/tests/test_task_planning_run.py`. It holds the review cases of the second verification bullet, because `.claude/context/conventions.md` → `## The testing bar` wants a probe that proves a check kept as a committed test, and the six suites had to keep the cases they had.
- The question case of that file compares the two routes without the run reports record. A headless drive does not record the return of a branch or skeptic reviewer that asks questions: the loop re-routes the result, so `host/node_sessions.py` → `NodeSessions._pair`, which compares results, finds no usage, and the log says `no usage record for generate (total-run timeout)`. That return's `corpus_staleness` is lost, and the commit of the record at the park is missing. A typed run records it. The module's docstring says such a return is recorded. The story lets a headless run change in one other way only, so this is left as it is; Task 10's `corpus_staleness` and question cases meet it.
- **Assumption:** the drive's end mark and the node a session ends at are plain parameters, `drive(until=…)` and `drive_session(until=…)`, and `kill_at_commit` names a review by the index kind `unit-commit-lib.sh` gives it, such as `arch_review`. Reversible: names in test support alone.
