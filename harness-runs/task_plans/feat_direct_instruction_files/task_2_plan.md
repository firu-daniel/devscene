### Task 2 — Plan only what the reader of an agent, command or instruction file needs, and review plans for it

**Goal:** Make the task-plan writer plan only text the target file's reader needs, and make the task-plan reviewer report, as a Must Fix, a task that asks for anything else.

**Depends on:** Task 1, which adds to `plugin/instructions/finding_grades.md` → `## Calibration` a row grading *"A task asks for such text."* as Must Fix, **Wrong build**, with its failure sentence. The reviewer already grades by that file, so this task names the same class and does not repeat the sentence.

**Background for the implementer, not text for the files:**

- The defect this prevents: a task listed a script's behaviour as what an instruction file "must describe", the implementer followed it, and no review reported it.
- The `### Must Fix triggers` tables are machine-checked: a graded bullet is covered by a row whose cell is exactly the bullet's bold label, as the existing **No write-then-delete verification** pair shows. The check also reads `task-plan-writer.md`, so the writer's new bullet carries no grade.

### Targets

- `plugin/agents/task-plan-writer.md`
- `plugin/agents/task-plan-reviewer.md`

**Work:**

- [ ] `task-plan-writer.md` → `## Process` step 5: add one bullet to the plan-risk checklist, directly after the **Conventions-document prohibition:** item and its sub-bullet:
  - `**Agent, command and instruction files:** a task that changes an agent, command or instruction file plans as that file's text only what its reader must do, the facts it needs to do that, and every edge case. State how a script or another component behaves as background for the implementer, never as text the file must carry. Where that behaviour needs recording, plan it into developer documentation or the code.`
- [ ] `task-plan-reviewer.md` → `### Completeness (Must Fix)`: add one bullet directly after the **No write-then-delete verification.** bullet:
  - `**No text without a reader.** A per-task file that asks an agent, command or instruction file to carry text beyond what its reader must do, the facts it needs to do that, and every edge case is a **Must Fix** naming the task file and the bullet. Its fix drops that text or gives the instruction that replaces it, and moves behaviour worth recording to developer documentation or the code. Background the task gives its implementer is not a finding.`
- [ ] `task-plan-reviewer.md` → `### Must Fix triggers`: add the row `| **No text without a reader** | Wrong build |` directly after the **No write-then-delete verification** row.

**Verification:**

- Each file states its rule once: `git grep -n 'the facts it needs to do that, and every edge case' -- plugin/agents/task-plan-writer.md plugin/agents/task-plan-reviewer.md` prints one line per file, and each line also carries `agent, command or instruction file`.
- The bold label in the triggers row matches the bullet's label without its closing full stop.
- Read together, the two bullets admit the same text and cover the same files, and both allow background addressed to the implementer.
- No heading was renamed, and no other bullet of either file changed.
