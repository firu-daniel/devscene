### 2. A committed docs-survey test fails on the branch, because its planted question is not the docs-phase question

**File:** `devscene-flow-host/tests/test_docs_survey_step.py` (`_answer_both_flows`) — "question = f\"# Q"
**Class:** Wrong behaviour
**Failure:** If the run driver runs the Run gates on this branch, then `test_what_a_round_left_modified_is_at_head_before_the_entry_is_skipped` fails, because `settle_docs_phase_off` answers `phase_off` where the test expects `skipped`.

**Problem.** The fix of code review finding 1 (commit `6682d9241`) made `host/docs_phase_off.py` → `DocsPhaseOff` stricter. With `phases.docs` `false`, it now skips the entry only on an answer whose question's first line is `# ` + `PHASE_OFF_TITLE`, which is `# The docs phase was found off at switched_off`. That keeps an answer to another park of the node from skipping the entry, and it is right.

`_answer_both_flows` still plants `# Q` as the first line. Code review finding 1 said the helper "needs no change" because "its case has the phase on". That holds for `test_an_answer_is_read_under_the_flow_told_and_given_as_used`. The helper's second user, `test_what_a_round_left_modified_is_at_head_before_the_entry_is_skipped`, turns the phase off, so its answer is no longer taken as an answer to the docs-phase question and the function asks again.

**Proof.** In the unchanged checkout, `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_step.py` gives `1 failed, 94 passed`:

```
>       assert run.run("settle_docs_phase_off") == Completed("skipped")
E           outcome: 'phase_off' != 'skipped'
```

A probe then loaded the suite with the first line below replaced in memory, and ran every case that uses the helper: the failing one and both parameters of the phase-on one. All three passed.

**Fix:** plant the real question title. `host/docs_phase_off.py` stays unchanged.

- [ ] In `_answer_both_flows`, replace

  ```python
        question = f"# Q\n\nRaised by: {flow} switched_off (script-driven planning)\n"
  ```

  with

  ```python
        question = (
            "# The docs phase was found off at switched_off\n\n"
            f"Raised by: {flow} switched_off (script-driven planning)\n"
        )
  ```

Run the one edited suite with `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_step.py`.
