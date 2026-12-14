### Task 16 — Derive the closing observations from the counted conditions

**Goal:** Turn the branch's committed files and history into the closing step's entries, one per condition that occurred and none for one that did not.

**Depends on:** Task 15:

- `records/unit_commits.py` → `read_unit_commits(repo_root, default_branch)`, giving `UnitCommit(sha, label, disposition, index_only, paths)`;
- `records/round_files.py` → `review_numbers(folder)` and `must_fix_count(folder)`, beside the existing `fail_count(folder)`, the number of its files with the line `verdict: FAIL`.

**The conditions recorded elsewhere.** Work redone after a resume (Task 12) and the plan writer's staleness (Task 10) enter the file when they happen. This module derives the other four.

**Where this task stops.** It returns entries and writes nothing. Task 17 writes them with `Observations.add_once`, which skips an entry whose heading the file already has. So a heading here is fixed text: it never holds a count or a unit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/closing_observations.py` (new)
- `devscene-flow-host/tests/test_closing_observations.py` (new)

**Work:**

- [ ] **The interface.** `closing_entries(repo_root, state_dir, branch, log) -> tuple[ClosingEntry, ...]`, `ClosingEntry` being frozen with `category`, `problem`, `evidence` and `cost`. The default branch comes from `read_config`. Only committed files count (`records/git_tracked.py` → `committed_files`). Each condition is derived on its own: one that cannot be read is one `log` line and no entry, and the others still run.
- [ ] **Review rounds.** `A unit needed three or more review rounds`, `optimization`, its evidence each such unit and its count, with no word on whether findings were new:
  - the plan: the distinct numbers across `task_plan_reviews/<branch>/`, `architecture_reviews/<branch>/` and `business_parity_reviews/<branch>/`;
  - the UI-test plan (`ui_test_plan_reviews/<branch>/`), the code review and the skeptic review (each `LOOP_ROWS` generator's `meta.folder`), and each gate round's test fix plan (`test_fix_review_folder`): `must_fix_count`;
  - the Run gates phase: its test fix plan indices, one per failed round (`list_fix_plan_indices` with `TASK_GATE_KEY`).
- [ ] **No change.** `A phase or reviewer changed nothing`, `optimization`, its evidence each one by name:
  - a `LOOP_ROWS` review whose committed index lists no readiness entry, or whose findings' commits hold no path outside the state directory;
  - a meta-reviewer whose folder has files and a `must_fix_count` of 0;
  - a plan reviewer whose folder has files and a `fail_count` of 0.

  One that left no committed file did not run and is never listed.
- [ ] **Commits.** `A unit's commit changed only its index`, `optimization`, and `A unit was closed without a fix`, `agent-contract`. The evidence of each lists its commits as `<label> (<sha>): <recorded text>`. Only a label whose id is in this run's own indices counts: the story index, the `LOOP_ROWS` indices and the test fix plan indices.
- [ ] **The tests**, over a planted repository: for each of the four, a case just past its threshold with the whole entry as a literal, and one just short of it with no entry. Also two folders sharing round numbers, an untracked review file, a commit of a unit no index names, an unreadable index beside a condition that still fires, and a branch with nothing to report. One case reads `cli/templates/scripts/flows/task_plan_writing.graph.json` and checks that the four plan-review folders named here are its nodes' `findingsFolder` values.

**Verification:**

- `tests/test_closing_observations.py` passes.
- Running `closing_entries` twice over one tree returns equal tuples.
