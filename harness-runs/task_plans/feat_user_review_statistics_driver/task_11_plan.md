### Task 11 — Hold the round's statistics graph to the user-review core

**Goal:** Put the new graph under the agreement checks every shipped graph passes, and hold the driver's copies of the user-review core's D.1 literals to the core.

**Depends on:**

- Task 1, the graph `cli/templates/scripts/flows/user_review_branch_statistics.graph.json`, its `write` node citing `instructions/user_review_fixes_instructions_core.md → ## Phase D — Done → ### D.1 Update the branch-statistics file (post-user-review)`, with heartbeat `[D · statistics · iter {iteration}] → statistics-plan-writer`.
- Task 5, which leaves that heading with one fenced block, the prompt `Update branch statistics. Branch: <branch>. Story index: <state_dir>/story_plans/<branch>_story_plan.md. User reviews: all <state_dir>/user_reviews/<branch>_review*.md. Output: <state_dir>/branch_statistics/<branch>/statistics.md.`, and the inline heartbeat `[D · statistics] → statistics-plan-writer  (#<total_dispatches>)`.
- Task 9, `host/statistics_step.py` → `STATISTICS_FUNCTIONS` (binding `commit_statistics` and `tick_statistics`), `STATISTICS_UPDATE_ARTIFACT` and `statistics_path`.
- Task 10, `host/review_statistics_flow.py` → `REVIEW_STATISTICS_FLOW`, the flow name's one owner: a leaf module importing nothing from `devscene_flow_host`. `tests/core_agreement.py` imports the name from there, never from `host/review_statistics_run.py`.

**Where this task stops.** Check 15 `phase-table` runs over `PHASE_TABLES`, which gains the row in Task 13. That task owns `tests/test_core_agreement.py` and updates its real-graph table and its table-shape cases there. Check 14 needs no change: `_OWED_PARK` is keyed by function name, and `tick_statistics` is already owed its `landed_wrong` park.

### Targets

- `devscene-flow-host/tests/core_agreement.py`
- `devscene-flow-host/tests/test_review_statistics_agreement.py` (new)

**Work:**

- [ ] **The tables.** `from devscene_flow_host.host.review_statistics_flow import REVIEW_STATISTICS_FLOW`. `CORE_FOR_FLOW` gives `REVIEW_STATISTICS_FLOW` the core `plugin/instructions/user_review_fixes_instructions_core.md`, and `_FUNCTION_TABLES` gives it `STATISTICS_FUNCTIONS`. The module docstring names the graph in its opening rule and in check 11's list.
- [ ] **`test_review_statistics_agreement.py`**, a source guard with the header rule `tests/test_statistics_agreement.py` uses. One case runs `core_agreement_violations` over the real graph and finds nothing. Each other check also runs once on a copy under `tmp_path` with one literal changed, so none can pass vacuously:
  - the graph's `write` heartbeat is D.1's inline one, less its ` (#<total_dispatches>)` suffix and the graph's ` · iter {iteration}` tag;
  - `write` sends `not_written` and `error`, and `commit` sends `not_committed`, to `tick`, and none of the three is a binding edge;
  - the `Output:` path of D.1's prompt, with its placeholders filled, is `statistics_path`'s;
  - D.1's prompt carries `User reviews: all <state_dir>/user_reviews/<branch>_review*.md`;
  - `STATISTICS_UPDATE_ARTIFACT` is a kind in `cli/templates/scripts/lib/unit-commit-lib.sh` → `ucl_artifact` whose subject is `chore: Update branch statistics for $branch`;
  - the `cause` field the executor reads is declared by the `not_written` variant of `plugin/schemas/statistics-plan-writer.return.json`.
- [ ] **No tree guard.** The new test reads fixed files only, so it owes no `treeGuards` entry.
  - **Deviations from plan:** The plan writes the heartbeat suffix as ` (#<total_dispatches>)` with one space; D.1 in `plugin/instructions/user_review_fixes_instructions_core.md` carries two (`statistics-plan-writer  (#<total_dispatches>)`), as `tests/test_statistics_agreement.py` → `_DISPATCH_SUFFIX` does. Implemented with two.
  - **Deviations from plan:** `tests/test_core_agreement.py` imports the edited `tests/core_agreement.py`. This unit did not create or edit that test file, so it did not run it (`unit_loop_core.md` → `## The test-run rule` point 1): deferred to the Run gates phase. The new test's real-graph case runs `core_agreement_violations` over the new graph and passes.

**Verification:**

- `tests/test_review_statistics_agreement.py` passes.
- Each planted case fails its check for the stated literal only.
