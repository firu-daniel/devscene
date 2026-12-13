# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 7's schema change breaks a run-driver case that Task 34 says stays unchanged** — `task_34_plan.md`.
   `devscene-flow-host/tests/test_run_driver_walk.py` → `test_a_session_the_driver_cannot_take_is_held_while_its_siblings_finish_then_parks`, case `no-findings-file`, makes the fake `architecture-reviewer` return a `PASS` with no `findings_file`. It does so by deleting that property from the fake's own copy of the schema (`_omit_pass_findings_file`, passed as `fake_plugin_edit`). The driver reads the unedited plugin copy, and the case expects the park's reason to start with `PASS carries no findings_file`.
   That works only while the shipped `PASS` variant leaves `findings_file` optional. Task 7 makes it required. `host/session_stream.py` → `_classify` then rejects the return at the schema check, before `host/planning_executor.py` → `_check` runs, and the reason becomes `the return fails its schema: …`.
   `task_34_plan.md` is the only task that targets this suite. It plans ledger and index edits only, says no case's assertions change, and requires the suite to pass.
   **Raised against:** "No case's assertions change: the hand-off stays `next: E`, and every `phase …: resolved` line stays."
   **Must hold:** the `no-findings-file` case still reaches `PASS carries no findings_file` once `architecture-reviewer.return.json` requires `findings_file` on `PASS`, and the task that owns `test_run_driver_walk.py` names that edit.
   **Class:** Wrong build
   **Failure:** If the Task 34 implementer makes only the edits the file lists, then `bash scripts/python-service.sh --package devscene-flow-host test tests/test_run_driver_walk.py` fails on the `no-findings-file` case, because the park's reason is the schema failure instead of `PASS carries no findings_file`.
   **Fix:** In `task_34_plan.md`, add `Task 7` under a `**Depends on:**` line (`PASS` requires `findings_file`) and add a work item for this case. Script the reviewer with three entries `{"return": {"outcome": "PASS", "findings_file": " "}}`: a single space meets the schema's `minLength` of 1, and `session_stream.py` → `_detail` reads it as absent, so the executor's own check is still reached. Delete `_omit_pass_findings_file`, pass no `edit` for the case, and keep its expected reason. Limit the "No case's assertions change" sentence to agree with this, and correct **Ships before Task 22.**, which says the task's suites already pass.

## Should Fix
1. **Scope register: sites no derivation entry reaches** — the story index (`fix_reviewers_always_save_review_file_story_plan.md`). All five entries were executed. Every site entries A–D reach is a row, and entry E reaches none. These sites fit the scope and no entry reaches them:
   - `plugin/instructions/plan_orchestration_instructions_core.md` → `## Setup`, the `<qa_review_findings_dir>` row ("will be created later, on the first round QA finds issues"). A passing test now creates that folder. No task edits the row: Task 15 names only the `<skeptic_review_path>` row of that table, and Task 16 covers Phase E and the QA notes.
   - `devscene-flow-host/README.md` → `## The layers`, the `host` row, which lists `FLIP_REVIEW_ENTRY` and `PASS_QUESTIONS_OUTCOME`. Task 22 deletes both. Task 29 does not name this row, and its closing grep catches only the second constant.
   - `docs/flow-graph-walker.md` → **The tick order.** ("the meta-review's `PASS` writes no file of its own"). Its stated reason becomes false. Task 31 adds a sentence to the same section without superseding this reason by name.
   - `plugin/instructions/autonomous_pause_and_ledger.md` → `### 1.3 Templates`, the `A1.5f`, `A2f` and `C2f` lines. Task 17 edits them; only their rows are missing.
   - `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override G`, the `A1.5g` and `C2g` bullets. Task 17 edits them; only their rows are missing.
   - `plugin/instructions/plan_orchestration_instructions_core.md` → `#### Notes on the QA-review paths` ("one set per failing test"). Task 16 edits it; only its row is missing.

   Corrected derivation entries: add `|and wrote no file|on the first round QA finds issues|the review having passed clean|one set per failing test` to entry A's alternation, and `|FLIP_REVIEW_ENTRY|PASS_QUESTIONS_OUTCOME|writes no file of its own` to entry D's.
2. **A sentence Task 4 leaves false** — `task_4_plan.md`. `cli/templates/state-dir/skeptic_review_point_reviews/README.md` says "a skeptic pass that found nothing writes no index and so starts no fix loop". Task 4's first bullet rewrites only when a file is written and what an absent folder means, and its verification grep does not match this sentence. Say that the index is written and lists no entry. Task 32 then carries the fix to the live copy.

## Nice to Have
1. **`task_20_plan.md`: a `PASS` at `generate` can overwrite committed findings.** When an answered `commit_questions` or `questions_push` park re-enters at `generate`, the reviewer may write a clean index over the committed one, and the old `finding_<N>.md` files stay in the folder. Today that case reads as `FAIL`. One sentence saying whether this outcome is intended would stop an implementer from keeping the old case.
