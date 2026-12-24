# Review plan meta-review — iteration 0

## Must Fix
1. **The review misses a committed test that fails on the branch** — a missed check, no review finding covers it. Files to change: the index `harness-runs/skeptic_reviews/feat_driver_no_session_handoff_skeptic_review.md` and a new `harness-runs/skeptic_reviews/feat_driver_no_session_handoff_skeptic_review/finding_2.md`.
   `devscene-flow-host/tests/test_docs_survey_step.py` → `test_what_a_round_left_modified_is_at_head_before_the_entry_is_skipped` fails in the unchanged checkout. `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_step.py` gives `1 failed, 94 passed`, at `assert run.run("settle_docs_phase_off") == Completed("skipped")`: the outcome is `phase_off`.
   The cause is the fix of code review finding 1 (commit `6682d9241`). With `phases.docs` `false`, `host/docs_phase_off.py` → `DocsPhaseOff` now accepts only an answer whose question's first line is `# ` + `PHASE_OFF_TITLE`. The suite's `_answer_both_flows` plants `# Q`. That code review finding said the helper "needs no change" because "its case has the phase on"; this second case, which uses the helper with the phase off, was overlooked. The product code is right and the planted question is wrong.
   **Class:** Wrong build
   **Failure:** If the implementer applies the review's one entry, "Ask about a docs phase found off at `next` too", then `test_what_a_round_left_modified_is_at_head_before_the_entry_is_skipped` still fails, since nothing in `finding_1.md` edits `test_docs_survey_step.py`.
   **Fix:** add `finding_2.md`, its pointer under `## Must Fix` and its readiness entry `_(layer: devscene-flow-host)_`. Its site is `devscene-flow-host/tests/test_docs_survey_step.py` (`_answer_both_flows`) — "question = f\"# Q". Its fix: plant `# The docs phase was found off at switched_off` as the question's first line in place of `# Q`, leave `host/docs_phase_off.py` unchanged, and run that one edited suite. Update the index's Context, which says "One net-new Must Fix".

## Should Fix
1. **The fix leaves one module docstring incomplete** — refers to review finding #1, `harness-runs/skeptic_reviews/feat_driver_no_session_handoff_skeptic_review/finding_1.md`.
   The fix makes `next` a third place that finds the phase off and updates the other texts that name the finders. It does not name `devscene-flow-host/src/devscene_flow_host/host/docs_phase_off.py`, whose docstring says "Finding the phase off: `host/docs_survey_step.py`'s and the survey agent's." After the fix, `host/docs_next_target.py` finds it too.
   **Fix:** in `finding_1.md`, add a sub-step that changes that docstring line to name `host/docs_next_target.py` as well.

2. **The clean-pass paragraph says nothing about the `plugin` layer** — refers to "Structure", the index `harness-runs/skeptic_reviews/feat_driver_no_session_handoff_skeptic_review.md`.
   The diff changes `plugin/docs/AUTONOMOUS_FLOW.md`. The review has no finding there, and its "No defect was found in the other endings" paragraph covers the driver's behaviour only. No wrong result was found to follow from this: the passages of that file on a docs phase found off agree with the code, by reading, and stay true after finding 1's fix.
   **Fix:** in the index's Context, add one sentence saying what was checked in `plugin/docs/AUTONOMOUS_FLOW.md` and with what result.

## What was confirmed, and how

- Finding 1's defect was reproduced by running `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_probe.py`. In both cases the resumed drive closed every open target as `phases.docs is false`, ticked `Dd`, asked no question, and `check_completion` answered `recorded true, live false — gates Dd`.
- Finding 1's fix was tried in a temporary copy by a probe, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_meta_probe.py`: its code and graph edges, and `phases` added to `test_docs_next_target.py`'s configuration. The probe ran 19 suites and two added drives, one per answer, and gave `1 failed, 719 passed`. Both added drives parked once, then passed the completion check. The one failure is Must Fix 1, which the unchanged checkout has too.
- Must Fix 1's own fix was checked by reading `DocsPhaseOff._answers` and `_settle`, not run.
