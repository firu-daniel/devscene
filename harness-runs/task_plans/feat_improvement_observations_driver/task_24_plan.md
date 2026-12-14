### Task 24 — Record the decisions and the 2026-12-14 gate rounds in `docs/flow-graph-walker.md`

**Goal:** Add the dated record of this branch's decisions, and take off the owed list the one real-run check that a run has since shown.

**Depends on:**

- Task 2, the unit commit that leaves the observations file out.
- Tasks 8 and 11, the file written at each change and the record beside the run log.
- Task 14, the watcher's ready test, which now also takes `Do`, and its off reason.
- Task 16, the four derived conditions; Tasks 10 and 12, the two recorded when they happen.
- Task 20, `OBSERVATIONS_PHASE`: the flow `task_improvement_observations`, owning `Do`, narrating `[obs-drive] `.

**Where this task stops.** Dated **Decision** and **Changed** paragraphs are records of their day: add new ones after them and edit none. Record no figure, neither time, cost nor count of tokens.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] **A new section, `### Phase D — the improvement observations row`,** after `### Phase D — the branch statistics row`, opening with a dated **Decision** for `feat_improvement_observations_driver`. Each point has its **Reason:**
  - the file is written at each change and committed when the drive ends, not after each node, so a kill loses nothing and the branch gains no commit per node;
  - the uncommitted text is also kept beside the run log, because the stall watchdog's reset discards an uncommitted change to a tracked file; a GitHub job killed mid-drive still loses it, which is accepted;
  - a unit commit leaves the file out, because it would otherwise count as the unit's work;
  - the closing step dispatches no agent and reports counted conditions only, and the three that need judgement stay the engine session's;
  - a failed write or commit is logged and ticked, and only a refused tick parks;
  - refused calls are one entry per drive with a count per agent.

  State the hand-off, `Dc` after a `pass`, and that it supersedes the one the statistics section records. End with a **Not yet run.** paragraph: no real run has walked the row.
- [ ] **The two dated lists.** Add a **Changed** paragraph after the last one under **The phase table.** (nine rows), and after the last one of the ready test (`Do` taken, with the new off reason quoted from `cli/templates/scripts/autonomous-watcher.sh`).
- [ ] **Phase G's Not yet run. paragraph.** Record the *Feat phase d statistics driver* run (`feat_phase_d_statistics_driver`, PR #608) of 2026-12-14, as this branch's task prompt reports it: it was the first where the driver fixed failing tests with committed changes. Gate round 1 failed, its two findings were each fixed in a test file, and round 2 passed. Evidence: `harness-runs/test_fix_plans/feat_phase_d_statistics_driver_task_round_1.md`, its two entries `[x]`, and its `finding_1.md` and `finding_2.md`. Remove from the owed list only the finding fixed on the driver with a code change and the next round's gates after it. Correct the opening sentence, which says the *Fix run analytics driver time* run alone walked G.2 and G.3 on the driver.

**Verification:**

- `git diff docs/flow-graph-walker.md` shows no edit inside an existing dated **Decision** or **Changed** paragraph.
- Each evidence path named is tracked: `git ls-files` prints it.
- The Phase G owed list still names the round-cap park and the PAUSE and `bwrap` checks.
