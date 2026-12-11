# Task plan review — round 2

verdict: PASS
review_mode: converging

## Should Fix
- **`task_14_plan.md` — the `RunGatesRequest` contract is restated by name only, without the defaults or the refusal Task 12 now adds.** Task 12 now declares `plugin_dir` and `scratch` as `Path | None = None`, and `run_gates_row` raises `ValueError` when it composes `ClaudeExecutor` with either one unset. Task 13's `**Depends on:**` restates both. Task 14's `**Depends on:**` lists only the six names, and its Work never says the suite's request builder must set `plugin_dir`, `scratch` and the fake agent's `command`. The `ValueError` names the field, so a Task 14 implementer would find and fix this inside its own target. Still, the consumer side of the interface no longer matches the producer. Restate the six fields with Task 12's types and defaults, and the refusal, in `task_14_plan.md` → `**Depends on:**`. Add to `**Where this layer stops.**` that the suite's `RunGatesRequest` sets `plugin_dir`, `scratch` and `command`.

## Nice to Have
- **`task_12_plan.md` — "Nothing else in `run_exits.py` changes."** The new `launch_reason(sessions: NodeSessions | None, node: str)` signature needs `NodeSessions` imported into `host/run_exits.py`, which does not import it today. The import adds no cycle: `host/node_sessions.py` does not import `run_exits`. Say that the import is added as well.
- **`task_9_plan.md` — the item body.** The heading now comes from the imported `QUESTION_HEADING`. The body form has the same owner: `host/run_exits.py` → `QUESTION_BODY` (`"{rest}\n\n"`), which `host/loop_exits.py` also imports and appends only when the detail is non-empty. Name it too, so the body format has one owner, as the heading's does.

## Incidental findings (not gating)
- The round-2 revision note applies four Should Fix items and one Nice to Have from `task_plan_reviews/.../review_1.md`. It also records an architecture **Should Fix** under the index's `## Rejected findings`. `plugin/instructions/plan_review_rounds.md` → `## The writer's revision` step 3 forbids both. The note's shape also differs from the one-line-per-Must-Fix form in step 5. The applied edits were checked under this lens and are sound: the Context measures 494 words with a three-sentence `Top risks:`, row 83's reason holds against the task prompt's `## Not this branch's work`, there is one parenthesised occurrence plus the bare `Phase G's gate round;` at schema line 376, `PAUSE_NEXT_STEP` and `BUDGET_NEXT_STEP` exist in `host/run_exits.py`, and `gate_lane_dir`'s `replace("/", "-")` is what `_sanitized_branch` factors out.
