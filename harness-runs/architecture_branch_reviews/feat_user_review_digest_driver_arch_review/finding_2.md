### 2. A leftover probe file is committed in the flow host's test directory

**Site:** `devscene-flow-host/tests/core_agreement.py.probe` (the whole file).

**Class:** Broken contract
**Failure:** If a maintainer merges this branch, then `git ls-files devscene-flow-host/tests` lists `core_agreement.py.probe`, a one-blank-line file that no test or module reads and that matches no file pattern the layer allows.

**Problem.** The file holds one blank line. It was added by the Task 11 commit, `007521c7`. It breaks two rules:

- `.claude/CLAUDE.md` → `## File naming conventions`, the *Python test suite* row: files in a package's `tests/` are `test_<snake_case>.py` suites and `<snake_case>.py` support modules, or a bridge's `<snake_case>.mjs`. `.claude/context/devscene-flow-host.md` → `## What this layer is, and what it is not` applies that row to this layer.
- `.claude/context/conventions.md` → `## The testing bar`: a probe that proves a check becomes a committed test, and no probe file is planted in the source tree.

The commit was not intended. `harness-runs/task_plans/feat_user_review_digest_driver/task_11_plan.md` → **Deviations from plan:** says the implementer created the file by mistake, that nothing uses it, and that it *"is to be deleted, not committed"*. That note licenses the deletion, not the file.

**Fix.** Delete `devscene-flow-host/tests/core_agreement.py.probe`. Nothing replaces it, and no other file changes. Task 11's note records that `rm` was refused by the run's permission mode. If the deletion is refused again, report it as a blocker naming the refusal; do not close this finding with the file still tracked.

**Verification:**

- `git ls-files --deleted -- devscene-flow-host/tests/core_agreement.py.probe` prints the path before the commit.
- `git grep -n "core_agreement.py.probe" -- devscene-flow-host cli plugin docs` prints nothing.
