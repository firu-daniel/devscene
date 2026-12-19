# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's layer tag leaves out the layer of a file its fix edits** — refers to review finding #1. File to change: the index, `harness-runs/code_reviews/feat_docs_phase_driver_code_review.md`.
   Step 5 of `finding_1.md` tells the implementer to edit `docs/flow-graph-walker.md` → `### Phase D — the docs row writes the documents`. That path is under no layer but `general` (`path` is `.`). The readiness entry is tagged `_(layer: devscene-flow-host)_` alone, so the fix loop makes one dispatch, scoped to `devscene-flow-host/`. `plugin/agents/layer-implementer.md` → `## Scope` states: "Implement only inside the dispatched `layers[].path`. If the unit needs work outside it, **stop and tell the orchestrator**", with an `outcome` of `blocker`.
   **Class:** Wrong build
   **Failure:** If `layer-implementer`, dispatched for `devscene-flow-host` alone, does step 5 of `finding_1.md` ("In `docs/flow-graph-walker.md` → … replace"), then the edit is outside its path scope and it returns `blocker` instead of finishing the fix.
   **Fix:** In the index's `## Phase 2 Readiness — Ordered Fix List`, change the tag of the **Finding 1** entry to `_(layer: devscene-flow-host, general)_`. `finding_1.md` needs no change.
