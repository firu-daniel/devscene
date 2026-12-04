# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **A resumed pre-branch planning run whose ledger carries `P2` `[-]` with `phases.qa` true reaches a P2 flip that can never succeed** — the story index (`chore_remove_run_mode_story_plan.md`) and `task_1_plan.md`
   The index's `## Context` says a paused run keeps its skips because "Its `[-]` entries stay resolved". It also lists "a run paused before this branch resumes after it with its `[-]` entries intact" among the owed real-run checks. The planning walk never reads `P2`'s mark, though.
   - Task 1 deletes the `ui_writer` skip `run_mode_skips_qa`, leaving only `phase_qa_off`. So with `phases.qa` true the walker dispatches `ui-tests-plan-writer` even when the ledger already holds `- [-] P2.`, which a pre-branch run-mode `qa` skip seeded.
   - On the reviewer's `PASS` the graph routes to `commit_ui_test_plan` with `args.flip: "P2"` (`cli/templates/scripts/flows/task_plan_writing.graph.json` → `nodes.commit_ui_test_plan`). That function commits through `commit-on-branch.sh ui-test-plan --flip P2` (`devscene-flow-host/src/devscene_flow_host/host/planning_functions.py` module docstring).
   - That script refuses a `[-]` entry: `"…--flip $opt_flip: $opt_flip is [-] in $ledger_rel — a skipped entry is never flipped"` (`cli/templates/scripts/commit-on-branch.sh`, the `ledger_state = skipped` branch).
   - The node's `error` edge is `{ "binding": "<ask>", "resume": "commit_ui_test_plan" }`, so every answer re-runs the same refused commit.
   - `flip_p2_no_ui` (the `no_ui` path) also routes a `[-]` `P2` into a `ledger-flip --entry P2` commit, and no task checks that path.

   Task 1's new UI case plants only the `## Run mode` block lines (`plantLedger(dir, BRANCH, { legacySkipped: 'qa' })`) and no `- [-] P2.` entry, so it cannot catch this. Task 14 assumes a `P2` `[-]` with qa on reaches the hand-off as "seeded-skipped", but no task makes the walk get there.
   **Raised against:** "Its `[-]` entries stay resolved, because seeding is the only act that resolves a `[-]` … That is how a paused run keeps its skips." / Task 1: "Delete the three `skip` entries whose `when` names one of them: under `business_parity_review`, `architecture_review` and `ui_writer`."
   **Must hold:** The plan says what the planning walk does when it resumes a pre-branch ledger whose `P2` is already `[-]` while `phases.qa` is true. Whichever task owns that behaviour makes the walk finish the planning loop without ever asking `commit-on-branch.sh` to flip a `[-]` `P2`. Its verification plants a ledger that holds `- [-] P2.` and pins the result.
   **Class:** Wrong build
   **Failure:** If the run driver resumes a planning run paused before this branch, whose ledger was seeded `- [-] P2.` by a run-mode `qa` skip while `phases.qa` is true, then the walker dispatches `ui-tests-plan-writer` and, on the reviewer's `PASS`, `commit_ui_test_plan` fails with "P2 is [-] … a skipped entry is never flipped". The run parks at `<ask>` resuming the same node, and every resume refuses the same way.
   **Fix:** Pick one route and record it in the index's `## Context` (What stays, and why) and in the owning task file. Two options:
   - **(a)** Have the planning graph keep a ledger-backed skip for `ui_writer` when `P2` is already resolved. This means a `cli` task in `task_1_plan.md` adds the skip entry and its predicate, and a `devscene-flow-host` task (`task_13_plan.md`) answers it from `records/ledger.py` → `read_ledger_entries`, rather than dropping every ledger read.
   - **(b)** Make the P2 commit points treat an already-`[-]` `P2` as resolved without a flip. That is a separate `cli` task owning `commit-on-branch.sh` / `unit-commit-lib.sh`, plus the `flip_p2_no_ui` path.

   Either way, add a case to the owning task's suite, e.g. `cli/test/flow-walker-ui-and-reentry.test.mjs` in Task 1, that plants `- [-] P2.` beside the legacy block lines with `qa: true` and asserts the walk reaches `commit_task_plan` with no refused P2 flip.

## Should Fix
- **`task_15_plan.md`** — "Remove any import (`Literal`) the deletions leave unused" names `Literal` as the example, but `records/ledger.py` still uses `Literal` in `PlanningMark` and `LedgerMark`. The conditional keeps the instruction correct, but the example points the implementer at an import that must stay.

## Nice to Have
- **`task_13_plan.md`** — once the host stops reading the ledger, `HarnessPredicateHost(repo_root, branch)` no longer uses `branch`. Say whether the parameter stays for signature stability, or drop it in the same edit.
- **The story index** — the one task out of layer order (Task 10, `cli` after the `plugin` tasks) is argued well in `## Context` → **Ordering**. The readiness lead paragraph could name it inline too, so the walker of the list sees the exception without opening Context.
