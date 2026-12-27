### Task 19 — Cut the docs phase's instructions to the prompts' text

**Goal:** `docs_phase_instructions.md` holds only the five blocks the flow host builds the docs agents' prompts from and what their tokens stand for. No session runs the phase from it any more.

**Depends on:**

- Task 16, which removed the last pointer that has a session follow this file.
- Task 1, after which no test of the flow host reads anything here but the blocks. The flow host's modules own the target list's format, the paths that need no survey, the commands, the limits and the commits.
- Task 18, which lets `docs/instruction-files.md` list this file as a citer of `agent_return_contract.md` while the file does not name that module. The loop's steps, which this task removes, hold its only mentions.

**Where this task stops.** The list in `docs/instruction-files.md` still names this file after this task. Task 22 corrects it, so do not edit it here.

**What reads the file.** Both docs graphs name these headings in `promptSource`, and a graph file may not change:

- `## What to survey` → `### The survey dispatch`
- `## Loop` → `### The document dispatch`, `### The review dispatch`, `### The revision dispatch`, `### The INDEX dispatch`

Each heading carries exactly one fenced block. `plugin/instructions/docs_orchestration_instructions_autonomous.md`, from **The flow host fills the blocks under the two headings below; the session never does.** on, is the form to follow.

### Targets

- `plugin/instructions/docs_phase_instructions.md`
- `plugin/agents/docs-writer.md`, `plugin/agents/docs-reviewer.md`

**Work:**

- [ ] Keep the five headings with their parents and the five fenced blocks byte for byte. Under each heading, say in one or two lines what the tokens stand for, where the name alone does not.
- [ ] Remove the rest: where the phase runs, the target list, entering the phase, the ranges and the paths that need no survey, the loop's steps, and `## Commit mechanics`. `## Resolved values` keeps the tokens the file still uses. The title says what the file is now.
- [ ] `docs-writer.md` and `docs-reviewer.md`: the pointers to `## Loop` step 1, 2 and 3 name the block's heading instead. Nothing else in the two definitions changes.

**Verification:**

- `git diff` shows no change inside a fenced block that stays, and none in the five headings.
- Each `promptSource` of `cli/templates/scripts/flows/user_review_docs_survey.graph.json` and `cli/templates/scripts/flows/task_docs_survey.graph.json` names a heading of the file under the parent it gives, with one fenced block below it.
- Every token used in the file is either in `## Resolved values` or explained under its heading, and no row there is unused.
- `git grep -nE "Loop. step|## The target list|## Commit mechanics" -- plugin/agents plugin/instructions/docs_phase_instructions.md`: no hit that points into this file.
