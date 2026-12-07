## Layer implementers piped their verification commands through grep/tail against the unpiped-run rule
- **category:** agent-contract
- **evidence:** 4 of the 7 `layer-implementer` dispatches this run reported in their own returns that they piped a verification command, which the run rule forbids: Task 1 (`npm test --workspace cli -- …` tree guards through `grep`), Task 3 (same, through `grep`), Task 4 (`bash scripts/typecheck.sh` and the tree guards through `tail`), and code-review Finding 3 (five of seven single-guard runs, cut by a pipe). Each named the rule it broke. Commits: Task 1 `5b42f7c8d`, Task 3 `7222882e6`, Task 4 `5ec1b1c29`, Finding 3 `e7d5f2a1d`.
- **cost this run:** none visible; every implementer read its pass/fail counts off the TAP summary, and Phase G round 1 passed. The units' own verification evidence is filtered output, not the full run.
- **hypothesis:** (guess) the guard runs produce long output and the implementer trims it to fit its report.

## Two implementers chose different tree-guard sets for the same changed file
- **category:** agent-contract
- **evidence:** For `plugin/agents/task-plan-reviewer.md`, the code-review Finding 1 implementer (commit `1a5fd84cf`) reported that seven guards' `covers` patterns selected that path and ran them (102/102 pass). The Finding 2 implementer, one dispatch later (commit `1174f7552`), changed only that same file and reported "Tree guards: none was selected".
- **cost this run:** Finding 2's unit committed with no tree guard run; the Phase G round-1 run is what covered it.

## Two plan reviewers raised the same Must Fix on the same unit in plan round 0
- **category:** optimization
- **evidence:** Reviewer overlap trip-wire. Unit: the plan; round 0. `architecture-reviewer` (`harness-runs/architecture_reviews/chore_lean_story_index_context/review_0.md`) and `task-plan-reviewer` (`harness-runs/task_plan_reviews/chore_lean_story_index_context/review_0.md`) each returned one Must Fix, both on `task_2_plan.md`'s first Work bullet restating the writer's `## Context` criteria in the reviewer (titles taken from the two returns). The plan converged in round 1; 2 round indices across the plan's gate folders.
- **cost this run:** one duplicated finding in round 0; the writer resolved both with one edit.
