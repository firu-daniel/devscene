### Task 16 — Bring `devscene-flow-host/README.md` up to the review rows

**Goal:** The package README states the review rows as it states row `A`: the four-row task table, the generating node and its two routes, the absent-index rule, the flow-qualified park origin, the new checks, and the run log's new prefixes.

**Depends on:** Tasks 4–15, whose names this file cites: `HarnessConfig.default_branch`; `PARITY_REVIEW_ENTRIES`, `ARCHITECTURE_REVIEW_ENTRIES`; `commit_points.commit_review_file`; `call_failures.origin_node`; `entry_loop.ReviewGenerator`, `LoopRow.generator`, `GENERATE_NODE`, `COMMIT_REVIEW`, `FLIP_REVIEW_ENTRY`, `open_unit`; `LoopPromptBuilder`'s cut of the `generate` node's `promptSource`; `decide_loop_entry`'s generator rule; `LOOP_PASSED_LINE`, `LOOP_GENERATE_NEXT_STEP`; `entry_loop_document(…, generator=…)`; core-agreement checks 16 and 17; `loop_rows.PARITY_ROW`, `ARCHITECTURE_ROW`; `phases.PARITY_REVIEW_PHASE` (`[parity-drive] `), `ARCHITECTURE_REVIEW_PHASE` (`[arch-drive] `). Read each in the tree before writing about it; the code wins over this list.

**Story-wide constraint this task acts on.** A citation names a file and a symbol or heading, never a line number; a measured fact is not invented — the rows have not been walked on a real run.

### Targets

- `devscene-flow-host/README.md` → `## The layers` (the `host` row and the layer bullets), **The run driver.**, **The phase table.**, **Check 15.**, **The per-entry loop.**, **A function's result.**, **Check 10.**, **Checks 7 and 16 for a loop flow.**, **Check 11.**, `## The command line` → the `--log` row

**Work:**

- [ ] **The phase table.** / **Check 15.** / **The run driver.**: the task table's four rows and their entries; the hand-off after them is the ledger's next open entry, `Bg` on a run whose reviews resolved; the `--log` row names `[parity-drive] ` and `[arch-drive] `.
- [ ] **The per-entry loop.**: a row may carry a `ReviewGenerator`; its graph adds `generate` ahead of `pick`; `PASS` → `pass_flip` (`flip_review_entry`) → `close`; `FAIL` → `commit_review` → `review_push` → `pick`; `open_unit`'s absent-index rule; `decide_loop_entry`'s order with the generator (a resolved `*g` never re-dispatches the reviewer; `[-]` / `[-]` is done; `[-]` with an open `*f` is a `RecordError`); the reviewer's prompt cut from the core, `<default_branch>` from `HarnessConfig.default_branch`; an answered reviewer escalation delivered on the reviewer's re-dispatch and consumed when the review's commit or flip lands.
- [ ] **A function's result.** and the per-entry loop's park sentences: a loop row's park is raised by `<flow> <node>` and read back by `call_failures.origin_node` against its own graph; planning parks keep the bare node, setup parks `task_setup <node>`.
- [ ] **Check 10.** / **Checks 7 and 16 for a loop flow.** / **Check 11.**: the three loop flows; check 16's generator clause, check 10 on `generate` alone, and check 17 `generate-tokens`; `_FUNCTION_TABLES` for the two new flows. `## The layers`' `host` row and bullets name `host/loop_rows.py`'s three rows.

**Verification:**

- `git grep -n -e "task_parity_review" -e "task_architecture_review" -- devscene-flow-host/README.md` shows the phase table, the per-entry loop and the checks.
- No sentence in the file still says the task table has two rows or that a loop park is raised by the bare node id.

**Deviations from plan:**

- `## What it is` named "the run driver's two rows" (planning, implementation); not a listed target, but the second verification bullet reaches it, so it now names the three loop rows.
- **Records.** said `read_config` reads `stateDir`, `scriptsDir`, `phases` and `layers` "only"; `records/config.py` now also keeps `defaultBranch` as `HarnessConfig.default_branch`, so the sentence was corrected. Not a listed target.
- **Check 14.** listed `commit_entry` and `flip_row_entry` only; `tests/core_agreement.py` → check 14 also owes `landed_wrong` for `COMMIT_REVIEW` and `FLIP_REVIEW_ENTRY`, so both were added. Not a listed target.
- Heading **Checks 7 and 16 for a loop flow.** renamed **Checks 7, 16 and 17 for a loop flow.**, since it now states check 17. The old heading is cited only by this plan's `### Targets` and the story index's row 10, both point-in-time.
- **The per-entry loop.**'s "a later loop row adds three things" sentence gained the `tests/core_agreement.py` entries a new loop row needs (`CORE_FOR_FLOW`, `LOOP_FLOWS`, `_FUNCTION_TABLES`, and `PROMPT_SOURCE_DOCUMENTS` for a generator row), read off that module.
