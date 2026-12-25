### 4. The review-drop command still says the watcher launches the autonomous fix command

**File:** `plugin/commands/branch-user-review.md` (`## Context`) — "The watcher reuses-or-recreates the run copy and launches `/devscene:branch-start-user-review-fix-autonomous`."

**Problem.** The watcher launches no command. It starts the run driver with `--engine user_review` (`cli/templates/scripts/autonomous-watcher.sh` → `planning_driver_run`), and this branch removed the last code and prompt that named the command. The branch corrected the same claim in the `<next_step_note>` row of `plugin/instructions/user_review_fixes_instructions_autonomous.md` ("the watcher starts that round") and in the inbox tables, but not here. The story index's scope register lists this file as `no-change` (row 63), on the ground that it is a person's command that acts through the watcher. That reason does not cover this sentence.

The task prompt asks that the documentation *"describe a headless run without an engine session"*. A search of the plugin's commands, samples and agents, the shipped templates and the operating documents found no other sentence that has the watcher launch one of the three autonomous commands.

This is a Should Fix: the sentence describes the tool, and no step of the command fails because of it.

**Fix.** In `plugin/commands/branch-user-review.md` → `## Context`, replace the quoted sentence with:

> The watcher reuses-or-recreates the run copy and starts the fix round there.

Leave step 6 as it is: "launches the user-review fix cycle" stays true.
