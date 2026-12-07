# Architecture review — round 1

verdict: PASS
review_mode: full

Every task still targets prose under `plugin/` and carries `_(layer: plugin)_`. The plan ships in dependency order: the writer owns the rule and goes first, then the reviewer, the samples and the autonomous fork, each of which cites it. All citations point one way, at `plugin/agents/task-plan-writer.md` → `## Process` step 7 (a), using the `${CLAUDE_PLUGIN_ROOT}` form (`.claude/context/plugin.md` → `## Citation`). The plan adds no new unit, so no accompanying set is owed (`.claude/context/plugin.md` → `## What accompanies a new unit of each kind`).

Round 0 Must Fix 1 is resolved. `task_2_plan.md`'s first Work bullet now points at the **story-level background only.** bullet and says that none of the bullet's admission criteria may be written into `plugin/agents/task-plan-reviewer.md`. A new Verification grep (`three sentences\|2–3 sentences\|never a list\|contract between tasks`) holds the reviewer to that. So one rule no longer sits in two agent definitions (`harness-runs/lessons.md` → `## Agent prose`).

Task 4 edits only the autonomous fork, and the fix-plan fork carries the policy over by reference with its own note location (`plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` → `## Ask-vs-assume policy`). The core has no copy (`.claude/context/plugin.md` → `## Cores, forks and the single-owner rule`). No plan file fails `plugin/instructions/untrusted_input.md` → `## The laundering check`. No Verification bullet asks for a test run: the `awk` count and the sample-pointer sweep are greps, not tests.

## Should Fix
- **`task_3_plan.md` still writes the writer's Context content list into `plugin/samples/sample_task_plan.md`.** This is carried over from round 0 and is unchanged, as expected for a Should Fix. The last Work bullet puts "what the story delivers, the constraints binding every task, ship-order exceptions, `Top risks:`, `Manual setup required:`" into item 1 of `## The split: thin index + self-contained per-item files`. That is a second copy of step 7 (a)'s list in a file `task-plan-writer` reads as a format reference (`.claude/context/plugin.md` → `## Writing agent prose`, "Each rule is stated once"). A pointer would keep one owner: "story-level background (`${CLAUDE_PLUGIN_ROOT}/agents/task-plan-writer.md` → `## Process` → step 7 (a))".
- **The story index's `## Context` sentence "No task runs a test suite: the change creates or edits no test file."** is also carried over from round 0. Every task edits a path a `treeGuards` entry covers (`plugin/**/*.md`, and `plugin/agents/*.md` for Tasks 1 and 2), so point 7's guard runs still happen (`plugin/instructions/unit_loop_core.md` → `## The test-run rule`, point 4). "No task creates or edits a test file." states the constraint without appearing to limit test runs.

## Nice to Have
- `task_1_plan.md`'s step 9 and `## Revision mode` additions refer to "the three places that bullet allows". Dropping the count, and writing just "the places step 7 (a) allows", keeps the citation correct if the bullet's list later changes.
