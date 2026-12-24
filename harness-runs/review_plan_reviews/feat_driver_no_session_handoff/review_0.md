# Review plan meta-review — iteration 0

## Should Fix
1. **Finding 1's fix leaves the test file's stated rule false** — refers to review finding #1, `harness-runs/code_reviews/feat_driver_no_session_handoff_code_review/finding_1.md`.
   The finding updates the docstring of `docs_phase_off.py` and adds cases to `devscene-flow-host/tests/test_docs_phase_off.py`, but does not mention that test file's own header. The header says `DocsPhaseOff` "acts once on each answer raised at its own flow's `switched_off`" and that "the phase off marks the entry `[-]`". After the fix, an answer to a generic failure park raised there no longer marks the entry.
   The fix itself was checked with a probe that spliced the finding's code into the module in memory, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/meta_review_probe.py`. It imports without a cycle. After an answered generic failure park with `phases.docs` `false`, `settle` returned `phase_off` with the ledger unchanged and `used_answers` `(1,)`; after the docs-phase question was answered, it returned `skipped` with `(1, 2)`. With `phases.docs` `true` it returned `phase_on`.
   **Fix:** in `finding_1.md` → `Tests`, add a bullet: update the header of `test_docs_phase_off.py` to say that with the phase off only an answer to the docs-phase question marks the entry, and any other answer of the node is used and the question asked.

## Nice to Have
1. **Finding 3 does not say in its own entry that it was confirmed by reading** — refers to review finding #3, `harness-runs/code_reviews/feat_driver_no_session_handoff_code_review/finding_3.md`.
   Only the index's Context says so. The finding is correct: `run_gates_run.py` → `_act` answers an `End` with `handed_off` and reads no ledger.
   **Fix:** add one line to `finding_3.md`: "Confirmed by reading `run_gates.py`, `run_gates_run.py` and `engine_run.py`."
