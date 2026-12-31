# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **Task 1 leaves the built graph's `format_version` at 6** — `task_1_plan.md`
   The model carries the format number as a typed attribute, and no bullet moves it: `graphscene/src/graphscene/model/flow_graph.py` → `FlowGraph.format_version: Literal[6]`, `graphscene/src/graphscene/adapters/builder.py` → `build_flow_graph`'s `format_version=6`, and `graphscene/tests/adapters/test_builder.py`'s `assert graph.format_version == 6`. The `flow_graph.py` bullet names only the edge field and the alias, the `builder.py` bullet only the `milestone` read and the refusal, and the `test_builder.py` bullet only the edge values. Nothing in the task's Verification catches the gap: the three sites agree with each other at 6, so the tests and the type check pass, and neither grep matches `format_version=6` or `Literal[6]`.
   **Raised against:** "read `milestone=_opt_str(fields, "milestone", path)`, and refuse a `formatVersion` other than 7 with `formatVersion: expected 7`."
   **Must hold:** the task states that the built `FlowGraph` reports format 7, in its type, in the builder and in the builder's test.
   **Class:** Wrong build
   **Failure:** If the implementer follows Task 1's Work bullets as written, then `load_graph` on a format-7 graph returns a `FlowGraph` whose `format_version` is 6, with every listed check passing.
   **Fix:** In `task_1_plan.md`, add to the `flow_graph.py` bullet that `FlowGraph.format_version` becomes `Literal[7]`, to the `builder.py` bullet that `build_flow_graph` passes `format_version=7`, and to the tests bullet that `test_builder.py` asserts `graph.format_version == 7`. Add a Verification bullet that searches `graphscene` for `format_version` and finds no 6.

2. **Task 5's second Verification search cannot pass on correct work** — `task_5_plan.md`
   The pattern's `\["ledger"\]` branch also matches the malformed-record case in `devscene-flow-host/tests/test_printed_reads.py` → `_MALFORMED`, `"carried": [["ledger", "P1"], ["ledger"]]`. That is the printed-reads record's own tag, which the task's rule says stays as it is, so the search always prints a line the bullet says it must not.
   **Raised against:** "`git grep -nE 'LedgerPassage|\["ledger"\]|"formatVersion": 6' -- devscene-flow-host` prints only the new refusal case, where it plants the old key."
   **Must hold:** the stated expected result is what the search prints once the Work is done with every printed-reads record unchanged.
   **Class:** Wrong build
   **Failure:** If the implementer runs Task 5's second Verification search after completing the Work, then it prints the `_MALFORMED` case in `test_printed_reads.py`, so the check fails on correct work, and clearing it means editing a record the same task forbids changing.
   **Fix:** In `task_5_plan.md`, state that the search prints the new refusal case and the malformed printed-reads record in `test_printed_reads.py`, which stays; or narrow the pattern so that it does not match that record.

## Should Fix
- **`task_4_plan.md`: the host README's check 15 paragraph is not named.** `devscene-flow-host/README.md` → **Check 15.** says twice that the check reads `RouteEdge.ledger`. The README bullet covers only the usable-step paragraph and **The graph.**, so after Task 6 the README names an attribute that no longer exists. Add both mentions to the bullet, and to the site cell of row 7 of the story index's `## Scope register`. A verification search for `RouteEdge\.ledger` would hold it: the current pattern `edge\.ledger` is case-sensitive and does not match.
- **`task_7_plan.md`: `docs/flow-graph-walker.md` names `RouteEdge.ledger` too**, in the paragraph opening "**`P0` stays unowned by any row.**". Change it to `RouteEdge.milestone`, or state in the task that this paragraph is kept as a record of its date. The register's derivation command does not search for `RouteEdge.ledger`; adding `RouteEdge\.ledger` to its pattern makes it reach this site and the one above by name.

## Nice to Have
- **`task_3_plan.md`:** four shipped graph descriptions say no node "carries a ledger edge" (`docs_catalog_documents`, `docs_catalog_setup`, `task_setup` and `user_review_setup`). They still read correctly as DevScene's own wording, and the task leaves descriptions alone, but "carries a milestone" would match the renamed key.
