### Task 15 — Wire the new static fixture and document the new commits, push and restore

**Goal:** Wire the new static-negative fixture into the root manifest so it is validated rather than silently never run. Bring the developer documents in line with what the branch built:
- GraphScene's check 13;
- the planning graph's ride-on flips and push nodes;
- `commit-on-branch.sh`'s `--flip` and split `pushed:`;
- `push-branch.sh --hold-workflows`;
- the new `restore-run-copy.sh`.

**Depends on:**
- Task 8, which adds `graphscene/tests/fixtures/flow_graph/static_negative_atomic_one_predecessor.json` and check 13 `atomic-one-predecessor`.
- Task 1 (`--flip`, `ledger_flipped:`, exits 4 and 5, `pushed:` `yes|no|failed|gone|refused`), Task 2 (`--hold-workflows`), Task 3 (`restore-run-copy.sh`, its one-line results and its run-copy-only rule) and Task 4 (the reshaped graph).
- Task 14, which put the self-adopted copies in place.

This is the catch-all task, so it ships last. Its implementer reads every configured layer's conventions document, because these documents describe work that spans `cli`, `graphscene` and `devscene-flow-host`.

### Targets

- `package.json` (repository root): `validate:graphscene-schema`
- `docs/development.md`: the static-check paragraph naming `graphscene.engine.static_check.static_violations`
- `docs/watcher.md`: the shipped-script table and the working-copy git table
- `docs/flow-graph-walker.md`: a dated change note

**Work:**

- [ ] `package.json` → `validate:graphscene-schema`: list `graphscene/tests/fixtures/flow_graph/static_negative_atomic_one_predecessor.json` beside the other `static_negative_*` fixtures, in the form they are listed. A fixture a check rejects stays schema-valid, so it is validated, not refused (`.claude/context/conventions.md` → `## What accompanies a new unit of each kind`, the fixture-a-check-rejects row).
- [ ] `docs/development.md`: in the paragraph naming the generic static checks, add check 13 `atomic-one-predecessor`. A node flagged `atomicWithPredecessor` has exactly one predecessor other than itself, and it is unflagged. Name the new fixture and its `_NEGATIVES` / `_STATIC_NEGATIVES` entries in the form the paragraph already uses for the others.
- [ ] `docs/watcher.md`, the shipped-script table:
  - The `commit-on-branch.sh` row names `--flip <id>` and the planning driver's calls, now `--artifact … --flip <id>` without `--push`.
  - The `push-branch.sh` row adds the planning driver as a caller, through `--hold-workflows`, which holds a workflow change and writes no refusal record.
  - Add a `restore-run-copy.sh` row:
    - what it does: it restores a run copy's tracked paths outside `<stateDir>/` to the tip and removes untracked files there, never acting on the main checkout or a linked worktree;
    - who runs it: the planning driver at each drive start, as the main checkout's copy;
    - **no** profile allow entry, with Task 3's reason.
- [ ] `docs/watcher.md`, `### Where the family runs git in a run's copy, and under what pins`: add the restore's row in the table's existing columns. It is a destructive call in a sandbox-written copy, reached only after `hr_run_copy_check_var`, and it leaves `<stateDir>/` alone.
- [ ] `docs/flow-graph-walker.md`: add a `**Changed 2026-12-02 (\`feat_commit_push_tick\`).**` note after the format-6 note, saying the format stays 6. It covers:
  - the planning graph's flips riding their commits (`P1` on the converged round's commit, `P2` on the UI-test-plan commit or alone on `no_ui`, `P3` on the task-plan commit);
  - a `push_branch` node after every commit node;
  - the outcomes `committed`, `landed_wrong`, `pushed`, `push_held` and `branch_gone`;
  - static check 13.

**Verification:**

- `grep -n 'static_negative_atomic_one_predecessor' package.json` finds its listing inside `validate:graphscene-schema`.
- `grep -n 'restore-run-copy.sh' docs/watcher.md` finds both new rows. `grep -nE 'atomic-one-predecessor' docs/development.md docs/flow-graph-walker.md` finds each document's new text.
- Re-run the story index's scope-register derivation entries C1–C5 verbatim. Every file they list is a row of the register, and every `change` row owned by this task now carries its edit.
  - **Deviations from plan:** `docs/watcher.md`'s paragraph after the shipped-script table lists the `no` rows the script-allowlist guard auto-allows as "those eight", the set `plugin/hooks/README.md` and the guard's `DENY_SCRIPT_BASENAMES` comment name. The new `restore-run-copy.sh` row falls in that class, so the paragraph now says it is auto-allowed on the same ground and named in neither; `plugin/hooks/README.md` and the guard comment are plugin-layer files outside this task and were not edited. The `docs/flow-graph-walker.md` note also records that the outcome `done` was dropped and `commit_task_plan` unflagged, read off `git show 74a71a53:cli/templates/scripts/flows/task_plan_writing.graph.json` against the current graph. The C1 re-run now also lists `docs/flow-graph-walker.md` (the new note names `ledger-flip`); it is already register row 6, so closure holds.
