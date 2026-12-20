### Task 4 — Commit the lessons, the draft, each review round and the finished fix plan

**Goal:** Implement the fix-planning graph's five functions, so that each piece of work lands in its own commit and carries its ledger tick.

**Depends on:**

- Task 2, whose graph names the functions `commit_lessons`, `commit_fix_plan_draft`, `commit_fix_plan_round`, `commit_fix_plan` and `push_branch`, and gives `args.flip` `R1` at `commit_round_pass` and `R2` at `commit_fix_plan`.
- Task 3, which adds `FIX_PLANNING_ENTRIES = ("R1", "R2")` to `records/ledger.py`.

**Where this task stops.** It runs one call at a time. Walking the graph is Task 8's, and the last failed round's commit at the limit, which no node makes, is Task 7's through `commit_review_round` below.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/commit_points.py`
- `devscene-flow-host/src/devscene_flow_host/host/fix_plan_functions.py` (new)
- `devscene-flow-host/tests/test_commit_points.py`, `tests/test_fix_plan_functions.py` (new)

**Work:**

- [ ] `commit_points.py` → `commit_artifact`: add `iteration: int | None = None`, passed as `--iteration <k>` right after `--round <n>`. The wrapper's fix-plan kinds need it. Every existing call keeps its argument vector. Update the docstring's call form.
- [ ] `fix_plan_functions.py`: `FixPlanFunctions`, a GraphScene `FunctionHost`, and `FIX_PLAN_FUNCTIONS`, its name-to-outcome table. It is built with the round-bound graph (its paths and findings folders already filled, Task 5), `repo_root`, `state_dir`, `branch`, `review_round`, the main checkout's `commit_wrapper` and `push_script`, and the `Observations`. Every commit passes `push=False`; the push is `push_branch`'s.

| Function | Call |
|---|---|
| `commit_lessons` | `--artifact lessons` |
| `commit_fix_plan_draft` | `--artifact fix-plan-round-partial --round <review_round> --iteration <k>`, `<k>` one past the highest `review_<k>.md` in the two findings folders, `0` with none |
| `commit_fix_plan_round` | `--artifact fix-plan-round --round <review_round> --iteration <k>`, with `--flip <args.flip>` when given, `<k>` the number of the last `RoundPassage` in `Call.passed`; a call without one is `Failed("agent", …)` |
| `commit_fix_plan` | `--artifact fix-plan --round <review_round> --flip <args.flip>` |
| `push_branch` | `push_points.push_branch` |

- [ ] Map results with `planning_functions.py`'s `commit_failure`, `commit_outcome` and `push_outcome`; never copy them. Nothing to commit is `committed`. An `args.flip` outside `FIX_PLANNING_ENTRIES` is `Failed("agent", …)` before any effect. An unknown function is a `LookupError`.
- [ ] Export `commit_review_round(wrapper, repo_root, review_round, iteration, *, partial: bool, flip: str | None = None, push: bool)`, the one place a fix-plan round's commit is made, and use it for both round kinds here. Tasks 7 and 8 call it.
- [ ] The docstring states why the draft is committed before its review: a stop, a pause or a lost session during the review then never costs a written plan, and a plan counts as written only once it is in `HEAD`.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_fix_plan_functions.py` and `… tests/test_commit_points.py` pass.
- Cases assert the exact argument vector of each function, for round 1 and round 2, with and without a flip; a draft's number over no review file, over one gate's file and over both; exit 3, exit 4, a refusal and a commit that landed wrong; a flip of `R3` refused with no child run; and each push result.
- The existing `commit_artifact` cases pass with no edit to what they expect.

**Deviations from plan:**

- **Assumption:** a `commit_fix_plan` call that gives no `args.flip` is `Failed("agent", …)` before any effect, as a flip outside `FIX_PLANNING_ENTRIES` is. The plan states only the second case; the graph always gives `R2`, and the check is one condition in `FixPlanFunctions._run`, so it is reversible.
