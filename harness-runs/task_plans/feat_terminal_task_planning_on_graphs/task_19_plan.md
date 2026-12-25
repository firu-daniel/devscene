### Task 19 — Leave the planning core to semi-autonomous planning and the prompts

**Goal:** `task_plan_writing_instructions_core.md` tells the session of semi-autonomous planning everything it does itself, carries the text both routes' prompts are cut from, and drops what only the autonomous session used.

**Depends on:** Task 18, after which `task_plan_writing_instructions_semi_autonomous.md` is the core's only fork. That fork's `<existing_artifact_decision>` row never selects **continue** or **review**.

### Targets

- `plugin/instructions/task_plan_writing_instructions_core.md`
- `plugin/instructions/task_plan_writing_instructions_semi_autonomous.md`

**Work:**

- [ ] The core's `## Setup` steps 5 and 6: keep **proceed fresh**, **extend** and **skip**, with the `start` entry each gives. Drop **continue**, **review** and the weighing of a saved walk at (re-)entry.
- [ ] The core's `## The walker`: drop **Continuing a saved walk.**, but keep, where the text still needs them, `answered` after `<ask>` with its `resume:` line, and `current` after an auto-compaction or a dispatch that did not return. A printed `ledger:` or `round:` line needs no action: say so in one sentence, since semi-autonomous planning keeps no ledger and commits no round.
- [ ] `## Convergence` and the bindings table: drop the seeded `P2` variant and the references to a fork's ledger or resume rule. The `ui_test seeded-skipped` line cannot occur without a ledger.
- [ ] The semi-autonomous fork: change only what the core's edits make wrong, such as the row that says what it never selects.
- [ ] Keep word for word every heading and fenced block under `## Loop` and `## UI-test-plan write loop`, the `## Setup` step 2 path table and the `## Safety contract` halt message: the graph's `promptSource` lines and the flow host's agreement checks read them.

**Verification:**

- `git diff` shows no change inside a fenced block under `## Loop` or `## UI-test-plan write loop`.
- Reading the core with the semi-autonomous fork alone, each walker action, each stop and each hand-off fact of that flow has its instruction, and no binding is left unbound.
- `git grep -nE "saved walk|flow-progress|Override" -- plugin/instructions/task_plan_writing_instructions_core.md` has no hit that needs a ledger or an autonomous fork.
