### Task 14 — Describe the digest row in the flow host's README

**Goal:** Bring `devscene-flow-host/README.md` up to the ten-row table and the digest the driver now writes.

**Depends on:**

- Task 7: `read_question_files`, `QuestionFile` and `committed_bytes`.
- Task 8: `scrub_absolute_paths`' `roots`.
- Tasks 9, 10 and 11: `host/clarification_digest.py`, `host/digest_templates/`, `host/atomic_file.py`, `host/clarification_digest_step.py`, `host/clarification_digest_run.py`, and the refusing executor in `host/single_row.py`.
- Task 12: `CLARIFICATION_DIGEST_PHASE`, the flow `task_clarification_digest`, owning `Dc`, narrating `[digest-drive] `.

Read those modules' docstrings before writing; the README states nothing they do not.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **The phase table.** Add the row after the observations row, with its resolved check, which is the observations row's. The hand-off after a `pass` is now `D`, once the statistics, observations and digest rows have run in the same drive; `Dd` first when the docs entry is open.
- [ ] **What the driver writes.** Add a bullet for the digest, `<stateDir>/clarification_digests/<branch>.md`: one block per question file, both files quoted whole with this machine's paths rewritten, existing blocks left as they are, committed with `Dc` ticked. A branch that never parked gets no file.
- [ ] **The module lists.** The `## The layers` rows and the `host` and `records` bullets gain the new modules and names, one clause each. Say there that a failed write or a refused commit of the digest is logged and ticked, and that only a refused tick parks. Where the text says two rows run through `run_single_row` and share `entry_ticks.py`, it now says three.
- [ ] **The checks and the log.** Checks 11, 14 and 15 name the new graph, `CLARIFICATION_DIGEST_FUNCTIONS`, `tick_clarification_digest` and `Dc`. The run-log bullet and the `--log` row gain `[digest-drive] `.

**Verification:**

- Every line that lists `[obs-drive] ` also lists `[digest-drive] `: compare `grep -n "obs-drive" devscene-flow-host/README.md` with `grep -n "digest-drive" devscene-flow-host/README.md`.
- `git grep -n "hand-off is therefore .Dc" -- devscene-flow-host` prints nothing.
