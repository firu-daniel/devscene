### Task 3 — Derive the round's paths, answer pairs and `MAX_GATE_ROUNDS` from the tree

**Goal:** Give the flow host every per-round value G.2 and G.3 need, all derived from the tree: the round's findings folder, review folder and log path; the round cap; and, on G.0's pending-answer arm, the answer pairs to deliver. Nothing about the round is carried in memory.

**Where this layer stops.** Records readers return values and decide nothing (`.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`). This task does not render a prompt (**Task 4**), write a park (**Task 5**) or route a walk (**Task 6**). It changes no arm `resolve_gate_round` already derives: the arm rules stay exactly as its docstring states.

### Targets

- `devscene-flow-host/src/devscene_flow_host/records/test_fix_plans.py` — two path functions.
- `devscene-flow-host/src/devscene_flow_host/records/gate_lane.py` — the round's log path.
- `devscene-flow-host/src/devscene_flow_host/host/gate_rounds.py` — `MAX_GATE_ROUNDS` and `GateRound.pairs`.
- `devscene-flow-host/tests/test_test_fix_plans.py`, `devscene-flow-host/tests/test_gate_lane.py`, `devscene-flow-host/tests/test_gate_rounds.py` — their cases.

**The contract this task produces** (consumed by Tasks 4, 5, 6, 7, 8 and 9 under exactly these names):

- `records/test_fix_plans.py` → `test_fix_findings_dir(state_dir, branch, gate_key, j) -> str` = `<state_dir>/test_fix_plans/<branch>_<gate_key>_round_<j>/` and `test_fix_review_folder(state_dir, branch, gate_key, j) -> str` = `<state_dir>/test_fix_plan_reviews/<branch>_<gate_key>_round_<j>/`. Both are repo-relative POSIX strings with a trailing `/`, matching the core's `## Setup` step 2 cells for `<test_fix_findings_dir>` and `<test_fix_review_folder>`. The new directory name `test_fix_plan_reviews` is a module `Final`.
- `records/gate_lane.py` → `gate_log_path(state_dir, branch, gate_key, j) -> str`: the repo-relative log path the wrapper writes for label `gate_label(gate_key, j)`, `<state_dir>/test_run_logs/<sanitized branch>/<gate_key>_round_<j>.log`, where the sanitized branch is `<branch>` with every `/` replaced by `-`. Build it from the same directory `gate_lane_dir` resolves, never from a second spelling of `LANE_DIRECTORY` or the sanitisation.
- `host/gate_rounds.py` → `MAX_GATE_ROUNDS: Final = 5`, and `GateRound.pairs: tuple[ReviewParkPair, ...] = ()` (`records/review_park.py` → `ReviewParkPair`, `index` the `<n>`, `question` and `answer` repo-relative). It is filled only when the arm is `answer`: one pair per question path `pairs_naming` yields for the index's repo-relative path, its `answer` the sibling `answer_<n>.md` in the same directory, ascending by `<n>`. Every other arm leaves it `()`.

**Work:**

- [ ] `records/test_fix_plans.py`: add `test_fix_findings_dir` and `test_fix_review_folder` beside `test_fix_plan_path`, built from the same `PurePosixPath` pieces. Extend the docstring's rule to name the two `## Setup` cells they read as.
- [ ] `records/gate_lane.py`: add `gate_log_path` as specified, and name `run-test-suite.sh`'s header comment opening `THE LOG IS VERSIONED PER ROUND` as the shape it reads, in the docstring.
- [ ] `host/gate_rounds.py`: add `MAX_GATE_ROUNDS` and `GateRound.pairs` as specified. `pending()` already computes `pairs_naming`, so reuse that call's result for the `answer` arm rather than reading twice. State in the docstring's rule what `pairs` holds and that it is `()` off the `answer` arm. Keep `TASK_GATE_KEY` and every arm unchanged.
- [ ] Tests, each with literal expected values written from the rules (`.claude/context/devscene-flow-host.md` → `## Tests — what "done" means here`), records planted under `tmp_path`:
  - `test_test_fix_plans.py`: both path functions for a branch with a `/` and one without.
  - `test_gate_lane.py`: `gate_log_path` for a branch with a `/` gives the `-` form.
  - `test_gate_rounds.py`: the `answer` arm returns two pairs, one at the top level and one under `answered/`, ascending by `<n>`, with each answer path the sibling. The `run` and `fix` arms return `()`. A regression case models `harness-runs/test_fix_plans/feat_macos_run_gates_sandbox_task_round_1.md`, closed by hand: a tracked round-1 index with a `## Superseded` section, its two readiness entries `[x]`, and a `Park answer consumed:` line, its pair present. It is complete, so the round is 2 with arm `run`. A driver G.0 must keep accepting a hand-closed index.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_gate_rounds.py`, then `tests/test_test_fix_plans.py` and `tests/test_gate_lane.py` in the same form, each pass.
- `git grep -n '"test_run_logs"\|replace("/", "-")' -- devscene-flow-host/src` shows the log directory and sanitisation spelled only where `records/gate_lane.py` already spelled them.
