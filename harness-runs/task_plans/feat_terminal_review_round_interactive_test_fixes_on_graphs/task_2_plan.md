### Task 2 — Describe a failed test round's list as a reviewed row

**Goal:** Give the flow host the row of the unit loop for the findings of one failed test round of a user-review round: its list, its review folders, and names that tell its findings from those of any other test round or user-review round.

**Depends on:** Task 1, whose graph has the flow name `user_review_interactive_test_fixes`.

**Where this task stops.** Task 3 has the loop take such a row's answers, and Task 5 builds the row and runs it. The task run's row, `test_round_fix_row`, stays as it is.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/test_round_fixes.py`
- `devscene-flow-host/src/devscene_flow_host/records/ui_test_rounds.py`
- `devscene-flow-host/tests/test_test_round_fixes.py`
- `devscene-flow-host/tests/test_ui_test_rounds.py`

**Work:**

- [ ] `records/ui_test_rounds.py`: `test_fix_reviews_folder(state_dir, branch, number) -> str` is `<state_dir>/qa_review_point_reviews/<branch>_qa_review<suffix>/`, with the suffix `test_round_folder` gives test round `number`. This is `<qa_fix_findings_root>` of `plugin/instructions/user_review_fixes_instructions_core.md` → `## Setup (once per session)`, the folder sessions use today. Test round numbers count on over the whole branch, so no two test rounds share a folder.
- [ ] `host/test_round_fixes.py`: `REVIEW_TEST_ROUND_FIXES_FLOW: Final = "user_review_interactive_test_fixes"` and `review_test_round_fix_row(review_round: int, number: int) -> LoopRow`, row `E.3` of `plugin/instructions/unit_loop_core.md` → `## Substitution table` with its per-unit review on. It has `test_round_fix_row(number)`'s fields but for these:
  - `row="QA"`, the phase tag these fixes' heartbeats carry today;
  - `findings_folder` is `test_fix_reviews_folder` over the literal `{state_dir}` and `{branch}`, followed by `item_{n}/`, `{n}` being the finding's place in the list;
  - `park_label` is `Finding {k} of round <number> of the interactive tests of user-review round <review_round>`.
- [ ] Two name tests over that label, each a full match with any `{k}` of `[A-Za-z0-9.]+`:
  - `names_review_test_round_fix(review_round: int, number: int) -> Callable[[str], bool]` holds for that test round of that user-review round alone. A recorded unit is judged by it;
  - `names_a_review_test_round_fix(unit: str) -> bool` holds for any test round of any user-review round, as `host/fix_item_row.py` → `names_fix` does for the round's other fixes. An answered question is judged by it, so that one about a landed finding of an older test round is seen to be finished.

  Neither holds for a label of `test_round_fix_row`, and `names_test_round_fix` holds for none of these.
- [ ] Bring the module docstring in line: it now holds both rows, and says why the second is reviewed, where its reviews lie and why its label carries both numbers. The module still imports `host/entry_loop.py` and `records/` only.
- [ ] Tests: every field of the new row as a literal, for test round 1 and for test round 4 of user-review round 2; the names that match and those that do not, a task run's label, another test round and another user-review round among them; the folder for round 1 and round 2.

**Verification:**

- `test_test_round_fixes.py` and `test_ui_test_rounds.py` pass.
- `loop_path(review_test_round_fix_row(1, 2).findings_folder, state_dir="s", branch="b", k="3", n="1")` is `s/qa_review_point_reviews/b_qa_review_2/item_1/`.
