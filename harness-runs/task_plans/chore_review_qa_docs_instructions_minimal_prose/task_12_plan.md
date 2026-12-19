### Task 12 — Bring the screen's steps 3 to 6 and its closing sections to the bar

**Goal:** Cut the instructions to a person, who never opens this file and reads the same text in the park, and leave what the session does with a verdict.

**Depends on:** Task 11, which edited the first half of this file, and Task 1, which copied the citer list and the notes to `docs/instruction-files.md`.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file: an unattended session. A sentence stays only if that agent would do something different without it.

**Literals that stay byte-identical:** every heading but `## Who may cite this`, `### The reviewer's dispatch block` and `## Edit and resume` above all; the fenced dispatch block, the only fenced block under its heading, because the run driver's graph names that heading and a check counts the blocks; the fenced wrapper call; the step numbers; the `PARKED:` line; the subject `chore: Commit re-screened input edit for <branch>`; a citation of `agent_return_contract.md`.

### Targets

- `plugin/instructions/prompt_injection_screen.md`, from step 3 to the end

**Work:**

- [ ] **Step 3.** Keep every bullet and sub-bullet. Cut only reasons: `so remove nothing yourself` becomes ``Remove nothing from it.``; in the last bullet keep the two prohibitions and cut `: the script is its only reader`.
- [ ] **Steps 4 to 6.**
  - Step 4: keep which paths are checked, the bare command, that a line not beginning `??` is the person's edit, one call with one `--path` each, no call without such a path, and never staging an untracked one. Make the exits ``Exit 0 or 3 goes on. Any other exit halts as step 0 states.`` Cut the reasons on untracked paths and the bullet opening `Why the tree must be clean here`.
  - Step 5: keep both bullets. In the docs one keep ``The docs engine records nothing.`` and cut the reason.
  - Step 6: change nothing.
- [ ] **`## Edit and resume`.** Keep the heading. Replace the section with what a session meets:
  - the park file tells the person where to edit and how to resume: add nothing to it;
  - a flagged `answer_<n>.md` is already handled by the script: it is removed unread, and its question is asked again word for word at the next index, with the original origin, so route the new answer as the original's;
  - the one exception is an answer to a screen park, which is removed and not asked again;
  - a new answer is screened at the next launch like any other.
- [ ] **`## No override`.** Keep the first two sentences. Then: an answer to a screen park never lets the run past it; a parked file stays `UNSAFE` until its bytes change, and a launch that finds it unchanged parks again with no agent dispatched. Cut the rest of the list.
- [ ] **`## Who may cite this`.** Delete the section.

**Kept on purpose, and who needs it.**

| Kept text | Who reaches the wrong answer without it |
|---|---|
| Step 3: the dispatch is the block and nothing else, no `context_notes:` | A session that tells the screening agent what to expect. |
| — the whole result written word for word | A session that cleans the reply, which the script then refuses. |
| — not applying the return contract's own steps | A session that dispatches again after a malformed reply, where the script halts. |
| — each exit's route | A session that parks on a discarded answer, or goes on after a halt. |
| — never reading the screened file | A session that reads the very text the screen keeps from it. |
| Step 4: never staging an untracked path | A session that commits an answer file, which must stay out of git. |
| Step 5, the first bullet | A session that writes the record into the ledger itself, where the fork owns the write. |
| Step 5, the docs engine | A session that looks for a ledger that engine does not have. |
| Step 6, nothing else is dispatched | A session that parks and still starts its planner on the flagged file. |
| — headless: the `PARKED:` line, and `<k>` as the number of `parked:` lines | A headless session that ends with no sign of where the question is, or counts the question files that were there before. |
| — headless: ending the session | A headless session that waits for an answer nobody can give it in that session. |
| Step 6, the manual entry point | A hand-started session that goes on when the user says the file is fine. |
| `## No override` | A session that takes a "proceed" answer as leave to continue. |

**Where the cut facts live.** Where the person edits, how the edit is committed and what resumes the run: the park itself, whose text `cli/templates/scripts/prompt-injection-screen.sh` (`pis_screen_park_doc`) writes: *"edit … in the checkout this run executes in … Leave the edit uncommitted: the run commits it"*, *"In a GitHub job: commit the edit … on the branch … itself"* and *"The answer is what resumes the run"*. How a commit in a run copy reaches the branch: `docs/flow-graph-walker.md`, **The two parks' advice is settled.**: *"A commit made in a watcher run's working copy reaches `<branch>` in the main checkout at the next wrapper call"*. That these parks never count as a park loop: `docs/watcher.md` → `## 4. Pausing, parking and the usage gate`: *"A session that raised one made progress however soon it re-parked."* `docs/instruction-files.md` section 8, which Task 1 wrote: an answer to a screen park is never asked again, *"because it decides nothing"*; *"a run already compromised could forge them"*, the record and the park; and *"the number of new or changed files bounds its dispatches"*. The list: the same document, section 1.

**Verification:**

- `git grep -n -F -e '## Who may cite this' -e 'Discarded, never consumed' -e 'That is why this is a tripwire' -- plugin` prints nothing.
- `### The reviewer's dispatch block` is still under `## The steps` and holds one fenced block, unchanged in `git diff HEAD`.
- The files that cite `## Edit and resume` still find what they point at: `task_plan_writing_instructions_autonomous.md` the removed and re-asked answer, `user_review_fix_plan_writing_instructions_autonomous.md` the screen park, whose `Raised by:` line it quotes itself, and `plugin/docs/AUTONOMOUS_FLOW.md` both.
- Each of these has one instruction: a `SAFE` file with an uncommitted edit; a `SAFE` new answer; a flagged answer to an ordinary question; a flagged answer to a screen park; an answered park whose file did not change; a wrapper call that exits 4.
