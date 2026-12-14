### Task 17 — Record the Phase D decisions and the 2026-12-13 driver walks in `docs/flow-graph-walker.md`

**Goal:** Add the dated record of this branch's decisions, and take off the owed list the two real-run checks that a run has since shown.

**Depends on:**

- Task 3, the five entries `Dd`, `Ds`, `Do`, `Dc`, `D` and what resolves them.
- Task 8, the watcher's ready test, which now also takes `Ds`.
- Task 13, the row `STATISTICS_PHASE`: the flow `task_branch_statistics`, owning `Ds`, narrating `[stats-drive] `.

**Where this task stops.** Dated **Decision** and **Changed** paragraphs are records of their day: add new ones after them and edit none. Record no figure, neither time, cost nor count of tokens.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] **A new section, `### Phase D — the branch statistics row`,** after `### Phase G — the Run gates row`, opening with a dated **Decision** for `feat_phase_d_statistics_driver`. Each point has its **Reason:**
  - five entries instead of one, `D` last, because a pause in Phase D repeated every step;
  - the driver owns `Ds` alone, and hands off at `Dd` or `Do`;
  - a step that failed is ticked with its cause logged and never retried, because none of these steps may block the run;
  - so a refused statistics commit is an outcome of its own and goes to the tick, while a refused tick parks, because an entry nobody can tick would repeat the step;
  - the push rides the commit call, so nothing is left to do after the tick;
  - no fallback for a ledger created before this change.

  End with a **Not yet run.** paragraph: no real run has walked the row; the flow host's suites hold it with the agent runner stubbed.
- [ ] **The two dated lists.** Add a **Changed** paragraph after the last one under **The phase table.** (eight rows) and after the last one of the ready test (`Ds` taken, and the new off reason quoted from `cli/templates/scripts/autonomous-watcher.sh`).
- [ ] **Phase G's Not yet run.** paragraph. Its second sentence no longer says that no run walked G.2 or G.3 on the driver. Record the *Fix run analytics driver time* run (`fix_run_analytics_driver_time`, PR #605) of 2026-12-13, as this branch's task prompt reports it:
  - Round 1 failed. The driver wrote and committed a test fix plan with nothing fixable, and parked. After the answer it rewrote the plan in answer mode.
  - Round 2 failed. Its plan was revised once after the architecture review and committed. Its one finding was closed as already passing, with no code change.
  - Round 3 passed on the driver.

  Evidence: `harness-runs/clarification_digests/fix_run_analytics_driver_time.md`, and `harness-runs/test_fix_plans/fix_run_analytics_driver_time_task_round_1.md` and `fix_run_analytics_driver_time_task_round_2.md`. Remove from the owed list only the driver walk of G.2 and G.3 and the `fixable: 0` park answered in answer mode. A round-cap park raised by the driver and every other owed check stay.
- [ ] **A2's Not yet run.** paragraph, under `### Phases A1.5 and A2 — the implemented-branch review rows`. The same run walked A2's `FAIL` path on the driver. Evidence: `harness-runs/architecture_branch_reviews/fix_run_analytics_driver_time_arch_review.md`, its one finding `[x]`. Remove that path from *"Still unwalked on a real run"* and keep the rest.

**Verification:**

- `git diff docs/flow-graph-walker.md` shows no edit inside an existing dated **Decision** or **Changed** paragraph.
- Each evidence path named is tracked: `git ls-files` prints it.
- The Phase G owed list still names the round-cap park.

**Deviations from plan:**

- The **Not yet run.** paragraph under `### Phases B and C — the branch review row` also listed A2's `FAIL` path as still unwalked. The plan names only the two other paragraphs, but the story index's derivation entry D4 reaches this one by its own decision rule, so that one item was removed there too. Nothing else in the paragraph changed.
- The Phase G owed list joined the G.2 and G.3 walk to *"then the plan's findings fixed and the next round's gates run on the driver"*. The run closed its one finding as already passing, so it did not show a fix with a code change. That part stays owed, reworded to stand alone.
- **Assumption:** the new **Decision** and **Changed** paragraphs are dated 2026-12-14, the day they were written, because the plan gives no date for them. Reversible: only the dates would change.
