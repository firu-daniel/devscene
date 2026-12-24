# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- `task_11_plan.md` — still open from round 1: the check that `git grep -nE 'next: (R5d|Dd)\b'` prints nothing also matches the module docstring of `test_user_review_docs_drive.py`, a file Task 11 does not target. Task 10 owns that file, and its last Work bullet names only cases and the `HANDS_OFF_DD` constant. Name the docstring there, or let Task 11's check allow it.

## Incidental findings (not gating)
- `task_9_plan.md` — any answered pair raised at `switched_off` counts as the answer to the phase-off question, including one from that node's generic failure park. If the configuration cannot be read, the first question is the generic "Re-run `switched_off`?". A person who repairs the file with `phases.docs` set to `false` and answers that question then has the docs phase recorded as off, without having seen the question that states what the run recorded and the two ways on. Check in the diff whether that path asks the phase-off question first.
