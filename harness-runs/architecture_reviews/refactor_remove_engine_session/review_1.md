# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

- **`task_4_plan.md` — two `cli/src` sites still say the watcher launches the sessions.** `cli/src/core/mainRepoAnchor.ts`'s mirror list says `spawn_engine`'s export "sets it for every session the watcher launches", while the watcher makes that export in `session_env`, which Task 2 keeps. `cli/src/generators/permissionProfile.ts` renders "which the watcher sets for every session it launches" into the profile's `_README`. No task targets either file, and Task 4's grep reaches neither, because neither says "engine session". Add the first to Task 4's targets. The second is a rendered string, not a comment, so it needs its own bullet and a re-render of `examples/notes-app/.claude/settings.autonomous.json`, which carries the same sentence and is live (`.claude/context/conventions.md` → `## Documents of record`).
- **`task_9_plan.md` — the reason for owing no `treeGuards` entry is open to question.** The rewritten `gate-launcher-entry-points.test.mjs` holds a rule over seven plugin files. `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 8 exempts a test reading "one fixed file", and the tree has precedent both ways: `workflow-park-point-corpus.test.mjs` reads named files and is registered one entry per file, while `run-gates-park-answer.test.mjs` and `review-questions-park.test.mjs` read named files and are not. Without an entry, a later plugin edit that brings the launcher back shows only at Run gates. Name the task that registers it, or cite the precedent the exemption follows.
- **`refactor_remove_engine_session_story_plan.md` — one hand-written `scripts/` comment has no owning task.** `scripts/lib/sandbox-probe/session.sh` → `sp_session` is described as "The watcher's launch line (autonomous-watcher.sh → spawn_engine)", and `sp_launch_args` as "flags of the watcher's launch line". After Task 2 the watcher has no such line: the driver builds it from the shared flags. The file belongs to the `general` layer, is not one `init` re-renders, and falls outside the tasks the register names as owners of comments (1 to 4 and 9 to 13). Add it to Task 15's targets as a comment-only change.

## Nice to Have

- **`task_15_plan.md` — name the anchor text in `docs/instruction-files.md` that Task 7 makes stale.** `### Sanctioned cross-fork anchors` says `plan_orchestration_instructions_autonomous.md` names the planner's section "in the **Headless / watcher entry point** bullet". Task 7 removes that bullet, and Task 15's closing grep list does not include the phrase.
