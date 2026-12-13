### Task 32 — Bring this repository's live run-artifact READMEs up to their templates

**Goal:** Each live README under `harness-runs/` whose template Task 3 or Task 4 edited is byte-identical to that template again.

**Depends on:** Tasks 3 and 4, which edited the templates under `cli/templates/state-dir/`. `init` writes these files only when they are absent, so a template edit never reaches the live copy.

### Targets

Under `harness-runs/`, the `README.md` of: `architecture_branch_reviews/`, `skeptic_reviews/`, `review_plan_reviews/`, `skeptic_review_plan_reviews/`, `test_fix_plan_reviews/`, `flow_progress/`, `task_plan_point_reviews/`, `review_plan_point_reviews/`, `architecture_branch_review_point_reviews/`, `skeptic_review_point_reviews/`, `test_fix_point_reviews/`, `user_review_fix_plan_point_reviews/`.

The parity, UI-test and QA directories have no live copy: `phases.parity` and `phases.qa` are `false` here.

**Work:**

- [ ] Replace each target's content with its template's, byte for byte. Create no directory and edit no other file under `harness-runs/`.

**Verification:**

- For each target, `git diff --no-index --exit-code cli/templates/state-dir/<dir>/README.md harness-runs/<dir>/README.md` exits 0.
