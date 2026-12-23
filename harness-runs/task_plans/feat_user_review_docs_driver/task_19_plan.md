### Task 19 — Prove the round's section counts the documents the driver wrote, skipped and left open

**Goal:** A test that a user-review round's section of the run summary counts the round's own targets when the run driver wrote the list.

The reader already exists: `records/review_round_phases.py` → `_Round.docs` reads the round's section through `devscene_flow_host.records.docs_targets` → `read_docs_targets(…, run=review_round_run(<n>))`, and `render/review_round.py` → `_docs` words it. Until this branch only an engine session wrote that section. No production code changes here.

The text the driver writes for round 2 after a task run's section, `devscene-flow-host`'s `host/docs_target_list.py` and `host/docs_target_edits.py` building it: a heading `## Survey — user_review round 2`, `- surveyed: <commit id>`, `- result: targets`, then its entries; an open target of the task section is `[-]` there with `  - cause: moved to user_review round 2`.

### Targets

- `devscene-run-report/tests/test_review_round_phases.py`

**Work:**

- [ ] A literal list as the driver leaves it, held as test data with a comment naming the two modules above, in the form `tests/test_task_run_phases.py` holds its own: a task section with a written target and one marked as moved, then round 2's with two written targets, one of them the index, one skipped with a commit's refusal as its cause, and one open.
- [ ] A case asserting that round 2's docs fact is two written, that one skipped with its cause, and one open, so nothing of the task section is counted.

**Verification:**

- `tests/test_review_round_phases.py` passes.
