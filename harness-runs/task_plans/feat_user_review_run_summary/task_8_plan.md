### Task 8 — Render the round's section and append it once

**Goal:** Turn a round's facts into the section `## User-review round <n>` and add it to the branch's summary file once, leaving every byte already there as it was.

**Depends on:** Task 6, `ReviewRoundPhases` and its forms (`NoFindings`, `UiTestPlanUpdated(tests)`, `UiTestPlanUnchanged(tests)`, `NothingAdded`, and the shared forms); Task 7, `ReviewRoundReview` (`assumptions` of `UnitAssumptions(unit, lines)`, `dispositions`, `reviewer_observations`, `dispatch_additions`, `delivery`).

**The heading is a contract.** `## User-review round <n>`, `<n>` a plain decimal. Tasks 11, 12 and 15 find the section by that exact line, and the outcome by the first line opening `**Outcome:** ` inside it.

### Targets

- `devscene-run-report/src/devscene_run_report/render/review_round.py` (new)
- `devscene-run-report/src/devscene_run_report/render/summary_templates/review_round.md` (new)
- `devscene-run-report/src/devscene_run_report/render/run_summary.py`
- `devscene-run-report/tests/test_review_round_section.py` (new)

**Work:**

- [ ] `run_summary.py`: add `append_section(repo_root, state_dir, branch, heading, section, needles) -> AppendResult`, today's `append_task_run_section` with the heading a parameter, and make `append_task_run_section` call it. Make public the helpers the new module needs, and give the shared wording a `noun` of `run` or `round`, so a round's lines say *this round* and *the round's ledger*. No byte of a task run's section changes.
- [ ] `review_round.md`, in this order: the heading; `**Outcome:** {outcome}`; `### Phases` with **Fixes**, **UI-test plan**, **QA**, **Run gates**, **Docs**, **Branch statistics**, **Improvement observations**, **Clarification digest**; `### To check in your review` with **Assumptions:**, **Dispositioned units:**, **Should Fix and Nice to Have observations from reviewers:** and the dispatch additions line; `### Owed before branch merge`. There is no `### Owed after branch merge`: those reports are the task run's.
- [ ] `render_review_round_section(number, phases, review, *, branch, state_dir) -> str`, pure. The outcome, QA, Run gates, skip and unreadable forms are worded as the task run's. The round's own:
  - **Fixes:** `<x> of <y> fix(es) done`, or `none — the round's fix plan lists no finding`.
  - **UI-test plan:** `updated for this round's fixes, <n> test(s) in the plan`; `nothing to add for this round's fixes, <n> test(s) in the plan`; `no plan — the branch renders no UI`.
  - **QA** with no plan: `skipped — nothing to run: the branch renders no UI, so it has no UI-test plan`.
  - **Docs** with no list: `no documents written — the branch holds no docs target list for this round; the cause is in the run log`.
  - **Branch statistics:** `` `<rate>` (post-user-review), written to <path> ``, or `no branch statistics were written for this round — <cause>`.
  - **Improvement observations** and **Clarification digest** with `NothingAdded`: `none added in this round — there was nothing to add, or the step failed and its cause is in the run log`.
- [ ] Owed before merge: the `/devscene:branch-qa-test <branch>` line only when QA is `HeadlessSkipped`; `Dispositioned units to settle`; `Unpushed commits`. Each unreadable list says so in place of its items.
- [ ] Tests, every expected text a literal: one whole section; each form of each field; every field unreadable at once with the section still whole; a value holding a newline, `{` or `## User-review round 1` staying one line. For the append: after a task section, after round 1's section, with no file, and a second time; the earlier bytes are an exact prefix; a planted machine path is gone.

**Verification:**

- `tests/test_run_summary.py` has no diff, and the typecheck shows the names it imports still resolve.
- Writing round 1 to a file that holds round 10's section appends, because the heading is compared as a whole line.
- The new test file passes.
