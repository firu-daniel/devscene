# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_8_plan.md` asks for a closing check that its own failure cases cannot pass**
   The **failures** bullet has a survey refused on every attempt and a refused list commit, and asserts that the committed list equals the planted one byte for byte. In both cases no commit adds this run's section and the open targets stay in the earlier section. The last Work bullet then calls one helper at the end of *every* case, and that helper asserts exactly one commit adds the section and every open target is in it once. The two bullets contradict each other. The task also says that a failing case shows a defect in an earlier task and must be reported, not bent, so the contradiction would be reported as a source defect that does not exist.
   **Raised against:** "One helper, called at the end of every case: exactly one commit in the history adds this run's section, and the same commit marks the earlier targets; every target planted open is in this run's section once"
   **Must hold:** Every case `task_8_plan.md` lists can satisfy every assertion the file asks of it: the "landed once" assertions apply only to cases whose last drive lands the section, and the failure cases assert only what holds when no section lands.
   **Class:** Wrong build
   **Failure:** If the implementer of Task 8 calls the helper at the end of every case as the last Work bullet says, then the refused-survey and refused-commit cases fail, because no commit in their history adds this run's section.
   **Fix:** In `task_8_plan.md`, limit the helper to the cases of the interruption and cut-short-edit bullets, called after the drive that lands the section. For the failures bullet, keep the byte-for-byte assertion, and add only the part that still holds there: no slug is `[ ]` in two sections in any committed version of the list.

## Should Fix
- **Scope register — sites no derivation entry reaches as a row.** Both derivation entries were executed: the command returns only files that have rows, and the walk of `harness-runs/lessons.md` reaches no rule. Two statements are still missed:
  - `plugin/docs/AUTONOMOUS_FLOW.md` → **6. The closing phase (Phase D).** (*"except in the three cases the **Routing of the planning loop** row names"*). Task 12 reduces that row to two cases, so this sentence becomes false. Row 3 and Task 12's Work bullets cover the table row only, and Task 12's verification command does not match this wording. Add the sentence to Task 12.
  - `docs/instruction-files.md` → `### The docs target list` (*"or to the whole-branch commands"*). After Tasks 1 and 3, `records/survey_range.py` also follows the since-last-survey commands, and `host/docs_target_edits.py` follows the carry-over rule, the carried-target conditions and the cause `moved to <run>`. Add the file to Task 13.

  A strictly wider command entry that reaches both:

  ```
  git grep -nE "another run's section|OTHER_RUN_LINE|FOLLOWS_LINE|does not come before|except in the three cases|whole-branch commands" -- "*.md" "*.json" ":(exclude)harness-runs"
  ```

- **`task_5_plan.md` — the type of the new `docs_root` argument is not settled.** `records/config.py` declares `docs_root: str | None`, and `_decide` in `host/docs_survey_step.py` receives the whole configuration, so the `None` check in `_check` does not narrow it there. `with_taken_over` takes `docs_root: str`. Passing `config.docs_root` to a `write_section` that declares `str` fails `mypy` strict, while the task says nothing else in that module changes. State the parameter's type and where `None` is refused, or allow the narrowing in `_decide`.
- **`task_9_plan.md` — the README's layer table is not covered.** `devscene-flow-host/README.md` → `## The layers` lists the names of `host/docs_target_edits.py`, `records/docs_targets.py` and `records/survey_range.py`. The Work bullets leave open whether those table rows gain the new names. Name the rows.

## Nice to Have
- **`task_6_plan.md` / `task_2_plan.md` — the fate of `has_survey_section` is not stated.** Task 2 says Task 6 removes what it no longer needs, while Task 6 names only `DocsSection.follows_another`. Say whether `has_survey_section` stays in use or goes with its cases in `tests/test_docs_targets.py`.
