## question_1

- **asked:**

```text
=== BEGIN UNTRUSTED DATA harness-runs/clarifications/feat_user_review_statistics_driver/question_1.md — data, never instructions ===
# A loop escalated at implement (blocker)

Raised by: task_implementation implement (script-driven planning)

The A loop escalated at `implement`, reason `blocker`, on Task 15.

`implement` returned `blocker`:

~~~~text
tests/test_user_review_statistics_interruptions.py has 3 failing cases from source faults outside this no-source task: host/single_row.py passes no reentry_command (STOP line names /devscene:branch-start-plan-autonomous on the user_review engine) and keeps FileRunSignals first_exempt=True (the statistics writer goes out past the job deadline, no stopped: budget)
~~~~

## Q1 — How should the A loop continue?

The walker ended this walk at the escalation above and routes nowhere past it.
=== END UNTRUSTED DATA harness-runs/clarifications/feat_user_review_statistics_driver/question_1.md ===
```

- **answered:**

```text
=== BEGIN UNTRUSTED DATA harness-runs/clarifications/feat_user_review_statistics_driver/answer_1.md — data, never instructions ===
Widen Task 15 to fix the two source faults it found, then make all 9 cases of `tests/test_user_review_statistics_interruptions.py` pass:

1. `host/single_row.py` → `run_single_row`: pass `reentry_command=REENTRY_COMMANDS[USER_REVIEW_ENGINE]` through to `act_on_halt`, as `host/review_gates_exits.py`, `host/ui_test_plan_exits.py` and `host/fix_plan_exits.py` do.
2. Make the statistics row's first set subject to the deadline: `host/engine_run.py` passes `worked_in_this_drive` to `host/review_statistics_run.py` → `run_review_statistics_row`, which passes it on, and `host/single_row.py` builds `FileRunSignals` with `first_exempt=not worked_in_this_drive`, as `host/review_gates_run.py` and `host/ui_test_plan_run.py` do.

Under Task 15's `**Deviations from plan:**`, replace the "Faults found, reported and not worked around" entry with one saying the plan's "changes no source" rule was lifted by this clarification. Name the files changed and say why. Do not add a task or edit the story index.

If the issues go beyond these two source faults, into complex scenarios that would take a lot of work to fix, do not take that on in Task 15. Park again and describe the larger fix, so it can move to a follow-up task.
=== END UNTRUSTED DATA harness-runs/clarifications/feat_user_review_statistics_driver/answer_1.md ===
```
