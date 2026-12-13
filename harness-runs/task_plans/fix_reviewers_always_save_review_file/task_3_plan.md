### Task 3 — State the saving rule in the README templates of the branch, meta, plan and QA reviews

**Goal:** Each README template that tells an adopter when a whole-branch review, a meta-review, a test-fix-plan review, a UI-test-plan review or an interactive test leaves a file says that a review that ran always leaves one.

**The rule these files describe.** A review that ran saves its file, whether it passed or failed and whether or not it found anything. A reviewer that could not review, or whose phase is off, saves none; a blocked interactive test counts as one that could not review. A saved file alone never means there is something to fix: in a split review the index's `[ ]` readiness entries say that, and a review with no finding has none. The plugin module `${CLAUDE_PLUGIN_ROOT}/instructions/review_files.md` (Task 5) owns the rule; these READMEs describe the folder and point at it.

### Targets

Under `cli/templates/state-dir/`, the `README.md` of: `architecture_branch_reviews/`, `business_parity_branch_reviews/`, `skeptic_reviews/`, `review_plan_reviews/`, `skeptic_review_plan_reviews/`, `test_fix_plan_reviews/`, `ui_test_plan_reviews/`, `qa_reviews/`, `flow_progress/`.

Task 32 copies the edited files over this repository's live copies under `harness-runs/`.

**Work:**

- [ ] The three branch-review READMEs: the index appears for every review that ran, and is committed before the first of its fixes, or on its own when it found nothing. Any finding, whatever its grade, makes the review a `FAIL` and is fixed. In `skeptic_reviews/`, rewrite the "mistake worth naming" paragraph: an index with an empty readiness list is a clean pass, and an absent one means the review did not run or did not finish. Keep its pointer to the progress ledger.
- [ ] The two meta-review READMEs: one file per meta-review, passed or failed. A file with no `## Must Fix` section is a pass whose other findings are a record no loop acts on. The directory is empty only when no meta-review ran, which for the skeptic review includes a skeptic pass with no finding.
- [ ] `test_fix_plan_reviews/` and `ui_test_plan_reviews/`: one file per review that ran, findings or none; keep the existing sentence that Should Fix and Nice to Have items are a record. In `ui_test_plan_reviews/`, an empty directory means there was no plan to review, never a plan that passed.
- [ ] `qa_reviews/`: a passing test leaves its per-dispatch index, committed with the test's tick; a blocked test leaves none; the merged round index exists only on a round with at least one failing test, and only that index opens a fix loop.
- [ ] `flow_progress/`: the sentence on when an entry goes `[x]` no longer offers a clean pass that produces no artifact for a review; a clean review's artifact is its committed index. Keep "where the phase produces one" for phases that produce none.

**Verification:**

- `git grep -nE "writes no file at all|writes nothing and|has something to report|only for a failed|touches no disk|that raised a finding" -- cli/templates/state-dir/architecture_branch_reviews cli/templates/state-dir/business_parity_branch_reviews cli/templates/state-dir/skeptic_reviews cli/templates/state-dir/review_plan_reviews cli/templates/state-dir/skeptic_review_plan_reviews cli/templates/state-dir/test_fix_plan_reviews cli/templates/state-dir/ui_test_plan_reviews cli/templates/state-dir/qa_reviews` returns no hit that still describes a review that ran and left no file.
- No README names a value only this repository has: paths are written `<state_dir>/…` and `<branch>`, as the surrounding text does.
