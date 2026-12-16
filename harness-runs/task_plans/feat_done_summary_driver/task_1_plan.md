### Task 1 — Name the run-complete ledger entry and let the ledger tick and the push report take it

**Goal:** Give the flow host one owner for the ledger id `D`, the run-complete entry, and let the two shared tick helpers accept it. The run-complete step (later tasks) can then tick `D` alone through `host/entry_ticks.py` → `tick_entry` and report a failed push of its commit, exactly as the statistics, observations and clarification-digest steps do for `Ds`, `Do` and `Dc`.

**Why this task ships first.** This task is in the `devscene-flow-host` layer but ships ahead of the `cli` tasks. The watcher's mirror test in the `cli` suite (`cli/test/watcher-planning-driver.test.mjs`, a later task's) reads `RUN_COMPLETE_ENTRY` out of `devscene-flow-host/src/devscene_flow_host/records/ledger.py`, so the constant must exist first.

**Story-wide facts this task acts on.**
- `D` is the last entry of the task engine's ledger template, `- [ ] D.      Run complete (completion check passed; the Done summary follows)` (`plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`).
- Ledger entry ids are module-level `Final`s in `records/ledger.py`, and every other module imports them from there (`.claude/context/devscene-flow-host.md` → `## Shared code and constants`).
- Every task's commit leaves every test passing that its change affects.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`: the new constant.
- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`: `_FLIPPABLE_ENTRIES` and `flip_ledger_entry`'s refusal message.
- `devscene-flow-host/src/devscene_flow_host/host/entry_ticks.py`: `PUSH_PROBLEMS`, and the module docstring's first line.
- `devscene-flow-host/tests/test_commit_points.py`: the expectations this change falsifies, plus one new case.

**Work:**

- [ ] `records/ledger.py`: add `RUN_COMPLETE_ENTRY: Final = "D"` beside `CLARIFICATION_DIGEST_ENTRY`, with a one-line comment naming it the task engine's run-complete entry, the template's last. Change nothing else in the module.
- [ ] `host/commit_points.py`: append `RUN_COMPLETE_ENTRY` to `_FLIPPABLE_ENTRIES` after `CLARIFICATION_DIGEST_ENTRY`, imported from `records/ledger.py`. Change `flip_ledger_entry`'s `ValueError` text to `"flip_ledger_entry takes P1, P2, P3, A, A1.5g, A1.5f, A2g, A2f, Bg, Bm, C2g, C2m, C2f, C, G, Ds, Do, Dc or D, not '{entry}'"`, keeping its two-literal layout. Update the module docstring wherever it lists the flippable ids.
- [ ] `host/entry_ticks.py`: add `RUN_COMPLETE_ENTRY: "A run-summary commit could not be pushed"` to `PUSH_PROBLEMS`. Change the docstring's opening *"What the statistics, observations and clarification-digest steps share"* to name the run-complete step too.
- [ ] `tests/test_commit_points.py`:
  - Update the two existing message assertions (the cases flipping `P4` and `B`) to the new text.
  - Replace `test_the_closing_entry_is_refused` with `test_the_closing_entry_is_flipped`. It plants `"- [x] Dc. Clarification digest resolved\n- [ ] D. Run complete\n"`, asserts `flip_ledger_entry(…, "D") is True`, and asserts the bytes become `"- [x] Dc. Clarification digest resolved\n- [x] D. Run complete\n"`.
  - Add one case asserting `"E"` is still refused with the new message, the ledger left byte-identical.
  - Update the module header's sentence on which ids `flip_ledger_entry` takes.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_commit_points.py` passes.
- `bash scripts/typecheck.sh`, run whole-tree, reports no failure in a file this task changed.
- `grep -rn '"D"' devscene-flow-host/src/devscene_flow_host/` prints the new constant's line, and no line outside `records/ledger.py` spells the id as a literal.

**Deviations from plan:** The grep also prints `STATISTICS_PAUSE_PHASE` (`host/statistics_run.py`), `OBSERVATIONS_PAUSE_PHASE` (`host/observations_run.py`) and `CLARIFICATION_DIGEST_PAUSE_PHASE` (`host/clarification_digest_run.py`), each `Final = "D"`. They spell the pause phase letter, not the ledger entry id, are outside this task's targets, and were left unchanged.
