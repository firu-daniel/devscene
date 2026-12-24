# Review plan meta-review — iteration 2

## Should Fix
1. **The finding does not say that the document being written when the phase goes off is still skipped** — refers to review finding #1, `harness-runs/skeptic_reviews/feat_driver_no_session_handoff_skeptic_review/finding_1.md`.
   Its third case is "A phase turned off while documents are being written". The fix makes `next` ask, but in both graphs `write` and `index` still route `phase_disabled` to `close`. A `docs-writer` session that itself finds the phase off therefore has its one target committed as `[-]` before `next` asks. Answered with the phase on, the run writes the other documents and not that one. Confirmed by reading the graphs' `write`, `index`, `close` and `next` nodes, not run.
   **Fix:** in `finding_1.md`, add one sentence to the **Fix** saying that this one target stays skipped, so the third case is not read as fully closed.

## What was confirmed, and how

- The Must Fix and the Should Fix of `review_1.md` are resolved in the current review.
- Both fixes were applied to a temporary copy, using the findings' own code blocks and the graph edge, with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_meta_probe_r2.py <suites>`:
  - `483 passed`: finding 1's planned `test_docs_next_target.py` cases and its planned drive answered each way; and the suites `test_docs_next_target`, `test_docs_survey_step`, `test_docs_phase_off`, `test_core_agreement`, `test_docs_survey_agreement`, `test_review_docs_run` and `test_docs_survey_run`. Finding 2's failing test passes there.
  - `161 passed`: `test_docs_survey_drive`, `test_docs_documents_drive`, `test_docs_documents_failures_drive`, `test_docs_since_survey_drive`, `test_docs_since_survey_resume_drive`, `test_call_failures` and `test_phases`.
- Not run: the four `test_user_review_docs_*` suites with the fixes applied. That probe was moved to the background after 595 seconds. `review_0.md` reports them passing with an earlier form of finding 1's fix.
- The sentences finding 1 quotes from the READMEs, the documents and the docstrings were compared with the files by reading.
