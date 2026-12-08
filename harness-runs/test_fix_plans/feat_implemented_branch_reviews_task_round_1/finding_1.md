### 1. Architecture review 1 names an absolute machine path

**File:** `harness-runs/architecture_reviews/feat_implemented_branch_reviews/review_1.md`, the bullet that opens `` - **`task_10_plan.md` deliberately leaves `` and contains "finding_grades.md` → `## Calibration`". It is near line 16, which is a navigation hint only.
**Failing test:** none — 6a no machine paths
**Class:** Broken contract
**Failure:** If the running program runs gate 6a (`scripts/check-machine-paths.sh`, reached through `commands.test`), then it prints `./harness-runs/architecture_reviews/feat_implemented_branch_reviews/review_1.md:16:- **`task_10_plan.md` deliberately leaves …` and the gate reports `FAIL  6a no machine paths`, so the test gate exits 1.

**Failure, as the log quotes it:**

```
  FAIL  6a no machine paths (printed output, which is the finding, 2 s)
        ./harness-runs/architecture_reviews/feat_implemented_branch_reviews/review_1.md:16:- **`task_10_plan.md` deliberately leaves `devscene-flow-host/tests/test_engine_run.py` failing from its commit until Task 14 lands.** ... It is recorded here so the plan-structure gate weighs it under `<home>/Work/devscene/plugin/instructions/finding_grades.md` → `## Calibration` ...
```

**Diagnosis.** Gate 6a greps the whole working tree for the running user's `$HOME`, with exclusions listed in `scripts/check-machine-paths.sh`. `harness-runs/architecture_reviews/` is not excluded, and `review_1.md` is tracked; it landed in `chore: Plan round 1 for feat_implemented_branch_reviews`. In the current tree, line 16 still cites `finding_grades.md` through the absolute path of the machine's plugin install. That path is under the home directory, so this is the gate's only hit. `review_0.md` and `review_2.md` in the same folder do not contain this path. The conventions document states the rule this breaks: `.claude/context/conventions.md` → `## The testing bar` → *"The self-containment gate binds every commit"*.

**Fix.**

- [ ] In `review_1.md`, on that bullet, replace the absolute path prefix in front of `plugin/instructions/finding_grades.md` with nothing. The citation then reads `` `plugin/instructions/finding_grades.md` → `## Calibration` `` and points at the tracked file at the repository root.
- [ ] Change nothing else in the review. Its wording and verdict stay as written.
- [ ] Confirm that a fixed-string grep for the home directory over `harness-runs/architecture_reviews/feat_implemented_branch_reviews/` prints nothing.

**Deviations from plan:**

- Evidence downgrade: the finding names no test file (`none — 6a no machine paths`), so per the row-`G.4` fix-site fallback gate 6a (`scripts/check-machine-paths.sh`) was not run; it is a gate script `commands.test` reaches through `scripts/run-gates.sh`, so it is deferred to the Run gates phase. The fix rests on reading the fix site (the bullet carried the absolute prefix before the edit) and on `grep -rnF` for the home directory over `harness-runs/architecture_reviews/feat_implemented_branch_reviews/`, which printed nothing (exit 1). The rewritten citation `plugin/instructions/finding_grades.md` resolves to a tracked file.
