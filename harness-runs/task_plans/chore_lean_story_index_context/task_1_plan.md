### Task 1 — Narrow the story index's Context and its word cap in the plan writer

**Goal:** Make `plugin/agents/task-plan-writer.md` state, once, what a story index's `## Context` may hold and its word cap, and make a per-task file self-contained on its own, so task-level spec is written only in the per-task files.

**What this task produces for later tasks.** The rewritten `## Context` bullet of `## Process` step 7 (a) opens with the bold label **`story-level background only.`**, written exactly as `` - `## Context` — **story-level background only.** ``. Task 2 cites that label from the reviewer and Task 3 cites it from the sample index. This file is the only place the cap's number, the counting command and the list of places a task may be named are written; the reviewer and the samples point at it and do not restate them. This task does not edit the reviewer, the samples or the autonomous fork: those are Tasks 2, 3 and 4.

### Targets

- `plugin/agents/task-plan-writer.md` — `## Process` step 7 (a) and (b), step 8, step 9, and `## Revision mode`.

**Work:**

- [ ] Step 7 (a), the `## Context` bullet: replace it with one bullet that opens `` - `## Context` — **story-level background only.** `` and says that Context is prose stating what the story delivers, the constraints that bind every task, and any exception to the layer ship order. It ends with a **`Top risks:`** paragraph (2–3 sentences, never a list, naming the plan's likeliest failure modes and the task guarding each) and, when a task needs human-performed infrastructure steps, the **`Manual setup required:`** list. Context is at most **500 words**, counted by `awk '/^## Context/{c=1;next} /^## /{c=0} c{n+=NF} END{print n+0}' <state_dir>/story_plans/<branch>_story_plan.md`. A task is named by number only in `Top risks:`, in `Manual setup required:` and in a ship-order exception. One task's own work (its flags, exit codes, return values, symbol names, test cases) and any contract between tasks go in the owning per-task files (step 8). Keep the existing "No index-level `### Sources of truth` / `### Targets`" sentence.
- [ ] Step 7 (b), the self-containment sentence: change "from this file plus the index `## Context`, never the other tasks" so that the task is done and committed from this file alone, never from the other tasks. Say that the index's `## Context` is background no task depends on, and that a story-wide constraint a task acts on is restated in that task's file. Step 8's first sentence: an implementer sees only its own per-task file (drop "plus the story index `## Context`").
- [ ] Step 9, the quality checks: add one bullet saying the story index's `## Context` is within step 7 (a)'s cap, measured by its command, and names no task outside the three places that bullet allows.
- [ ] `## Revision mode`: add one sentence. A reviewer item about one task's behaviour is applied in that task's file alone and never added to the index's `## Context`, whatever its `**Fix:**` line names, and the revision note's `files:` field names that task file. In the same pass, trim any Context text that the round's edits leave over the cap or naming a task outside the places step 7 (a) allows.
- [ ] Wording discipline for every edit above. The `must-fix-triggers-corpus` guard scans this file, which has no `### Must Fix triggers` table, so no new line may carry a grading phrase: no `**Must Fix`, `is a Must Fix`, `are Must Fix`, `— Must Fix`, `: Must Fix` or `(Must Fix`. In the revision sentence, write "a reviewer item", not a Must Fix grade. Keep every existing cited heading and bold label byte-identical (`**Workflow edits:**`, `## Process`, `## Revision mode`, `**Scope closure:**`). The net growth is only the words these rules need (`.claude/context/plugin.md` → `## Writing agent prose`, last bullet).

**Verification:**

- `grep -n 'story-level background only\.' plugin/agents/task-plan-writer.md` hits the step 7 (a) bullet, and every hit of `grep -n '500 words' plugin/agents/task-plan-writer.md` sits in that bullet.
- `grep -n 'plus the index\|plus the story index' plugin/agents/task-plan-writer.md` finds no hit.
- Run the bullet's own `awk` command against `plugin/samples/sample_story_plan.md` and get a count. This shows the command runs as written; the sample's figure is Task 3's.
- Read the lines this task added: none carries one of the grading phrases listed in the last Work bullet.
