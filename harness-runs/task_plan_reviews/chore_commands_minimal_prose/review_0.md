# Task plan review — round 0

verdict: PASS
review_mode: full

## Should Fix

1. **Every per-task file (`task_1_plan.md` … `task_4_plan.md`) and the story index's `## Context` — "This branch edits no test" is narrower than the prompt's `## Decided` line.** The task prompt decides: *"A test that pins a phrase this branch cuts changes with the cut, unless the phrase is a literal another file quotes."* Each task instead states **This branch edits no test.** Make no cut that touches a phrase a test pins. Under that rule, a test-pinned phrase that fails the bar and that no other file quotes must stay in the file, but the prompt says to cut it and update the test with it. I found no concrete instance: every pin the plan names (the (4a)/(4b) bound phrases, the `<MAIN_REPO>` clause, the untrusted-input pointers, the minimal-prose section) is behaviour or a quoted literal. That is why this is not a Must Fix. **Fix:** replace the blanket ban with the prompt's rule. A pinned phrase that another file quotes stays. A pinned phrase that fails the bar is cut, and the cut names the test and the assertion it changes in that task's `### Targets` and `**Work:**`. Alternatively, keep the ban and record under **Deviations from plan:** each pinned phrase the implementer judges fails the bar.

2. **`task_4_plan.md` — the step 5 cut in `branch-start-user-review-fix-autonomous.md` removes an edge case.** The bullet *"In step 5, cut the sentence opening `By the time this step runs, the screen has committed any re-screened edit`"* deletes the one statement that a re-screened edit is already committed when step 5 runs. It also deletes the statement that a modified tracked file at step 5 is therefore one the screen did not pass or did not screen, and still halts. Without it, the orchestrator is not told that a file the screen just re-screened is no exception to the halt. The surviving rule ("Halt if any **tracked** file is modified") probably still produces the right action, so no wrong result is verified. **Fix:** drop this bullet, or reword the sentence as one direct edge-case instruction instead of cutting it.

## Nice to Have

1. **`task_4_plan.md` → `**Verification:**`, the binding-names bullet.** That bullet lists `<terminal_handoff>`, `<existing_artifact_decision>`, … as "the binding names the autonomous lead-ins list". `branch-start-docs-autonomous.md` may name a different set. Scope the check to the files whose lead-in carries that list, so the implementer does not look for names a file never declared.
