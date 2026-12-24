# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_6_plan.md` — an answered held-push question is taken for a planning writer's answer, and planning work is repeated**
   `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py` → `_writer_pairs` keeps every answered pair except those with a `Phase G`, screen, `GRAPH_CHANGE_RAISER`, setup or function-node origin. `Raised by: held-push (script-driven planning)` is none of these. Task 7 puts the pair in `consumed`, but `consumed` is only reported when the drive ends, so the pair is still at the top level when the planning row runs in the same drive. `decide_planning_entry` then finds `pairs` non-empty. When it falls through to a start (no usable saved step, or a restore that changed the run copy), `_start_entry` returns `plan_writer` before it looks at `P1`, `P2` or the story index. A saved writer dispatch also receives the pair in its prompt. No task names `planning_entry.py`, and no planned test parks while `P1`–`P3` are open: Task 10's cases start from a planned run.
   **Raised against:** "`answered_held_push(repo_root, state_dir, branch) -> tuple[int, ...]` is the indices of the answered pairs whose `raised_by` is exactly `HELD_PUSH_RAISER + RAISED_BY_SUFFIX`."
   **Must hold:** an answered pair raised by `held-push` is never a writer pair of the planning row: it changes neither where planning enters nor what a writer's prompt carries, and a test covers it.
   **Class:** Wrong build
   **Failure:** If the implementer builds Tasks 6 and 7 as written, then a task run held at a drive's start with `P1` ticked and planning unfinished, once pushed and answered, starts `decide_planning_entry` at `plan_writer` with the held-push pair and writes the finished task plan again, against the prompt's "repeats no finished work".
   **Fix:** In `task_6_plan.md`, add `host/planning_entry.py` and `tests/test_planning_entry.py` to `### Targets`. Define `HELD_PUSH_RAISER` in `host/push_points.py`, not `host/held_push.py`: `held_push.py` imports `run_exits.py`, which imports `planning_entry.py`, so the other way is an import cycle. Have `_writer_pairs` skip a pair whose origin node is `HELD_PUSH_RAISER`, as it skips `GRAPH_CHANGE_RAISER`, and state it in the module docstring. Add cases to `test_planning_entry.py`: with an answered held-push pair and no saved walk, `P1` and `P2` resolved enters `commit_task_plan`, and `P1` open with the story index on disk enters `plan_round`, both with no pairs. Keep the task at five `**Work:**` bullets by folding this into the `push_points.py` and tests bullets. Update the place `HELD_PUSH_RAISER` is said to live in `task_7_plan.md`'s `**Depends on:**`.

2. **`task_5_plan.md` — moving `WORKFLOWS_DIRECTORY` leaves its mirror undeclared in the owning header**
   `cli/src/remote/githubActions.ts`'s header (**Shell, YAML and Python mirrors that must agree byte for byte.**) declares `devscene-flow-host/src/devscene_flow_host/host/end_of_run_step.py` as the file mirroring `WORKFLOWS_DIR` as `WORKFLOWS_DIRECTORY`. Task 5 moves the constant to `records/git_tracked.py`, and no task edits that header. `.claude/context/cli.md` permits a Python copy "only where that module's header declares it as a mirror", and `.claude/context/conventions.md` calls a mirror the owning header does not declare a defect.
   **Raised against:** "add `WORKFLOWS_DIRECTORY: Final = ".github/workflows"`, moved here from `end_of_run_step.py` with its mirror comment"
   **Must hold:** after the branch, the header of `cli/src/remote/githubActions.ts` names the file that defines `WORKFLOWS_DIRECTORY` and what reads it.
   **Class:** Broken contract
   **Failure:** If the implementer moves the constant as Task 5 says, then `records/git_tracked.py` holds a copy of `WORKFLOWS_DIR` that the owning header does not declare, and the header points at `host/end_of_run_step.py`, which no longer defines it.
   **Fix:** Add the header edit to a `cli` task, since Task 5 is single-layer. In `task_1_plan.md`, add `cli/src/remote/githubActions.ts` (its header comment only) to `### Targets`, and extend the `devscene-run.yml` comment bullet: the header names `devscene-flow-host/src/devscene_flow_host/records/git_tracked.py` as the mirror, for the end-of-run step's put-back and the flow host's read of unpushed workflow files. Say there that Task 5 moves the constant, and name the header edit in `task_5_plan.md`'s `**Depends on:**`.

## Should Fix
1. **Story index → `## Scope register` — the derivation misses sites the branch changes.** Every line the stated command prints lies in a row. It does not reach these descriptive sites, which the new park, the new `held:` rule or the new `paused` / `unfinished` case make incomplete:
   - `docs/watcher.md`: the `paused` row of the status table; `### Script-driven planning` (the task-run sequence and the exit table's row `3`); `## 4. Pausing, parking and the usage gate`, the paragraph opening *"Parking is the same shape, on a different file."*
   - `devscene-flow-host/README.md`: **How the run ends.** and the exit-status table of `## The command line`.
   - `docs/flow-graph-walker.md` → `### The end-of-run checks — a step after the phase table`, the bullet opening *"A finished ledger relaunches the driver when the main checkout configures a check"*.

   Tasks 12 and 14 already edit some of these without a row; the `paused` row, **How the run ends.** and the `docs/flow-graph-walker.md` bullet have no task at all.
   Wider command, run read-only in this review: `git grep -nE "harness-push-refusals|supervised-only|push_held|hold-workflows|refused push|publish_landed|report_push|(changing|changes|change) a file under .\.github/workflows/|harness's push refuses|stopped: park|.held:. line|any kind but .park.|other than a park over a finished ledger" -- "*.md" ":!harness-runs/**" ":!docs/**research**" ":!examples/**"`. Its further hits need rows too, most of them `no-change`.
2. **`task_1_plan.md` — `push-branch.sh`'s header would contradict the new fetch.** **WHAT IT NEVER DOES** says the script "never fetches or rebases". The header bullet of Task 1 does not list that sentence. It should say the one fetch refreshes the remote-tracking ref before the workflow files are judged, and that a push that lost a race is still never fetched and retried.

## Incidental findings (not gating)
- `devscene-flow-host/tests/docs_catalog_drive_run.py`'s fake commit wrapper always prints `pushed: yes` and reads its arguments in its own way. Task 11 names only `fix_plan_drive_run.py`'s wrapper as needing `--hold-workflows`; check that the docs fake takes the flag as well.
