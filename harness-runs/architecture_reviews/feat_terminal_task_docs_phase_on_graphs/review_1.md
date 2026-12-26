# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_2_plan.md` — the rebuild of a list after another run's section gets a second home.** The Work bullet on a `head` with no section of `run` says "rebuild as `host/docs_survey_step.py` → `_written_after` does, from `section_text(disk, run=run)` through `with_section` and `with_taken_over`". That composition is inline in a private method of `DocsSurveyFunctions`, so `host/docs_list_changes.py` would repeat it, and a later change to one would not reach the other. Rule: `.claude/context/conventions.md` → `### Where a new responsibility goes`, *"A responsibility that already has a home does not get a second one"*.
   **Fix:** move the two-call composition into one function beside `with_taken_over` in `host/docs_target_edits.py`, call it from both `_written_after` and `run_made_list`, and add `host/docs_survey_step.py` and `host/docs_target_edits.py` to `### Targets`.

2. **`task_3_plan.md` — the module that gains the register-line test is not a target.** The Work bullet on `needs_review.md` says "Put the test of one line beside the templates", which are `host/docs_files.py`'s. The placement is right, but `### Targets` does not list `devscene-flow-host/src/devscene_flow_host/host/docs_files.py`, and no Verification bullet covers the new function on its own. Rule: `.claude/context/conventions.md` → `### Where a new responsibility goes` (the owner of the entry templates owns the test of their form).
   **Fix:** add `host/docs_files.py` to `### Targets`, saying it gains only that function.

3. **`task_4_plan.md` — the new module's docstring is not called out.** `host/terminal_docs_phase.py` is new, and Tasks 1, 2 and 3 each name what their module's docstring must say, but Task 4 does not. Rule: `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, the row for a module: *"a docstring stating its rule and what it leaves out"*.
   **Fix:** add a Work bullet: the docstring states, under *"The rule:"*, which function looks at which of the three kinds and that the screened executor stands outside `DocsDocumentsExecutor`; and, under *"Deliberately not covered"*, an edit made between a guard's check and the inner function's commit, as `host/catalog_run.py` does.
