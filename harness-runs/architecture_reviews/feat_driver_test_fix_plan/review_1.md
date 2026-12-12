# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix
- **`task_10_plan.md` (and `task_6_plan.md`) — two existing drives in `devscene-flow-host/tests/test_run_gates_drive.py` break once Tasks 6 and 7 land, and no task's Work rewrites them** (outside this lens: plan structure and behaviour, not layering). Route 2, `test_no_index_and_a_fail_hands_off_at_g_with_no_commit`, asserts that a round-1 `fail` hands off at `G` with no commit. Route 5, `test_an_answered_not_fixable_index_hands_off_to_g2_without_launching`, asserts the line `G: round 1 is pending an answer; the engine session resumes at G.2` followed by a hand-off. After Task 2's re-route (`failed` → `write`, `answer` → `write`) and Task 6's new `ANSWER_LINE`, both drives dispatch the writer, so both assertions fail. Task 6 edits only `tests/test_run_gates.py`. Task 10 lists `tests/test_run_gates_drive.py` in its Targets, but its Work only adds cases "beside its existing drives", and the module header still names those two routes as hand-offs. Fix: in Task 10, add a Work bullet that rewrites routes 2 and 5, and the module header, to the new routes. Route 2 becomes the write path or a round-cap variant, and route 5 becomes the answer-mode write. Alternatively, move those two rewrites into the task whose change breaks them, so that no commit between Task 6 and Task 10 leaves the file failing.

## Nice to Have
- **`task_5_plan.md` — reuse the reserved-marker constant** (repeated from round 0, still not taken up). `host/agent_prompts.py` already defines `UNTRUSTED_END_MARKER: Final = "=== END UNTRUSTED DATA"`, and `host/loop_answers.py` imports it from there. Task 5's reserved-marker check should import it rather than spell the marker a second time (`.claude/context/conventions.md` → *"Before adding a copy of anything, grep for it."*).
