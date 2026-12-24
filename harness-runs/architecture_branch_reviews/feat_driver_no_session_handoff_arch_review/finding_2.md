### 2. Hold `switched_off`'s `landed_wrong` park in check 14

**Site:** `devscene-flow-host/tests/core_agreement.py` → `_OWED_PARK`, the row `SETTLE_DOCS_PHASE_OFF: PHASE_OFF_OUTCOME`, and `_function_park_violations`, `owed = _OWED_PARK.get(node.function)`.

**Grade:** Should Fix. Both shipped docs graphs carry the edge correctly, so nothing fails today.

**Problem.** `settle_docs_phase_off` makes a pushed `ledger-flip` commit and can answer `landed_wrong` (`host/docs_phase_off.py` → `DocsPhaseOff._commit`), so its node owes two parks: `phase_off` and `landed_wrong`. `_OWED_PARK` holds one outcome per function, and the new row names `phase_off` only. `_function_park_violations` reports a missing edge, or one routed to a node, only for the owed outcome. So a docs graph whose `switched_off` node drops `landed_wrong`, or routes it to `survey_end`, passes check 14, and a skip commit that did not land as asked would no longer be held to a park. Every other function whose wrong commit parks has its `landed_wrong` edge held there. The plan's architecture review recorded the same gap as a Should Fix (`harness-runs/architecture_reviews/feat_driver_no_session_handoff/review_1.md`).

**Rule:** `.claude/context/devscene-flow-host.md` → `## What accompanies a new unit here`, row *A function node in a shipped graph*: *"for a commit or push function its park edges (check 14 `function-park-resumes`), all in `devscene-flow-host/tests/core_agreement.py`"*. Also `harness-runs/lessons.md` → `## Tests and tree guards`: *"A static check guarding a "must route to X" rule fails when the guarded outcome routes anywhere else or is missing"*.

**Fix.**

- [ ] Type `_OWED_PARK` as `Mapping[str, tuple[str, ...]]`, each existing row a one-element tuple, and set `SETTLE_DOCS_PHASE_OFF: (PHASE_OFF_OUTCOME, LANDED_WRONG_OUTCOME)`.
- [ ] In `_function_park_violations`, take `owed = _OWED_PARK.get(node.function, ())`, report one missing-outcome violation per owed outcome absent from `node.outcomes`, in tuple order, and replace each `outcome == owed` with `outcome in owed`. Keep every violation text as it is.
- [ ] In the module docstring's check 14 entry, say that `SETTLE_DOCS_PHASE_OFF` owes a `PHASE_OFF_OUTCOME` edge and a `LANDED_WRONG_OUTCOME` edge.
- [ ] In `devscene-flow-host/tests/test_core_agreement.py`, add planted cases beside `test_a_docs_phase_off_that_does_not_park_at_its_node_is_found`, for both docs graphs: `switched_off` with no `landed_wrong` edge, and with `landed_wrong` routed to `survey_end`. Assert the exact violation, written as a literal. Update the file's header where it says what check 14 requires of `switched_off`.

**Verification:** `bash scripts/python-service.sh --package devscene-flow-host test tests/test_core_agreement.py`, a file this finding edits, passes with the new cases and every existing one unchanged; the configured typecheck passes.
