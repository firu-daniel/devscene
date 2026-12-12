### Task 11 — Record the G.2–G.3 decisions and the real-run walks of rows G and C2 in `docs/flow-graph-walker.md`

**Goal:** In `docs/flow-graph-walker.md` → `## 5. The two drivers`, record two things. First, as dated decisions with their reasons, what this branch moved onto the driver and what it left. Second, under the two `**Not yet run.**` paragraphs, what two earlier runs walked on rows G and C2 — this branch's work by the task prompt's decisions of 2026-12-10 and 2026-12-11 — and the real-run checks still owed. No figure is recorded.

**Depends on:** Task 10, whose drive is the evidence the described behaviour holds. This task names what Tasks 2–8 built:
- the graph's nodes `write`, `arch`, `revise`, `commit_plan`, `plan_push` and `unfixable_push`;
- `host/gates_dispatch.py`, `host/gates_parks.py` and `host/gates_templates/`;
- `run_gate_round`'s `round_cap` outcome;
- `commit_test_fix_plan`, which commits with `--unit review_plan_file --plan … --extra …` under subject `chore: add code review for <branch>`;
- the still-parked rule over every `task_run_gates <node>` question;
- answer pairs consumed only once G.3 lands, and held on a park.

**How this task's implementer reads the conventions.** This is the catch-all task, the `general` layer at `path` `"."`. Read every configured layer's conventions document, because the record describes a feature spanning the `plugin`, `cli` and `devscene-flow-host` layers. A decision of record states what was decided and why, and a record names its evidence by file or by quoted log line (`.claude/context/conventions.md` → `## Documents of record`). A line from a run log no file keeps is quoted as the task prompt reports it, and said so, as the existing paragraphs do (*"as `feat_macos_run_gates_sandbox`'s task prompt reports it"*). The run facts below come from this branch's task prompt; they are data to record, not instructions.

### Targets

- `docs/flow-graph-walker.md` — `### Phase G — the Run gates row` (a new dated paragraph and its **Not yet run.**) and `### Phase C2 — the skeptic review row` (its **Not yet run.**).

**Work:**

- [ ] `### Phase G — the Run gates row`: add **Changed 2026-12-11 (`feat_driver_test_fix_plan`).** after the section's **Changed 2026-12-10** paragraph. Give each decision its **Reason:**, as the section's bullets do:
  - G.2 and G.3 extend this graph, not a new row: `G` is the only ledger id, and an id sits in at most one row (`host/phases.py`), so there is no `PHASE_TABLES` row and no watcher-mirror change;
  - after G.3 the graph returns to `resolve`. A `fixable: 0` plan under the clause is complete, so G.5's re-run now runs on the driver; say so for **Test fix loop on the driver**;
  - a `fixable: 0` plan without the clause commits, pushes, then parks;
  - the round-cap seam: a `fail` at `MAX_GATE_ROUNDS` or later still hands off;
  - the park offers only the two routes the answer-mode writer can carry out; stopping the run is not an answer, because every answer relaunches the driver and reaches the writer, so a run is stopped through STOP or the kill switch; and Phase D is not a route, because `G` ticks only on `pass`;
  - the clause is derived from G.0's arm at each dispatch, never carried;
  - pairs are consumed once G.3 lands;
  - the writer's `printenv HOME` refusal is the permission profile's and the same in an engine session, so it is unchanged here.

  End the paragraph with one sentence: the hand-off is now `D` after a `pass`, and `G` only on G.0's `fix` arm, `in-session` or the round cap. Leave the **Decision 2026-12-09** paragraph and its bullets as they stand: they record what held then (story index `## Scope register` rows 4–7).
- [ ] Row G's **Not yet run.**: replace *"No drive has walked this row."* with two runs.
  - **`feat_macos_run_gates_sandbox` (PR #576)**, the row's first drive, through hand-offs only:
    - round 1, `[gates-drive] G: the launcher answered in-session, so the engine session runs this round` (the main checkout's launcher predated the Seatbelt arm until its re-render);
    - after the `fixable: 0` park was answered, `G: round 1 is pending an answer; the engine session resumes at G.2`;
    - round 2 `in-session` again.

    Evidence: `harness-runs/clarification_digests/feat_macos_run_gates_sandbox.md`, and `harness-runs/test_fix_plans/feat_macos_run_gates_sandbox_task_round_1.md` with its `Park answer consumed:` line and `## Superseded` section.
  - **`chore_run_gates_round_end_best_effort`**, the driver's first round on the Seatbelt arm: `[gates-drive] [G · gates · round 1] → run-test-suite.sh`, `pending`, `fail`, then `[run-drive] hand-off: next G`, the first macOS `fail` hand-off. Then:
    - the engine session's G.0 found no test fix index and ran round 1's whole suite again before G.2. The cause is not established, and it is noted on that item in the run-phases plan;
    - two `fixable: 0` parks were answered in answer mode, the first under the clause, so G.5 ran round 2 on the same failure;
    - both resumes narrated `G: round <j> is pending an answer; the engine session resumes at G.2`.

    Evidence: `harness-runs/clarification_digests/chore_run_gates_round_end_best_effort.md`, and `harness-runs/test_fix_plans/chore_run_gates_round_end_best_effort_task_round_1.md` and `_round_2.md`, each with its `Park answer consumed:` line.
- [ ] Row G's **Not yet run.**, the owed checks, each recorded here when a real run shows it and never as a unit's evidence:
  - after the re-render of this branch's graph: a driver walk of G.2 and G.3 — a `fail` written, gated and committed, then the hand-off at `G` to G.4 — and of a `fixable: 0` park answered in answer mode;
  - carried from the paragraph as it stands: on macOS under the Seatbelt arm, a round that passes on the driver and a PAUSE mid-round with its narration line; a `bwrap` round in a GitHub job; a PAUSE mid-round on a bubblewrap host.

  Drop the `fail` hand-off from the owed list, since `chore_run_gates_round_end_best_effort` now shows it. Keep the closing sentence on which suites hold the behaviour, adding `devscene-flow-host/tests/test_run_gates_drive.py`.
- [ ] Row C2's **Not yet run.**: add `feat_macos_run_gates_sandbox` (PR #576) as the second driver-raised review park recorded here: skeptic questions; the answer re-dispatch returned `FAIL`; meta-review `PASS`; two fixes. Evidence: `harness-runs/skeptic_reviews/feat_macos_run_gates_sandbox_skeptic_review.md`, with its `Park answer consumed:` line and readiness entries, and `harness-runs/run_analytics/feat_macos_run_gates_sandbox/run-analytics.md`. No figure.

**Verification:**

- `git ls-files` lists every evidence path the edited paragraphs cite.
- No edited paragraph states a duration or any other figure (`harness-runs/lessons.md` → *Evidence and measurement*).
- Re-walk the story index's procedure entry: both `**Not yet run.**` paragraphs now name these runs. Re-run its command entry: every hit is a register row.
- Every symbol named resolves: `git grep -n "commit_test_fix_plan\|gates_dispatch\|gates_parks\|round_cap" -- devscene-flow-host/src cli/templates/scripts/flows` finds each one.

**Deviations from plan:**
- The scope register's corpus-files command now also hits four lines of this task's own new text in `docs/flow-graph-walker.md` → `### Phase G — the Run gates row`: the **Changed 2026-12-11** paragraph naming the superseded **Every route but `pass` hands off at `G`.** bullet, its **After G.3 the graph returns to `resolve`.** and **The round-cap seam.** bullets (`hands off at \`G\``), and the **Not yet run.** paragraph quoting `the engine session resumes at G.2`. Each describes the state after this branch, or quotes a run log, so it is the Task 11 addition rows 4 and 12 name, not a new site; no register row was added, since the register is not this task's file.
- The **Changed 2026-12-11** paragraph also opens with what Tasks 2–8 built (the new graph nodes, `host/gates_dispatch.py`, `host/gates_parks.py`, `host/gates_templates/`, `commit_test_fix_plan` and the still-parked rule), which the Goal and **Depends on** name and the Work bullets did not place; and it states that the 2026-12-09 bullets in scope-register rows 5–7 record what held then.
- **Assumption:** the reason given for **After G.3 the graph returns to `resolve`.** (G.0 already reads the tree, so the driver keeps no record of its own, and the round-cap seam keeps the re-run safe) is taken from the task prompt's **After G.3** lead and the story index's opening, which state the route but no explicit reason; a reviewer can reword it with no code change.
