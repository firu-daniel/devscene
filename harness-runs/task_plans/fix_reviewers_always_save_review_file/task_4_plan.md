### Task 4 — State the saving rule in the README templates of the per-item layer reviews

**Goal:** The eight README templates for per-unit layer reviews say that every layer review that ran leaves a file, and what a file with no Must Fix means.

**The rule these files describe.** The layer reviewer saves `review_<n>.md` on every review it completes, findings or none. It fails only on a Must Fix. A file with no `## Must Fix` section is a passing review: its Should Fix and Nice to Have items did not block the unit, and for a story task the branch reviewer reads them from every review of the unit, not only the last. A reviewer that could not review saves none.

### Targets

Under `cli/templates/state-dir/`, the `README.md` of: `task_plan_point_reviews/`, `review_plan_point_reviews/`, `architecture_branch_review_point_reviews/`, `business_parity_branch_review_point_reviews/`, `skeptic_review_point_reviews/`, `qa_review_point_reviews/`, `test_fix_point_reviews/`, `user_review_fix_plan_point_reviews/`.

Task 32 copies the edited files over this repository's live copies under `harness-runs/`.

**Work:**

- [ ] In the six files whose third paragraph opens *"A file is written only when a re-check has something to report"* or, in `business_parity_branch_review_point_reviews/`, *"A folder appears the first time one of its item's re-checks has something to report"*: a file is written for every re-check that ran. An absent folder now means the item was never re-checked: the loop did not reach it, the reviewer could not review, or the per-unit review step is off. Remove the clause that an absent folder equally covers an item that passed first time.
- [ ] `test_fix_point_reviews/`: the opening line says one file per unit review, not per *failed* unit review, and the second paragraph no longer ties the file's existence to a failure.
- [ ] `task_plan_point_reviews/`: replace *"only when it has findings to write, so a task that passed on the first review leaves no folder behind"*. State that the branch reviewer collects Should Fix and Nice to Have items from every `review_<n>.md` of a task, so an item an earlier review raised is not lost when a later file lacks it.
- [ ] Leave each file's other paragraphs as they are, the layer-title and `findings_file:` hand-off sentences included.

**Deviations from plan:**

- The plan leaves the other paragraphs as they are. Two kinds of sentence in them contradicted the rule above and were corrected, nothing else. In the six files the first bullet names, the opening paragraph's "per re-check that reports" is now "per re-check that ran". In `user_review_fix_plan_point_reviews/`, the last paragraph said a Should Fix fails the re-check; it now says only a Must Fix does, and that the Done summary lists the files carrying observations (Task 6 makes that change to the summary).
- `skeptic_review_point_reviews/`, third paragraph: "writes no index" for a skeptic pass that found nothing is now "leaves an index with no readiness entry", which Task 9 makes true.

**Verification:**

- `git grep -nE "only when a re-check has something to report|has something to report|per failed unit review|only when it has findings to write" -- cli/templates/state-dir` returns no hit under the eight folders.
- Each of the eight files still says that the per-unit review step can be off and that nothing is written then.
