# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_5_plan.md` — a ticked, committed entry whose text a person edits is opened again**
   `reopen_uncommitted_ticks` matches entries by a digest of the whole block and opens every ticked entry that `HEAD` does not hold ticked under the same digest. A text edit to an entry that is already ticked and committed changes its digest, so the entry looks like an uncommitted tick. Answering an unsafe-checklist park is one way such an edit happens: the next launch is meant to screen and commit the edited checklist. A tick left by a killed drive differs from `HEAD` only in its box.
   **Raised against:** "Each entry ticked on disk that `HEAD`'s checklist does not hold ticked, matched by digest, is opened again."
   **Must hold:** a tick that `HEAD` already holds for an entry survives an edit to that entry's text, while a tick no commit holds is still undone, also when the entry's text was edited beside it.
   **Class:** Wrong behaviour
   **Failure:** If the run driver launches after a person edited the title or `entry:` text of a committed `[x]` entry, then `reopen_uncommitted_ticks` sets its box to `[ ]` and the driver writes and commits that document again, against the prompt's "leaves ticked entries alone" and "none is committed twice".
   **Fix:** In `task_5_plan.md`, match an entry whose digest is not at `HEAD` by its identity (slug and output path, or the box line without its box) and open it only when `HEAD` holds that entry open or not at all. Keep the counting rule for equal entries. Add a test for an edited entry that is ticked at `HEAD`, and one for an edited entry with an uncommitted tick. Restate the rule in `task_20_plan.md` only if its summary of the behaviour changes.

2. **`task_10_plan.md` and `task_9_plan.md` — an entry whose review could not be made is reviewed again after a refused or interrupted commit, and lands with a false register line**
   A review that could not be made leaves the record at `written` with a `cause`; the graph then routes `review` to `save`. `save` appends the "review not made" line to `needs_review.md` first, and on a refused commit keeps the record as it is. On the next launch Task 9 maps `written` to `review`. The same happens when the driver is killed after the register write. The register keeps the earlier line, because it is only ever appended to. The docs phase's own `next` avoids part of this by answering `save` for a tick left on disk (`docs_next_target.py` → `_cut_short`); here Task 5 has undone that tick.
   **Raised against:** Task 10: "keep the document and the progress record as they are"; Task 9: "`written` gives `review`"
   **Must hold:** once `save` has been reached for an entry, the next launch in the same run copy goes on at `save` for every record step it can hold, a review not made included, and no register line contradicts the review files committed with it. A review that was only cut short is still made again.
   **Class:** Wrong behaviour
   **Failure:** If the driver relaunches after the commit of an entry whose reviewer returned a blocker was refused twice, then `next` answers `review`, a new reviewer session runs, and on its `PASS` the commit carries a `needs_review.md` line saying the review could not be made.
   **Fix:** In `task_10_plan.md`, have `save` record durably, before it writes any register, that the entry is ready to commit with its ending (review passed, still failing, or not made). In `task_9_plan.md`, have `next` answer `save` for such a record. A recorded `cause` alone cannot serve, since a failed attempt that will be retried also sets it. If this needs a record field or step, add it in `task_6_plan.md`, whose version change covers it. Add the case to the tests of Tasks 9 and 10 and to the refused-commit bullet of `task_14_plan.md`.

3. **`task_2_plan.md` — the Verification names a tree guard the task neither creates nor edits**
   `test/untrusted-input-corpus.test.mjs` is a `treeGuards` entry in `devscene.config.json` and is not in the task's `### Targets`. The unit loop already runs the guards the change selects (`unit_loop_core.md` → `## The test-run rule`, points 4 and 7).
   **Raised against:** "The tree guards this change selects pass, `test/untrusted-input-corpus.test.mjs` among them."
   **Must hold:** no `**Work:**` or `**Verification:**` bullet of the task names a tree guard it neither creates nor edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows this Verification bullet, then it is asked for a test run the test-run rule forbids a plan to name.
   **Fix:** Delete the bullet from `task_2_plan.md`. If the guard's constraint matters, state it as a property of the text: the edited instruction file keeps exactly one citation of `## The markers` and one rule pointer.

4. **`task_4_plan.md` — the Verification asks for a run of `test_setup_functions.py`, which the task does not edit**
   The file is not in `### Targets`; only `setup_functions.py` is.
   **Raised against:** "`devscene-flow-host/tests/test_docs_checklist.py` and `test_setup_functions.py` pass."
   **Must hold:** every test file the Verification asks to pass is one the task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows this Verification bullet, then it runs a test file the task neither creates nor edits, which `## The test-run rule` point 1 forbids.
   **Fix:** In `task_4_plan.md`, drop `test_setup_functions.py` from the bullet. The Run gates phase covers it.

5. **`task_9_plan.md` — the Verification asks for a run of `test_docs_next_target.py`, which the task does not edit**
   **Raised against:** "`devscene-flow-host/tests/test_next_catalog_entry.py` and `test_docs_next_target.py` pass."
   **Must hold:** every test file the Verification asks to pass is one the task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows this Verification bullet, then it runs a test file the task neither creates nor edits, which `## The test-run rule` point 1 forbids.
   **Fix:** In `task_9_plan.md`, drop `test_docs_next_target.py` from the bullet.

6. **`task_10_plan.md` — the Verification asks for a run of `test_docs_document_commits.py`, which the task does not edit**
   **Raised against:** "`devscene-flow-host/tests/test_catalog_commits.py` and `test_docs_document_commits.py` pass."
   **Must hold:** every test file the Verification asks to pass is one the task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows this Verification bullet, then it runs a test file the task neither creates nor edits, which `## The test-run rule` point 1 forbids.
   **Fix:** In `task_10_plan.md`, drop `test_docs_document_commits.py` from the bullet.

7. **`task_13_plan.md` — the Verification asks for runs of the two start suites, which the task does not edit**
   Task 12 edits `test_docs_catalog_setup_drive.py` and `test_docs_catalog_setup_interruptions.py`; Task 13's `### Targets` names neither, and its Work says they pass unchanged.
   **Raised against:** "`test_docs_catalog_documents_drive.py`, `test_docs_catalog_setup_drive.py` and `test_docs_catalog_setup_interruptions.py` pass."
   **Must hold:** every test file the task's Work and Verification ask to pass is one the task creates or edits.
   **Class:** Wrong build
   **Failure:** If the implementer follows this Verification bullet, then it runs two test files the task neither creates nor edits, which `## The test-run rule` point 1 forbids.
   **Fix:** In `task_13_plan.md`, name only `test_docs_catalog_documents_drive.py` in the bullet. In the Work, replace "The start's suites pass unchanged" with the property to keep: `DocsCatalogRun`'s existing constructor, `drive` and `killed_drive` keep their behaviour for a run that scripts no writer or reviewer.

8. **`task_9_plan.md` — `### Targets` leaves out the files the task has to edit**
   The test of whether a record still fits its document is `NextDocsTarget._usable_record`, a private method. The new module needs it, so the plan's own condition for moving it holds. The move edits `host/docs_progress.py` and `host/docs_next_target.py`. `host/docs_document_commits.py` holds a second form of the same test (`_still_there`).
   **Raised against:** "move that test to `docs_progress.py` if both modules need it, rather than copying it"
   **Must hold:** `### Targets` names every file the task creates or edits.
   **Class:** Broken contract
   **Failure:** If the implementer moves the test as the task says, then it edits `docs_progress.py` and `docs_next_target.py`, which the task's `### Targets` does not name.
   **Fix:** In `task_9_plan.md`, state the move as decided, and add `docs_progress.py` and `docs_next_target.py` to `### Targets`, with `docs_document_commits.py` if its copy is replaced too. Name the resulting function, so that Task 10, which needs the same test, can state it as its interface. If the moved function gets cases in `test_docs_progress.py`, add that file as well.

9. **`task_10_plan.md` — `### Targets` leaves out the file that holds the register-entry choice to be shared**
   The choice is `DocsDocumentCommits._report_entries` and `_step_entries`, private methods of `host/docs_document_commits.py`. Sharing them without copying means moving them out of that class.
   **Raised against:** "Share its choice of register entries rather than copying it."
   **Must hold:** `### Targets` names every file the task creates or edits.
   **Class:** Broken contract
   **Failure:** If the implementer shares the choice as the task says, then it edits `docs_document_commits.py`, which the task's `### Targets` does not name.
   **Fix:** In `task_10_plan.md`, add `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` to `### Targets`, plus the module the shared function moves to (for example `host/docs_files.py`), and say that the docs phase's entries stay byte for byte the same.

## Should Fix
- `task_6_plan.md`: "are not edited, except where one spells a whole stored record" leaves open whether three suites are edited, and none is in `### Targets`. `test_docs_next_target.py` and `test_docs_document_commits.py` build `TargetProgress` by keyword, so the new field's default covers them. Settle it in the plan.
- `task_12_plan.md`: say that discarding the row's saved walk does not drop an unanswered park, because `run_single_row` finds one by its open question (`open_park_nodes`), and test it at the engine level. Task 11 tests it only for the row.

## Nice to Have
- `task_1_plan.md`: the wrapper takes the title from the document's first heading, while the engine session uses the checklist's title. The writer's template makes them equal; one clause saying so would explain "the subject the engine session uses today".
