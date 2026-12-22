### Task 14 — Describe the round's digest row in the flow host's README

**Goal:** Make `devscene-flow-host/README.md` state the round's clarification-digest row as it states the round's observations row, and that the engine session takes over at `R5`.

**Depends on:** the code it describes:

- Task 7: `ClarificationDigestFunctions`' keywords `entry` and `leave_clean`. With `leave_clean`, a failed write or commit leaves no digest modified or staged.
- Task 8: `host/review_digest_flow.py` → `REVIEW_DIGEST_FLOW`; `host/review_digest_run.py` → `run_review_digest_row`, `REWRITE_LINE`, `unfinished_digest_paths`.
- Task 9: `reopen_uncommitted_tick` covers `R5c`.
- Task 11: `host/phases.py` → `REVIEW_DIGEST_PHASE`, owning `R5c` (`records/ledger.py` → `REVIEW_DIGEST_ENTRY`), narrating `[rounddigest-drive] `, last in the `user_review` table, handed `EngineRequest.row_ran`.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] **A new paragraph, A user-review round's clarification digest.**, directly after the round observations paragraph and its bullets, in its form: the row, its flow, entry, prefix and runner, and that a task run's row is unchanged; **What it reuses.** (the task run's functions and `CLARIFICATION_DIGEST_FUNCTIONS`, no agent, the core the agreement checks hold it to); **What it does.** (a block per question of the branch that has none, earlier blocks untouched, one commit with `R5c` and the push, `R5c` alone with nothing to add or on a failure, only a refused tick parking); **What an interrupted drive left.** (the discarded `Call` at `commit` or `tick`, the reopened tick, the tree check's exemption with its accepted cost, and `leave_clean`); **Where the engine session takes over.** (at `R5`).
- [ ] **The observations paragraph's hand-off bullet.** After the observations the drive goes on to the round's clarification-digest row; the bullet no longer says it hands off at `R5c`.
- [ ] **The lists.** `## The layers`' `host` row and the `host` bullet that names each step's functions gain the new modules and names. **The phase table.** gains the row last in the `user_review` list, in the list of rows `_function_row_resolved` answers, and *"the round digest row by the same check over `R5c`"*. **Check 15.** gains `R5c` and the graph. **Check 11.** gains the graph beside `task_clarification_digest.graph.json`. The log's prefix list and the `--log` row gain `[rounddigest-drive] ` after `[roundobs-drive] `.
- [ ] **The fix row's bullet** on `reopen_uncommitted_tick` reads *"each `R3`, `RU`, `RG` or `R5c` tick"*.

**Verification:**

- `git grep -n -o "rounddigest-drive" -- devscene-flow-host/README.md` prints a match in the new paragraph, the phase table, the log's prefix list and the `--log` row.
- Every module, function and constant the new text names exists: grep each in `devscene-flow-host/src`.

**Deviations from plan:**

- Four more README statements the new row made false or incomplete were updated: the round-start paragraph's hand-off (it said every step after `RG` is the engine session's), its `check_tree` bullet, the rows `EngineRequest.row_ran` is handed to, and the digest file's bullet (`Dc`, now also `R5c`). The first and third also gained the statistics and observations rows, and the second the statistics file, which they lacked.
- The observations paragraph's hand-off bullet is titled **What runs next.**, since the engine session no longer takes over there.
