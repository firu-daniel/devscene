`feat_implemented_branch_reviews` moves the two reviews of the implemented branch onto the run driver: Phase A1.5, the business-parity review, and Phase A2, the architecture review. Each becomes a row the driver walks after Phase A: one reviewer dispatch, then either a clean pass or the committed review index and a fix loop over its findings. A headless run then reaches Phase B with no orchestrator session. The two phases are one item because they have the same shape (`plan_orchestration_instructions_core.md` → `## Phase A1.5`, `## Phase A2`). This is the first row that pairs a generating review with a fix loop, so Phases B, C2, E and G copy what it settles. It is the items **Phase A1.5** and **Phase A2** in the run-phases plan (the issue *graphscene: every run phase on graphs, in build order*), merged into one. It follows *Feat phase a implementation*, which put Phase A on the driver.

**Copy into each issue** (from the run-phases plan):
- **What the phase keeps from the orchestrator:** the STOP / `AUTONOMOUS_STOP` checks, heartbeat lines, the `<escalate>` park, the PAUSE protocol and self-pause on overload (`autonomous_pause_and_ledger.md` §2), its ledger flip, and the clean-tree commit points (`plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points`).
- **What a new graph or engine row lands with:** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`. A new engine row changes the graph hash, so after its merge and re-render every paused or in-flight run parks once on the graph-change question.

## Decided

- **One dispatch per node; the work and its tick land in one commit** (decided 2026-12-01). A FAIL's index commit carries the `A1.5g` / `A2g` tick. A clean PASS writes no file and resolves both entries of its pair with no artifact behind them (`plan_orchestration_instructions_autonomous.md` → the `A1.5g` / `A2g` flip rules and *Zero-finding rounds*).
- **Stops only at a clean boundary** (decided 2026-12-01), as Phase A does. No parallel sets (decided 2026-12-05).
- **The fix half is the per-entry loop**, rows `A1.5.3` and `A2.3`, with `<per_unit_review>` off (Override F), and a `review_item` commit per finding (`unit_loop_core.md` → *Rows A1.5.3 / A2.3 / C2.4*) (decided 2026-12-07).
- **A1.5 is built in its full mode, not only skipped** (decided 2026-12-07). With `phases.parity` off, the ledger seeds `A1.5g` / `A1.5f` `[-]` and the row resolves without running anything. With it on, the row runs as Phase A2 does, against the reference implementation `parity.referenceImplPath` names, read from the run copy's own checkout (`plan_orchestration_instructions_autonomous.md` → *Reference-implementation source reads are this run copy's own*). Real behaviour is tested by hand on throwaway branches, never as a unit's evidence.
- **Phase A2 is always on**, with no `phases.architecture` switch (decided 2026-12-04).
- **Ask-vs-assume holds in semi-autonomous mode too** (decided 2026-12-07): `layer-implementer` → **Ask or assume.** stays where *Feat phase a implementation* put it. The fix implementers here apply it like any other, and the driver parks on every `blocker`.

## Leads

_Starting points from the research, not requirements. The planning session decides what holds._

- **What exists to copy** (all on `dev`): row `A`'s wiring, which is `host/loop_rows.py` → `TASK_ROW`, `host/phases.py` → `IMPLEMENTATION_PHASE`, `host/engine_run.py` → `_run_loop_row` / `_resolved`, and the generator `devscene-flow-host/tests/entry_loop_graph.py` → `entry_loop_document(…, closes_row=True)` behind `cli/templates/scripts/flows/task_implementation.graph.json`. `LoopRow` already admits `word="Finding"`, `heading_in_index=True` and `commit_unit="review_item"`.
- **A row that owns two ledger entries.** `LoopRow.ledger_entry` is one id. `flip_ledger_entry` (`host/commit_points.py`) refuses anything but `P1`–`P3` and `A`. `loop_resolved` / `decide_loop_entry` read one entry. A review row owns `*g` and `*f`. Decide whether the generate half and the fix half are one graph (a dispatch node ahead of `pick`) or two rows. The commit wrapper's `--unit review_plan_file --plan <index> --flip <id>` already ticks the ledger in the index commit.
- **The PASS route.** The reviewer writes no file on PASS, so there is no index to walk. Today `decide_loop_entry` reads the index through `records/readiness.py` → `read_readiness`, which raises a `RecordError` when the index does not exist, so a missing index needs its own route. Both entries must end resolved, and a resume that finds `*g` `[x]` with no index must not re-dispatch the reviewer.
- **The reviewer dispatch.** The dispatch block and the PASS / FAIL / blocker routing are `plan_orchestration_instructions_core.md` → `### A1.5.1` / `### A2.1`. Planning already dispatches `architecture-reviewer` (plan mode, inside a round); `host/reviewers.py` resolves a reviewer's index outside a round from `DispatchNode.findings_folder`. The paths are fixed, with no round suffix: `<state_dir>/architecture_branch_reviews/<branch>_arch_review.md` and `<state_dir>/business_parity_branch_reviews/<branch>_parity_review.md` (core `## Setup`).
- **Parity's resolved values.** `records/config.py` reads `phases.parity` but not `parity.referenceName` / `referenceImplPath`. The core binds `<reference_impl>` and `<parity_vocabulary>` for the parity reviewer and for `architecture-reviewer`'s parity reads. Check whether the fix implementers' prompts need them too, or whether their finding files carry what they need.
- **Order between the rows.** A2 runs only after A1.5 passed or was skipped (core `## Phase A2`). The phase table's order gives that.
- **Core agreement.** Check 15 holds `PHASE_TABLES` to the ledger template. The loop-dispatch check holds a loop flow to `unit_loop_core.md`. Both gain the new flows, and the core and `plugin/docs/AUTONOMOUS_FLOW.md` gain the same driver-path note Phase A got (`plan_orchestration_instructions_core.md` → `## Phase A`, its last paragraph).
- **Hand-off.** After the rows, the watcher reads `next: Bg`. The engine session enters at Phase B from the ledger.
- **First real walk of row `A`.** This branch's own run is the first to walk Phase A on the driver. *Feat phase a implementation* ran its Phase A in the engine session, because the shipped graph reached the main checkout only with the re-render after its merge. Its owed real-run checks (`docs/flow-graph-walker.md` → *Not yet run*) can be observed on this run: a local run is never stopped by the time check, and `[impl-drive]` lines show each unit's dispatch and commit. Record what was seen, not a unit's evidence.

## Not this branch's work

- **Phase B, end-of-branch review**, and **Phase C2, skeptic review**: their own items. C2's fix loop over row `C2.4` reuses what this branch settles for the `review_item` rows.
- **Phase E and Phase G**: their own items, each with a fix loop of its own shape (merged QA index, gate rounds).
- **Listing assumptions in the Done summary**: the item *Completion check, `D` flip and Done summary*.
- **The user-review engine's architecture gate** on fix plans: the item *Fix-plan writing (`R1` / `R2`)*.
- **Parallel sets**: the waves feature.
- **The held push with no walk left**: *No orchestrator session left*.

