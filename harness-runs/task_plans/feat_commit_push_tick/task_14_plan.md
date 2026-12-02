### Task 14 — Copy the changed wrappers, library and graph into the self-adopted `scripts/`

**Goal:** Keep this repository's own adopted copies byte-identical to the templates it ships. The self-adopted harness, including this repository's own planning driver, which reads `scripts/flows/`, then runs the new commit, push, restore and graph behaviour.

**Depends on:** Task 1, Task 2, Task 3 and Task 4, which own the template sources:
- `cli/templates/scripts/commit-on-branch.sh` and `cli/templates/scripts/lib/unit-commit-lib.sh` (Task 1);
- `cli/templates/scripts/push-branch.sh` and `cli/templates/scripts/lib/harness-run-lib.sh` (Task 2);
- `cli/templates/scripts/restore-run-copy.sh` (Task 3);
- `cli/templates/scripts/flows/task_plan_writing.graph.json` (Task 4).

This task changes no byte of any template. A difference it finds is a defect in the owning task, never a fix to make here. It is the catch-all task: `scripts/` sits at the repository root under the `general` layer (`.claude/context/conventions.md` → `## Documents of record`, *"the generated wrappers under `scripts/` at this root are `init`'s output in this checkout"*).

### Targets

- `scripts/commit-on-branch.sh`, `scripts/lib/unit-commit-lib.sh`
- `scripts/push-branch.sh`, `scripts/lib/harness-run-lib.sh`
- `scripts/restore-run-copy.sh` (new, mode `0755`)
- `scripts/flows/task_plan_writing.graph.json`

**Work:**

- [ ] Copy `cli/templates/scripts/commit-on-branch.sh` over `scripts/commit-on-branch.sh` and `cli/templates/scripts/lib/unit-commit-lib.sh` over `scripts/lib/unit-commit-lib.sh`, byte for byte.
- [ ] Copy `cli/templates/scripts/push-branch.sh` over `scripts/push-branch.sh` and `cli/templates/scripts/lib/harness-run-lib.sh` over `scripts/lib/harness-run-lib.sh`, byte for byte.
- [ ] Create `scripts/restore-run-copy.sh` as a byte-for-byte copy of its template, with mode `0755`, as `init` writes it for the `OUTER_LOOP_SCRIPTS` row Task 3 added.
- [ ] Copy `cli/templates/scripts/flows/task_plan_writing.graph.json` over `scripts/flows/task_plan_writing.graph.json`, byte for byte.

**Verification:**

- `diff -q cli/templates/scripts/commit-on-branch.sh scripts/commit-on-branch.sh`, and the same `diff -q` for each of the other five pairs, prints nothing.
- `ls -l scripts/restore-run-copy.sh` shows it executable, matching the template's mode.
- `uv run --frozen --no-sync --project graphscene graphscene check scripts/flows/task_plan_writing.graph.json` prints `{"stage": null, "violations": []}`.

**Deviations from plan:**
- The copies were not made with `cp`: `cp <template> <target>` was refused by the run's permission profile (`Permission to use Bash has been denied`). Each existing target was brought to its template with the `Edit` tool, hunk by hunk from `diff <target> <template>`, and `scripts/restore-run-copy.sh` was written with the `Write` tool from the template's content. Evidence of byte identity: `diff -q` on each of the six pairs, run bare after the last edit, printed nothing.
- Evidence downgrade, mode: `scripts/restore-run-copy.sh` is `-rw-r--r--` (0644), not `0755`. `chmod 755 scripts/restore-run-copy.sh` was refused by the permission profile (`Permission to use Bash has been denied`). It matches the template's mode — `git ls-files -s cli/templates/scripts/restore-run-copy.sh` reports `100644`, and `ls -l` shows the template `-rw-r--r--` — so the plan's "matching the template's mode" bullet holds, but the `0755` `init` writes for an `OUTER_LOOP_SCRIPTS` row does not; the sibling `scripts/push-branch.sh` is tracked `100755`. Remedy for an operator: `chmod 755 scripts/restore-run-copy.sh` before the commit, or `git update-index --chmod=+x scripts/restore-run-copy.sh` after staging.
- Evidence downgrade, graph check: `uv run --frozen --no-sync --project graphscene graphscene check scripts/flows/task_plan_writing.graph.json` was refused by the permission profile (`Permission to use Bash has been denied`), so its `{"stage": null, "violations": []}` line was not observed. The claim rests on `diff -q` showing the copy byte-identical to `cli/templates/scripts/flows/task_plan_writing.graph.json`, whose check is Task 4's; `bash scripts/typecheck.sh` passed (`PASS: typecheck`), which does not run `graphscene check` on this file.
