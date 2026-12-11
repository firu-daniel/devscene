### Task 17 — Record the test fix plan on the driver in `docs/flow-graph-walker.md` and `docs/watcher.md`

**Goal:** Two documents of record should say what this branch changed and why:
- `docs/flow-graph-walker.md` gets a dated decision for G.2 and G.3 moving onto the run driver, a dated note on what the time check now budgets, and the real-run checks now owed;
- `docs/watcher.md`'s driver sequence says the Run gates row now dispatches sessions and where the engine session starts.

**Depends on:** Tasks 1–15. The facts this records, each with its owning file:
- The graph `cli/templates/scripts/flows/task_run_gates.graph.json` gains:
  - the dispatch nodes `write`, `answer` and `revise` (`test-fix-plan-writer`) and `gate` (`architecture-reviewer`), with an `iteration` cap of 5;
  - the function nodes `commit_plan` (`commit_fix_plan`), `plan_push` and `route` (`route_fix_plan`, outcomes `fix`, `rerun`, `unfixable`).
- `gates` routes `failed` to `write` and `capped` to the hand-off. `resolve`'s `answer` arm routes to `answer`.
- The prompts are `devscene-flow-host/src/devscene_flow_host/host/gate_templates/`'s, held to G.2 by `devscene-flow-host/tests/test_run_gates_agreement.py`.
- The parks are `host/gate_parks.py`'s, raised as `Phase G test-fix-plan-writer (Run gates, round <j>)` or `Phase G architecture-reviewer gate (Run gates, round <j>)`. They name the index only under the clause and on `unfixable`.
- An unanswered G.2 park keeps the row parked (`host/run_gates_run.py`).
- Answer-mode pairs are consumed only when G.3's commit lands.
- An untracked draft is removed before `write` (`host/fix_plan_executor.py`).

**Where this layer stops.** Documents of record only. Record no wall-clock figure, and nothing a run of this branch measured inside its own session (`harness-runs/lessons.md` → *"A wall-clock figure in a document of record is never one a run measured inside its own session"*). A dated record already written is kept as written, and the change goes in a new dated paragraph after it.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] **`docs/flow-graph-walker.md` → `### Phase G — the Run gates row`.** After the **Changed 2026-12-10 (`feat_macos_run_gates_sandbox`)** paragraph, add **Decision 2026-12-11 (`feat_test_fix_plan_on_driver`).** Give each bullet a **Reason:**:
  - **G.2 and G.3 move into the same row, not a new one.** No ledger entry is added, so the watcher's `PLANNING_DRIVER_REVIEW_ENTRIES` is unchanged. The user-review engine's `RG` will reuse the row under its own `<gate_key>`.
  - **The prompts are package data held to the core.** G.2's heading carries four fenced blocks, so no node can cut one through `promptSource`.
  - **The committed index routes**: `fix`, `rerun` or `unfixable`, since only the committed text tells a no-code answer from a plan with nothing fixable.
  - **The hand-off is now `G` only on open entries**, G.0's `fix` arm, `in-session` and the cap. The cap's escalation naming every round's log stays the engine session's until **Test fix loop on the driver**.
  - **An unanswered G.2 park runs nothing.** A park is left only by its answer.
  - **An untracked draft is removed before `write`.** A stale finding file would otherwise ride G.3's commit.
- [ ] **The same section's real-run record.** After its **Not yet run.** paragraph, add a dated **Changed 2026-12-11** paragraph. It names the routes now owed by hand from a real run, each recorded when a real run shows it: a `fail` whose plan the driver writes, gates and commits before handing off at `G`; a `fixable: 0` park raised by the driver and answered; and an answer-mode re-run. Keep the existing paragraph's text.
- [ ] **The time-check record.** After **Changed 2026-12-09 (`feat_run_gates_round_driver`).** under `### The boundary time check and the per-entry loop`, add a dated **Changed 2026-12-11** paragraph: the Run gates row's writer and gate dispatches are now budgeted, with only the gate round exempt.
- [ ] **`docs/watcher.md` → **The sequence: the driver, then the engine session, in one launch subshell.****
  - Replace *"the Run gates row has none"* with the Run gates row's G.2 sessions.
  - After *"Otherwise it starts at `D` after a passing gate round, and at `G` after any other."*, say that it starts at `G` when the driver committed a test fix plan with open entries, or on `in-session`, the round cap or G.0's `fix` arm.
  - Leave **When a launch takes it.** and its off-reason unchanged, since `G` is already in `PLANNING_DRIVER_REVIEW_ENTRIES`.

**Verification:**

- `git grep -n -F "the Run gates row has none" -- docs/watcher.md` prints nothing.
- `git grep -n -F "feat_test_fix_plan_on_driver" -- docs/flow-graph-walker.md` finds the decision and both **Changed 2026-12-11** paragraphs.
- No earlier dated paragraph changed (`git diff docs/flow-graph-walker.md` shows additions only).
- Every module path and symbol the new text names exists in the tree. Grep each.

**Deviations from plan:**
- **Assumption:** The plan's six Decision bullets were written as given, plus a seventh, **The parks are `host/gate_parks.py` → `gate_park`'s**. It records the park raisers, where the index is named, and when an answer is consumed, all facts the plan's **Depends on** lists. Its reason is taken from the `host/gate_parks.py` and `host/run_gates_run.py` module docstrings. Reversible: delete the bullet.
- Catch-all dispatch: only `.claude/context/conventions.md` was read. The other layers' conventions documents were not, because every file changed is under `docs/`, which belongs to the `general` layer.
