### Task 3 — Describe a failed round's list as a row of the loop

**Goal:** Give the flow host the row of the unit loop for the findings of one failed round of interactive tests: its list, its files, and names that tell one round's finding from another's.

**Depends on:** Task 1, whose graph has the flow name `task_interactive_test_fixes`; Task 2, which gives `LoopRow` the field `detail_in_index: bool`, with which a finding's file is the one the list points at and `detail_file` is `""`.

**Where this task stops.** Task 4 has the loop accept such a row in a typed run, and Task 7 builds the row and runs it.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_round_fixes.py` (new)
- `devscene-flow-host/tests/test_test_round_fixes.py` (new)

**Work:**

- [ ] `TEST_ROUND_FIXES_FLOW: Final = "task_interactive_test_fixes"`.
- [ ] `test_round_fix_row(number: int) -> LoopRow`, row `E.3` of `plugin/instructions/unit_loop_core.md` → `## Substitution table` over round `number`'s merged list:
  - `row="E"`, `word="Finding"`, `heading_in_index=True`, `detail_in_index=True`, `detail_file=""`, `commit_unit="review_item"`, `review_first_line="Review the in-progress review item."`, `unit_label="Finding {n}"`;
  - `index` is `records/ui_test_rounds.py` → `merged_index_path` over the literal `{state_dir}` and `{branch}`, which stay for `loop_path` to fill;
  - `findings_folder=None`: in a task run these fixes are not reviewed one by one;
  - `ledger_entry=None` and no generator: the tests' own graph ticks `E`;
  - `park_label` is `Finding {k} of round <number> of the interactive tests`. Every round has a Finding 1 and one folder of questions serves them all, so without the round an old answer would reach another round's finding.
- [ ] `names_test_round_fix(number: int) -> Callable[[str], bool]` holds for that `park_label` of round `number` with any `{k}` of `[A-Za-z0-9.]+` and for nothing else, as `host/fix_loop.py` → `names_review_gate_fix` does for its own label.
- [ ] The module's docstring states these rules, and under *"Deliberately not covered"* which round is at work and when the row runs. It imports `host/entry_loop.py` and `records/` only, so that `host/phases.py` can import it.
- [ ] The test file holds every field as a literal, for round 1 and round 2, whose folders are `…_qa_review/` and `…_qa_review_2/`, and the names that match and do not.

**Verification:**

- `test_test_round_fixes.py` passes.
- `loop_path(test_round_fix_row(2).index, state_dir="s", branch="b")` is `s/qa_reviews/b_qa_review_2/qa_review_0.md`.
