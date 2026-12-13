---
description: Write or revise the task prompt for a future harness run — including an issue or ticket that will become one — following the harness's task-prompt rules, then save it where this project keeps its prompts. Use it whenever you are asked to draft such a prompt, or propose one yourself after a discussion or a check of an earlier run. It starts no run.
argument-hint: "[<what the run should produce>]"
---

# Scope: Write one task prompt and save it; start nothing

## Resolved values

This command uses no token of its own. Every token its steps reach is declared by `${CLAUDE_PLUGIN_ROOT}/instructions/task_prompt_writing.md` → `## Resolved values`, and resolves there.

## Steps

1. Read `${CLAUDE_PLUGIN_ROOT}/instructions/task_prompt_writing.md` end to end. If it cannot be read, say so, naming the path and the refusal, and stop.
2. Take what the run should produce from `$ARGUMENTS` and this conversation. Ask the user only for what would change the goal or a decision and that neither answers.
3. Write or revise the prompt by that file's rules, and propose a branch name beside it.
4. Save it as that file's `## Where the prompt is saved` says.
5. Report where it was saved, the proposed branch name, and anything those rules kept out of the prompt that the user needs to know: an unchecked fact, a check or a step owed after the merge.

This command must NOT implement the task or write to the autonomous inbox.
