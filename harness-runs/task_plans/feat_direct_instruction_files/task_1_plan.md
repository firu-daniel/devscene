### Task 1 — Grade unneeded text in agent, command and instruction files Must Fix in every diff reviewer

**Goal:** Make the branch reviewer report text a change adds to an agent, command or instruction file that its reader does not need, graded Must Fix, and remove every rule in the grading file and the other diff reviewers that would grade it lower.

**Background for the implementer, not text for the files:**

- `finding_grades.md` downgrades a finding whose failure sentence cannot be completed. Text nobody acts on causes no visible failure, so without a stated sentence this finding always falls to Should Fix.
- The **Prose volume — the receiving side.** paragraph is one wording carried by three agents. It must stay byte-identical in all three.
- The `### Must Fix triggers` tables are machine-checked: every graded line needs a covering row. The check accepts a row as covering a whole labelled paragraph only when the cell opens with `Every ` or `Each `, or holds nothing but the label. The cell below is spelled for that.

**Where this task stops.** Task 2 owns `task-plan-writer.md` and `task-plan-reviewer.md`, and relies on the second calibration row below. Task 3 owns `layer-implementer.md`. Task 4 adds the static check over the wording.

### Targets

- `plugin/instructions/finding_grades.md`
- `plugin/agents/branch-reviewer.md`
- `plugin/agents/layer-reviewer.md`
- `plugin/agents/skeptic-reviewer.md`

**Work:**

- [ ] `finding_grades.md` → `## Never a Must Fix on its own`: end the bullet *"A sentence that only describes the project and has become false, including a stale count."* with `, unless the change adds it to an agent, command or instruction file` before its full stop. Change no other bullet.
- [ ] `finding_grades.md` → `## Calibration`: append these two rows, exactly:
  - `| A change adds text to an agent, command or instruction file beyond what its reader must do, the facts it needs to do that, and every edge case. | Must Fix, **Broken contract**: "If <reader> loads <file>, then it reads <quoted text>, which changes nothing it does." |`
  - `| A task asks for such text. | Must Fix, **Wrong build**: "If the implementer follows <task>, then <file> gains <quoted text>, which changes nothing its reader does." |`
- [ ] The three reviewers → **Prose volume — the receiving side.**: replace the words `Prose no reader test keeps is padding: **Should Fix**, never Must Fix` with the text below, and leave the rest of the paragraph as it is, the opening sentences and the `— except prose that also creates a second owner …` ending included:
  - `Text the change adds to an agent, command or instruction file beyond what its reader must do, the facts it needs to do that, and every edge case is a **Must Fix**: quote it, and give the instruction that replaces it or say that none does. Any other prose no reader test keeps is padding: **Should Fix**, never Must Fix`
- [ ] The three reviewers → `### Must Fix triggers`: append the row `| Each **Prose volume** addition to an agent, command or instruction file | Broken contract |`.

**Verification:**

- `git grep -n 'Prose volume — the receiving side' -- plugin/agents` prints one line per reviewer named in Targets, and the three paragraphs are byte-identical after the file name and line number.
- `git grep -n 'Prose no reader test keeps' -- plugin` prints nothing.
- Each of the three `### Must Fix triggers` tables carries the new row, its class spelled as `finding_grades.md` spells it.
- Reading `finding_grades.md` from top to bottom, no rule grades the first new calibration row's finding below Must Fix.
- No heading in the four files was renamed, and no existing wordy passage was rewritten.
