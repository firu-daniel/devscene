### Task 13 — Bring `devscene-flow-host/README.md` up to the Phase A row

**Goal:** The package README describes the host as it now is: the task engine's table has two rows, a loop row owns a ledger entry and closes it, an answered escalation reaches the unit's implementer, and every commit — not only a resumed one — passes `--require-work` unless the drive saw every layer close without work.

**Depends on:** Tasks 7, 8, 9, 10, 11 and 12, whose behaviour this task documents and does not change:
- Task 11 — `tests/core_agreement.py`: `CORE_FOR_FLOW["task_implementation"]` is `plugin/instructions/unit_loop_core.md`; for a flow in `LOOP_FLOWS`, check 7 reads the `iteration` cap from that core's `### Per-unit review step`, and check 16 `loop-dispatch` replaces check 10 (every dispatch node's agent is `layer-implementer` or `layer-reviewer`, with no `promptSource`); check 14 owes `landed_wrong` on `commit_entry` and `flip_row_entry`.
- Task 7 — `LoopRow.ledger_entry`; `EntryLoopFunctions`' `flip_row_entry` ticks it in a `ledger-flip` commit (always committing, so a tick a crashed call left uncommitted lands); `decide_loop_entry` answers `LoopDone` only when the index is all `[x]` and the row's entry is resolved.
- Task 8 — `entry_loop_document(…, closes_row=True)` adds `close` and `close_push` after `pick`'s `done`; the shipped `task_implementation.graph.json` is held to it.
- Task 9 — `host/loop_answers.py` → `UnitAnswers`: an answered park raised by a dispatch node of the loop graph and naming a unit is rendered from `host/loop_templates/answered_escalation.md` onto that unit's next iteration-0 implementer prompt, on a trailing `context_notes:`, between the untrusted-data markers; delivered indices are `LoopOutcome.consumed`.
- Task 10 — `host/loop_rows.py` (`IMPLEMENTATION_FLOW`, `TASK_ROW`, `LOOP_ROWS`); `run_engine` resolves each row by its flow's check and runs a loop row through `_run_loop_row`.
- Task 12 — `PHASE_TABLES["task"] == (PLANNING_PHASE, IMPLEMENTATION_PHASE)`, the latter owning `A`, narrating `[impl-drive] `.

### Targets

- `devscene-flow-host/README.md`

**Work:**

- [ ] The opening paragraph and `## The layers` → the `host` row's symbol list: add the new public names (`FLIP_ROW_ENTRY`, `UnitAnswers`, `escalation_unit`, `IMPLEMENTATION_FLOW`, `TASK_ROW`, `LOOP_ROWS`, `IMPLEMENTATION_PHASE`) beside their modules, and say the run driver's rows are the planning row and the implementation row.
- [ ] **The phase table.**: the `task` engine has two rows, `PLANNING_PHASE` then `IMPLEMENTATION_PHASE` (flow `task_implementation`, owning `A`, narrating `[impl-drive] `); a row is resolved by its own flow's check — `planning_resolved` or `loop_resolved` — and the drive hands off the next open entry after `A`.
- [ ] **The per-entry loop.**: replace *"so a tick never lands without its work even when a resumed `commit` runs in a tree that lost it"* with wording that says every commit passes `--require-work` unless the drive saw every layer close without work; add the row-closing variant (`close` → `close_push`), the ledger-aware `LoopDone`, and the answered-escalation delivery; replace the closing *"Still open: delivering an answered escalation's text to the unit's implementer."* and the sentence that says a phase's item still has to add its graph, row and adapter — they now exist for row `A` — with what a later loop row adds: its graph, its `LOOP_ROWS` entry and its `PHASE_TABLES` row.
- [ ] **Check 15.** and any paragraph listing the agreement checks: name the loop-flow branch of check 7 and check 16 `loop-dispatch` from `tests/core_agreement.py` (Task 11).

**Verification:**

- `grep -n "Still open: delivering\|a resumed \`commit\`" devscene-flow-host/README.md` prints nothing.
- Every symbol and path the new text names resolves: `git grep -n` finds each in `devscene-flow-host/src` or `devscene-flow-host/tests`.

**Deviations from plan:**
- Beyond the four Work items, five more README passages were brought up to the Phase A row, because the old text would otherwise be incomplete. (1) **Check 11.** now binds `task_implementation.graph.json` to `host/entry_loop.py` → `FUNCTIONS`. (2) **Check 14.** now lists `commit_ledger`, `commit_entry` and `flip_row_entry` as owing `landed_wrong`, as `tests/core_agreement.py`'s docstring states. (3) The `--log` row now names `[impl-drive] `. (4) The exit-`0` row's `consumed:` sources now include a delivered answered escalation. (5) **The run driver.** paragraph now names the implementation row, and its `host` module bullet now names `host/loop_rows.py` and `host/loop_answers.py`.
- The plan's second Verification bullet was met by reading, with no single per-symbol `git grep` loop: a compound per-symbol loop was refused by the tool layer. What it rests on instead: one `git grep -l` over every new name the README text cites, plus targeted `git grep -n` runs for `def require_work` and `LoopOutcome.consumed` and `git ls-files` for the cited non-package paths (`cli/templates/scripts/flows/task_implementation.graph.json`, `plugin/instructions/unit_loop_core.md`). Each was also read at its defining module.
