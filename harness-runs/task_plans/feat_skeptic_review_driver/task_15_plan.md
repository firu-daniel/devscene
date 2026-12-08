### Task 15 — Bring `devscene-flow-host/README.md` up to the skeptic review row

**Goal:** The flow host's README states what the package now does: a sixth phase row, `task_skeptic_review`, owning `C2g`, `C2m` and `C2f`; the clean-pass meta-reviewed variant and its one reader; the `PASS` question park; and the checks that hold them.

**Depends on:** the code it describes, each fact cited to its symbol rather than to a task:
- `host/loop_rows.py` → `SKEPTIC_REVIEW_FLOW`, `SKEPTIC_REVIEW_ROW` (row `C2`, generator `skeptic-reviewer` with `verdicts=True`, meta `review-plan-reviewer`, folder `<state_dir>/skeptic_review_plan_reviews/<branch>/`, origin `Phase C2 review questions`) — Task 8.
- `records/ledger.py` → `SKEPTIC_REVIEW_ENTRIES`; `host/phases.py` → `SKEPTIC_REVIEW_PHASE`, narrating `[skeptic-drive] ` — Tasks 4 and 14.
- `host/entry_loop.py` → `ReviewGenerator.verdicts`, `PASS_QUESTIONS_OUTCOME`; `host/loop_prompts.py` → `EntryLoopExecutor` reading `PASS` / `FAIL` with `index_path` on a `verdicts` generator, `<agent> PASS left <index> on disk` at `generate` and over an untracked index at `answer`, an `answer` `PASS` over a git-tracked index read as `FAIL` (or `questions`), `<agent> PASS at revise left no <index> to meta-review` — Task 6.
- `tests/entry_loop_graph.py` → `entry_loop_document(…, verdicts=True)` — Task 7: `generate` / `answer` route `PASS` to `pass_flip`, `FAIL` to `meta`, `questions` to `commit_questions`, `pass_questions` to `<review_ask>` resuming at `answer`; `pass_flip` (`flip_review_entry`) goes to `meta_flip`.
- `tests/core_agreement.py` — Task 9: the new flow in `CORE_FOR_FLOW`, `LOOP_FLOWS`, `PROMPT_SOURCE_DOCUMENTS`, `_FUNCTION_TABLES`; check 7 reading the meta cap from the meta node's own `promptSource` heading; check 14 owing the `pass_questions` edges.
- `host/engine_run.py` → `_held`, review pairs only while the row's generating entry is open — Task 11; `host/loop_run.py`, the stale removal before `answer` too — Task 12.

**Where this task stops.** This README only. These belong to other tasks; do not edit their files: `docs/flow-graph-walker.md` and `docs/watcher.md` (Task 17); `docs/config.md`, `docs/development.md`, the schema and `package.json` (Task 16). State each rule once, in the paragraph that owns it, and cite it from elsewhere (`harness-runs/lessons.md` → *"State a new behaviour once, in the section that decides it"*). Write no count that the next row would falsify where a list does the job.

### Targets

- `devscene-flow-host/README.md` → `## The layers` `host` row and the `host` bullet; **The phase table.**; **Check 15.**; **The per-entry loop.**, **The meta-reviewed variant.** and the paragraph after it; the log-file bullet naming each row's narration; **Check 10.**; **Checks 7, 16 and 17 for a loop flow.**; **Check 11.**; **Check 14.**; `## The command line` → the `--log` row

**Work:**

- [ ] **The phase table.** and **Check 15.**: the `task` engine's rows gain `SKEPTIC_REVIEW_PHASE` after `BRANCH_REVIEW_PHASE`, the flow `task_skeptic_review` (`SKEPTIC_REVIEW_FLOW`), owning `C2g`, `C2m` and `C2f` (`SKEPTIC_REVIEW_ENTRIES`), narrating `[skeptic-drive] `; its `C2m` is its meta-review's entry, as `Bm` is; the hand-off once it resolves is the ledger's next open entry, `E` or `G`. Restate any row count as a list. The `host` row and bullet, the log-file bullet and the `--log` row gain the new row, its loop row and `[skeptic-drive] ` as each already names the branch review row's.
- [ ] **The meta-reviewed variant.**: add `SKEPTIC_REVIEW_ROW` beside `CODE_REVIEW_ROW`, then a sentence-run for the `verdicts=True` variant: the outcomes it routes, `pass_flip`, the one reader and its two `PASS` refusals (an index left on disk at `generate` or untracked at `answer`; no index at `revise`), and why an `answer` `PASS` over the committed index is read as `FAIL` and goes on to the meta-review, or as `questions` when it carries some: the answer added no finding, but the committed findings still need their meta-review and fixes.
- [ ] Same paragraph, **The question park.** and **The answers.**: a `PASS` carrying questions is `pass_questions` and parks with no commit and no push, raised by `<flow> generate` or `<flow> answer`; its pairs, never consumed by a committed index, are consumed when the `C2g` flip lands after their delivery, and `_held` names a row's pairs only while its generating entry is open. The paragraph after it: `clear_stale_review` runs before a `StartLoop` at `generate` or `answer`.
- [ ] **Check 10.**, **Checks 7, 16 and 17 for a loop flow.**, **Check 11.** and **Check 14.**: name `task_skeptic_review` where each names `task_branch_review`; check 7's meta cap is read from the meta node's own `promptSource` heading (`### B.2` for the branch review, `### C2.2` for the skeptic review); check 14 owes, on a `verdicts` generator with a question park, each of `generate`'s and `answer`'s `pass_questions` edges binding `<review_ask>` resuming at `answer`.

**Verification:**

- `grep -n "task_skeptic_review\|SKEPTIC_REVIEW_ROW\|\[skeptic-drive\]\|pass_questions" devscene-flow-host/README.md` finds each section in **Targets**.
- Every symbol the edits name exists: `grep -rn "SKEPTIC_REVIEW_PHASE\|PASS_QUESTIONS_OUTCOME\|verdicts" devscene-flow-host/src` finds each.
- No sentence in the README still says the hand-off is `C2g` or that rows from `C2g` on have no driver row.

**Deviations from plan:**
- I also edited README sentences that **Targets** does not list but that would otherwise have been wrong once the sixth row existed. They are: `## What it is` ("the four loop rows" became a list ending in `SKEPTIC_REVIEW_ROW`); the `host` row's `PASS_QUESTIONS_OUTCOME`, `SKEPTIC_REVIEW_FLOW` and `SKEPTIC_REVIEW_ROW`; **The run driver.**'s list of loop rows; and "the four loop graphs share node ids", which became "the loop graphs share node ids". All are in the same file and the same layer.
