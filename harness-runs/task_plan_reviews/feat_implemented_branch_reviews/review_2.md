# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- **Scope register, disposition (i): the story index (`feat_implemented_branch_reviews_story_plan.md`).** The register changed this round (D1 widened, row 40 added), so the derivation duty was re-run in full. D1–D4 were re-run verbatim, and every hit has a row; D1's new `cli/src` reach is row 40. D5 was re-walked over `harness-runs/lessons.md` → `## Unattended control loops`. Under its decision rule ("a park and its answer", "a loop drive's resume"), D5 still reaches two rules with no row:
  - *"An unattended driver retries a unit's infrastructure-class failure (a stall, a crashed or unresolved session) alone and a bounded number of times before parking; only a failure the agent itself reported parks at once."*
  - *"A park the run cannot honour on resume is not a park: an outcome the next drive would refuse again fails the run instead of offering a re-run."* Task 8 now cites this rule and applies it: a reviewer `FAIL` with no index on disk becomes a `Failed("agent", …)` at `generate`, which routes to `<escalate>`.

  Add a `no-change` row for each, with its reason. A ledger rule is not a site that changes, so no step fails.
- **Scope register, disposition (ii): the story index.** No derivation entry reaches these three sites, each of which lists which graphs the driver's tables or the shipped `flows/` directory hold:
  - `plugin/instructions/autonomous_pause_and_ledger.md` → the graph-hash paragraph (*"today `task_setup.graph.json` and `task_plan_writing.graph.json`"*);
  - `docs/watcher.md` → the shipped-files table's `flows/…graph.json` rows;
  - `schemas/README.md` → its opening paragraph, which Task 17's `validate:graphscene-schema` change makes further out of date.

  All three are descriptive. Corrected derivation entry, strictly wider than D2: `git grep -n -e "task_implementation" -e "\[impl-drive\]" -e "PHASE_TABLES" -e "LOOP_ROWS" -e "LOOP_FLOWS" -e "task_plan_writing\.graph\.json" -e "task_setup\.graph\.json" -- plugin docs schemas README.md ARCHITECTURE.md ROADMAP.md devscene-flow-host/README.md package.json ':!docs/*-research/**'`.

## Nice to Have
- **`task_17_plan.md` → `**Depends on:**`.** Task 17's new `**Verification:**` bullet checks that `cli/src/config/model.ts` carries the phrase Task 2 writes. Task 2 precedes it in the readiness order and Task 17 restates the phrase, so nothing breaks. Naming Task 2 in the `**Depends on:**` line would make the cross-task contract explicit.
