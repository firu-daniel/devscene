# Review plan meta-review — iteration 1

## Must Fix
1. **The fix still ticks the docs entry without asking when `docs.root` is removed together with the phase** — refers to review finding #1. File to change: `harness-runs/skeptic_reviews/feat_driver_no_session_handoff_skeptic_review/finding_1.md`.
   The first sub-step puts the `phases.docs` test "directly after the loop that returns `_cut_short`". `NextDocsTarget._next` starts with `if docs_root is None: raise RecordError("docs.root is not set")`, so with no `docs.root` the new test is never reached. `run` turns the error into `done`, and the graph goes on to `finish` and `tick`. `check` tests the phase before the root (`host/docs_survey_step.py` → `_check`), so the two nodes would answer the same configuration differently. The state is an ordinary one: the schema says the `docs` section is "Read only when that phase is enabled", so a person who turns the phase off may remove it too.
   Confirmed by a probe that applied the finding's code and graph edge in memory, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_meta_probe_root.py`. A run was stopped after the list's commit and resumed with `phases.docs` `false`. With `docs.root` kept, it parks with one question. With the `docs` section removed:

   ```
   [docs-drive] D: the docs phase stopped: docs.root is not set
   [docs-drive] D: docs phase: 0 written, 0 skipped, 2 open
   [docs-drive] D: ledger entry Dd ticked: …
   questions: []
   completion passed: False | - phases.docs: recorded true, live false — gates Dd
   ```

   **Class:** Wrong build
   **Failure:** If the implementer follows finding 1's first sub-step, then a task run resumed at `next` with `phases.docs` `false` and no `docs` section ticks `Dd` without asking, and the completion check refuses to finish the run.
   **Fix:** in `finding_1.md`:
   - Extend the first sub-step: in `_next`, where `docs_root` is `None`, a `phases.docs` that is not `True` narrates `PHASE_OFF_LINE` and returns `PHASE_OFF_OUTCOME`; only with the phase on does it raise "docs.root is not set". The finding's own block after the `_cut_short` loop stays for a configuration that has a root.
   - Say the same in the module-docstring sub-step. With no root nothing is put back or committed first, so the sentence "neither answer leaves a modified document behind" must be limited to a configuration with a root, or the fix must cover that case as well.
   - Add a case to the `test_docs_next_target.py` sub-step: `phases.docs` `false` with no `docs` section gives `Completed("phase_off")`, with the entry still `[ ]`.

## Should Fix
1. **One more text says that only `check` sees the phase switched off** — refers to review finding #1, `harness-runs/skeptic_reviews/feat_driver_no_session_handoff_skeptic_review/finding_1.md`.
   The finding corrects this sentence in the docstring of `host/review_docs_run.py`. The same reason stands in `docs/flow-graph-walker.md`, in the bullet **A call saved past `check` starts again at `check` while `R5d` is open in `HEAD`** — "only `check` sees a docs phase switched off or a list that became unreadable between two launches". The fix makes it false. The branch's own superseding entry says that the bullet's rule stands and replaces only its hand-over.
   **Fix:** add a sub-step to `finding_1.md` that corrects this in `docs/flow-graph-walker.md` too, for example in the `### A run the driver starts ends on the driver` entry that already amends the bullet.

## What was confirmed, and how

- The Must Fix and both Should Fix items of `review_0.md` are resolved in the current review.
- Finding 1's defect was reproduced with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_probe.py`: both cases gave the result the finding quotes.
- Finding 2 was reproduced with `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_step.py`: `1 failed, 94 passed`, at the quoted assertion. Its fix was confirmed with `harness-runs/scratch/skeptic_probe_answer_title.py`: all three cases passed.
- Not confirmed by execution this round: that the other docs suites pass with finding 1's fix. The probe for that, `harness-runs/scratch/skeptic_meta_probe.py`, was moved to the background after 600 seconds and is recorded as not run. `review_0.md` reports it as `1 failed, 719 passed`, the one failure being finding 2's.
- The driver's path in a user-review round, for the Must Fix above, was read, not run.
