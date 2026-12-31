# Architecture review — round 0

verdict: PASS
review_mode: full

## Should Fix

- **Two documents keep naming `RouteEdge.ledger` after Task 6 removes it** — `task_4_plan.md`, `task_7_plan.md`, and the story index's `## Scope register`.
  `devscene-flow-host/README.md` ("its graph routes no `RouteEdge.ledger`", in the setup-row part of the phase-table check) and `docs/flow-graph-walker.md` → `### The setup row runs first` ("its graph routes no `RouteEdge.ledger`") name the attribute the story deletes. No task edits either sentence, and the derivation command's pattern does not match `RouteEdge.ledger`, so the closure invariant does not show the gap. The same section of `docs/flow-graph-walker.md` also says "its graph routes no ledger edge", and the descriptions in `cli/templates/scripts/flows/task_setup.graph.json` and `user_review_setup.graph.json` say "No node carries a ledger edge".
  **Fix:** add the README sentence to Task 4 and the `docs/flow-graph-walker.md` sentence to Task 7, both becoming `RouteEdge.milestone`. Add `RouteEdge\.ledger` to the derivation command. Decide explicitly whether the "ledger edge" wording stays.

- **Task 1 does not name the model's own format literal** — `task_1_plan.md`.
  `graphscene/src/graphscene/model/flow_graph.py` declares `format_version: Literal[6]`, `graphscene/src/graphscene/adapters/builder.py` passes `format_version=6`, and `graphscene/tests/adapters/test_builder.py` asserts `graph.format_version == 6`. The Work bullets name only the refusal of a `formatVersion` other than 7, and neither format grep in `**Verification:**` matches `format_version`. If all three were left at 6 together, the tests and the type check would still pass while the model reported the wrong format (source of the attribute mapping: `.claude/context/graphscene.md` → `## The model and its wire forms`).
  **Fix:** name the three sites in the `flow_graph.py`, `builder.py` and test bullets, each becoming 7.

- **Task 5's grep expectation is wrong for a line the task must keep** — `task_5_plan.md`.
  The verification says `git grep -nE 'LedgerPassage|\["ledger"\]|"formatVersion": 6' -- devscene-flow-host` prints only the new refusal case. It also prints the malformed-record case in `devscene-flow-host/tests/test_printed_reads.py` (`"carried": [["ledger", "P1"], ["ledger"]]`), which the task's own rule keeps unchanged.
  **Fix:** name that case as a second expected match.
