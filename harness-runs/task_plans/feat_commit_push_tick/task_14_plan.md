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
