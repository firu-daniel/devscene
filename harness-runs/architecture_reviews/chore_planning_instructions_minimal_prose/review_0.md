# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **`task_13_plan.md`, `task_15_plan.md` — `plugin/docs/AUTONOMOUS_FLOW.md` keeps pointing at the core for run-driver behaviour the core no longer states.**
   Tasks 13 and 15 cut every paragraph opening `On the opt-in script-driven planning path` from the orchestration core. Two rows of the ownership table in `plugin/docs/AUTONOMOUS_FLOW.md` cite that core for this behaviour: the row opening `Routing of the planning loop` cites the headings of Phases A to C2, G and D, and the row opening `Run gates phase` cites `## Phase G — Run gates` after "on the opt-in script-driven path the run driver walks". The headings still resolve, but the sections will say nothing about the driver. The scope register lists the file as "lead-in only" (row 34), and the per-cut search by distinctive text does not find a pointer made by heading.
   Source: `.claude/context/plugin.md` → `## Citation`, "A citation names the file and the heading it takes content from".
   **Fix:** add `plugin/docs/AUTONOMOUS_FLOW.md` to the Targets of the task that makes the last of these cuts, and point the two driver citations at `docs/flow-graph-walker.md`, cited repo-relative. Keep the first citation in the `Run gates phase` row, `### G.1 Run the gates`, which concerns the binding. Comments in `devscene-flow-host/tests/test_run_gates_drive.py` also quote "the driver paragraph"; they break nothing.

2. **`task_3_plan.md` — the roster-maintenance cut removes the text a conventions rule cites as its source.**
   `.claude/context/plugin.md` → `## Cores, forks and the single-owner rule` states that an edit that rewords or moves a heading updates every member, and cites `plugin/instructions/review_files.md` and `plugin/instructions/untrusted_input.md` → `## Who may cite this` for it. Task 3 cuts that sentence from both. The rule still stands in the conventions document, so the cut is sound, but that half of its provenance goes stale.
   **Fix:** report it as a `stale-rule` corpus-staleness entry. No implementing task edits the conventions document.
