### Task 13 — Re-render the self-adopted scripts from the templates

**Goal:** Bring this repository's own outer-loop scripts under `scripts/` level with the templates Tasks 2 and 12 changed. This repository has adopted its own harness, so `scripts/` is `init`'s output in this checkout, and it is what the main checkout's watcher and commit wrapper run after merge. #512 kept the two copies equal the same way, in its own branch.

**Depends on:**
- **Task 2:** `cli/templates/scripts/lib/unit-commit-lib.sh` gains the `graph-hash` row in `ucl_artifact`, and `cli/templates/scripts/commit-on-branch.sh` refuses `--flip` for it.
- **Task 12:**
  - `cli/templates/scripts/autonomous-watcher.sh` launches `devscene-run-driver --engine task`, reads the `next:` line, and widens readiness to an answered driver-raised park;
  - `cli/templates/scripts/lib/harness-run-lib.sh` sets `HR_FLOW_HOST_DRIVER='devscene-run-driver'`;
  - `cli/templates/scripts/run-analytics.sh` renames the driver in its header.

The outer-loop scripts are copied byte for byte, with no substitution (`docs/cli.md` → *"Two families land in `scriptsDir`"*). So every copy here is the template's exact bytes.

**What this task does not do.** It does not touch `scripts/flows/`. No task on this branch changes the graph, and the main checkout's copy of that directory is write-protected for runs from Task 1 onward. It does not re-render `.claude/settings.autonomous.json`; that is a human step, listed in the story index's **Manual setup required**. It does not touch `scripts/run-gates.sh` or any other hand-written script.

### Targets

- `scripts/autonomous-watcher.sh`.
- `scripts/lib/harness-run-lib.sh`.
- `scripts/lib/unit-commit-lib.sh`.
- `scripts/commit-on-branch.sh`.
- `scripts/run-analytics.sh`.

**Work:**

- [ ] For each target, replace its content with its template's bytes from `cli/templates/scripts/<same relative path>`, keeping the file's mode.
- [ ] Before writing, diff each target against its template as the template stood before Tasks 2 and 12, read from `git show <merge-base>:<template path>`. That confirms the two were equal, so this task carries only this branch's changes. If a target already differed, stop and report the pre-existing difference rather than overwriting it.

**Verification:**

- `git diff --no-index --quiet cli/templates/scripts/autonomous-watcher.sh scripts/autonomous-watcher.sh` exits `0`, and the same holds for the other four pairs.
- `grep -n "HR_FLOW_HOST_DRIVER='devscene-run-driver'" scripts/lib/harness-run-lib.sh` and `grep -n 'graph-hash' scripts/lib/unit-commit-lib.sh scripts/commit-on-branch.sh` each find their line.
