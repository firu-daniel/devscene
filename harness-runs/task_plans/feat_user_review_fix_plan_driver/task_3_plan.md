### Task 3 — Read a round's fix-plan paths, its parks and its applied answers

**Goal:** Give the flow host plain readers for three things fix planning needs: the file-name suffix of a user-review round, the answered and open questions that belong to one fix plan, and the committed record of which answers that plan already carries.

**Background.** Two facts make these records necessary.

- The review limit is five failed rounds, and only a person's answer starts it again. After a lost walk the driver must count from the files. The task-plan rebuild reads a missing revision note as a fresh start, but every fix-plan revision writes a note, an answered one included. So the round at which the last answer was applied is written down.
- A driver killed after an answer was applied leaves the answered pair in place. The same record tells the next launch not to apply it twice. Question numbers are never reused on a branch.

**Where this task stops.** It reads and parses. Writing the answers record is Task 6's, writing the parks is Task 7's, deciding from them is Task 5's.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/review_rounds.py`
- `devscene-flow-host/src/devscene_flow_host/records/fix_plan_answers.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/fix_plan_parks.py` (new)
- `devscene-flow-host/src/devscene_flow_host/records/ledger.py`
- `devscene-flow-host/tests/test_review_rounds.py`, `tests/test_fix_plan_answers.py` (new), `tests/test_fix_plan_parks.py` (new)

**Work:**

- [ ] `review_rounds.py`: add `round_suffix(number) -> str`, `""` for 1 and `_<n>` above it, as `unit-commit-lib.sh` → `ucl_artifact` derives it. A number below 1 is a `ValueError`.
- [ ] `ledger.py`: add `FIX_PLANNING_ENTRIES: Final = ("R1", "R2")`, with a comment naming the user-review template.
- [ ] `fix_plan_answers.py`: parse the answers record. Its form, which Task 6 writes, is one title line, a blank line, then one line per applied batch: `- round <k>: question_<a>.md, question_<b>.md`, `<k>` the review round the answered plan goes into. `parse_applied_answers(text: str | None, *, source: str) -> AppliedAnswers` returns a frozen `AppliedAnswers(start_round: int, indices: frozenset[int])`: the last line's round and every question number of every line; `None` text is `AppliedAnswers(0, frozenset())`. A line opening `- ` of any other shape is a `RecordError` naming `source`.
- [ ] `fix_plan_parks.py`: own `FIX_PLAN_PARK_PREFIX: Final = "Fix plan: "`. Every park of fix planning carries the line `Fix plan: <repo-relative index path>` in its body (Task 7). `read_fix_plan_pairs(repo_root, state_dir, branch, index)` returns the `AnsweredPair`s, and `read_open_fix_plan_parks(…)` the `OpenQuestion`s, whose question file holds exactly that line for `index`. Build both on `records/clarifications.py`'s readers and `read_pair_text`, and open no answer file.
- [ ] Give each new module its docstring rule, saying that no bash reader of its record exists, and its *"Deliberately not covered"* list. In `fix_plan_parks.py` that list names a park an engine session raised while it planned the fixes itself: it carries no such line, so it is never returned.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_answers.py`, `… tests/test_fix_plan_parks.py` and `… tests/test_review_rounds.py` pass.
- Cases for the answers record: no text; one batch; two batches, where the later round wins and both batches' numbers are kept; a malformed line, with the exact message.
- Cases for the parks: a pair naming this index is returned; one naming round 2's index is not returned for round 1's, nor the reverse; a question with no such line, a Phase A, a Phase G and a screen park are not returned; an open question is never returned as a pair.
