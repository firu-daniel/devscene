### Task 9 — Declare the fix row and match answers to one fix of one round

**Goal:** Declare the loop row for a round's fixes, and hand each answered question to the one fix it is about.

**Depends on:** Task 4, whose graph's flow is `user_review_fixes`. Task 6, which adds `LoopRow.severity_prefix` and `FIX_IMPLEMENTATION_ENTRY` (`"R3"`). Task 7, whose `parse_review_limit(text)` reads the line `Review limit: <layer> — <review file path>` into the layer and the review number.

One clarification folder serves every phase and round of a branch. `UnitAnswers` (`host/loop_answers.py`) already delivers an answered question to the unit its first line names, through the unit's `park_label`. Both rounds have a Finding 1, so the label must carry the round.

When a run is stopped, the watcher moves every answered pair into `answered/`, also one whose fix has not landed. Such an answer must still reach its fix.

**Where this task stops.** It writes no question and runs no walk. Task 11 uses these classes in a drive.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/fix_item_row.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/fix_item_answers.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/clarifications.py`
- `devscene-flow-host/tests/test_fix_item_row.py`, `test_fix_item_answers.py` (new), `test_clarifications.py`

**Work:**

- [ ] `host/fix_item_row.py`: `FIX_ITEMS_FLOW: Final = "user_review_fixes"` and `fix_item_row(number: int) -> LoopRow`, round `number`'s row from `unit_loop_core.md`'s `UR-A` cells:
  - `row="A"`, `word="Finding"`, `heading_in_index=True`, `commit_unit="review_item"`, `unit_label="Item {k}"`, `review_first_line="Review the in-progress task."`, `ledger_entry=FIX_IMPLEMENTATION_ENTRY`, `severity_prefix=True`;
  - `index` is `{state_dir}/user_reviews/{branch}_fix_plan<suffix>.md` and `detail_file` is `finding_{k}.md` in the folder of the same name, `<suffix>` being `records/review_rounds.py` → `round_suffix(number)`;
  - `findings_folder` is `{state_dir}/user_review_fix_plan_point_reviews/{branch}_fix_plan/item_{k}/`, with no suffix in any round, because the engine session's later steps read that folder;
  - `park_label` is `Finding {k} of user-review round <number>`.
- [ ] `records/clarifications.py`: `read_archived_pairs(repo_root, state_dir, branch)`, the answered pairs under `answered/`, read as `read_answered_pairs` reads the top level.
- [ ] `host/fix_item_answers.py`: `FixItemAnswers(graph, row, *, repo_root, state_dir, branch)` takes the top-level and the archived pairs raised by this graph. `notes_for(label)` and `unit_committed(label)` are `UnitAnswers`' with `function_parks=True` over both. `answered_after(unit, layer)` is the highest number `parse_review_limit` gives for that fix and layer, else `-1`.
- [ ] `FixItemAnswers.consumed(pending_nodes: Collection[str])` gives top-level indices only, ascending: the pairs of every fix that landed in this drive; the pairs naming a fix of this graph that is not open in this round's plan, an earlier round's included; and the pairs naming no fix, which are failed calls, unless the walk still waits at that call's node. A pair another graph or the engine session raised is never in it.
- [ ] Tests: the row's paths in round 1 and round 2; an answer for Finding 1 of round 1 never reaching Finding 1 of round 2; an archived answer delivered but never reported as consumed; each arm of `consumed`; a limit answer raising `answered_after` for its own layer only.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_item_row.py`, and the same for `tests/test_fix_item_answers.py` and `tests/test_clarifications.py`, pass.
- The existing classes in `host/loop_answers.py` are used, not changed or copied.

**Deviations from plan:**

- **Assumption:** when the round's plan index cannot be read, `consumed` treats no fix as closed, and still reports landed fixes and failed calls. The plan does not name this case; raising there would stop the drive before it writes the park `pick_entry` raises for the same index. Reversible: one `except` in `FixItemAnswers._open_fixes`.
- **Assumption:** an escalation raised while no entry is open (`branch_gone` at `close_push`) names no fix, so it follows the failed-call arm of `consumed`. Reversible: `names_fix` in `host/fix_item_row.py` alone decides it.
- **Assumption:** an index present both at the top level and under `answered/` is taken from the top level, as `read_question_files` takes it. Reversible: the merge in `FixItemAnswers.__init__`.
