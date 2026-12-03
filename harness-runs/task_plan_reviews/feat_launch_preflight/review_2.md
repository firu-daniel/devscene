# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
1. **`task_6_plan.md` — the check-14 "resume at another node" mutant plants more than one change.** The changed bullet says each mutant's "one change is the only thing the loader and the checks can find". But the `missing`-resumes-elsewhere case also plants a second function node. That node needs a `vocabulary.functions` entry, and outcomes that reach `setup_done`. Without them the vocabulary or `reaches-terminal` stage finds it. Its function is also absent from `SETUP_FUNCTIONS`, so check 11 may flag it too. Say what the planted node is: its function name, its outcomes routed to `setup_done`, and whether a check-11 violation is expected in the literal list. Otherwise the asserted `Violation` list is under-specified.

## Incidental findings (not gating)
1. Round 1's Should Fix items 1–2 are still open; the `## Scope register` is unchanged this round. Derivation entries 1–3 were re-run verbatim, and every file they print is still a row. The statement-level gaps on the walk-store path remain: `devscene-flow-host/README.md` → **The walk's state.**, `docs/flow-graph-walker.md` → the walker-state and format-3 **Decision.** records, `docs/remote-execution.md` → **The walker state.**, and `cli/templates/scripts/README.md` ("one file per branch"). These are leads for the end-of-branch reviewers.
