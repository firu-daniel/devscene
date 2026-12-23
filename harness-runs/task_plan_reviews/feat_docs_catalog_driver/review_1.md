# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_2_plan.md` — the engine session undoes an uncommitted tick only after its own screen has committed it**
   Task 2 puts the undo in `## Resume` of `docs_orchestration_instructions_autonomous.md`. An engine session that the driver did not start reads that file at step 5 of `plugin/commands/branch-start-docs-autonomous.md`. Before step 5 it runs the prompt-injection screen, and step 4 of `plugin/instructions/prompt_injection_screen.md` commits every modified tracked file held `SAFE` as `rescreened-input`. The checklist is screened at every launch, so a tick left on disk is committed there without its document. `HEAD` then holds the tick, and the comparison in `## Resume` finds nothing to undo. The step can only find a tick after a driver hand-off, where Task 12 has already undone it.
   An engine session follows a killed driver whenever the next launch is not ready for the driver or the key was turned off (`autonomous-watcher.sh`, the `planning driver off for '<branch>'` lines).
   **Raised against:** "In `## Resume`, before the first `[ ]` entry is looked for: change an entry that is `[x]` on disk but `[ ]` in the committed checklist (`git show HEAD:<checklist>`) back to `[ ]`."
   **Must hold:** on every launch of a docs catalog run, one the driver did not start included, a tick no commit holds is undone before any commit can carry the checklist, and the checklist is still not read before its screen has passed.
   **Class:** Wrong behaviour
   **Failure:** If an engine session launches without the driver after a drive was killed between the tick and the commit, then step 4 of the screen commits the ticked checklist alone, so the branch holds a ticked box without its document and the entry is never written, against the prompt's "No commit on the branch ever holds a ticked box without its document, also after the driver was killed between the tick and the commit".
   **Fix:** In `task_2_plan.md`, move the undo to between the screen's `SAFE` verdict on the checklist and the commit of step 4, for the `docs` engine only. `plugin/instructions/prompt_injection_screen.md` step 4 is the place that satisfies both halves of the property. Add that file to `### Targets`, and drop the `## Resume` bullet, which then has nothing left to do. Add a Verification bullet that walks the order: verdict, undo, commit, first open entry. In the story index's `## Scope register`, change row 19 (`plugin/instructions/prompt_injection_screen.md`, now "the screen does not change") to `change`, Task 2, and correct row 1's site if `## Resume` no longer changes. If the undo goes into `plugin/commands/branch-start-docs-autonomous.md` instead, change row 17 the same way.

## Should Fix
- `task_6_plan.md`: "are not edited, except where one spells a whole stored record" still leaves open whether three suites outside `### Targets` are edited. None of the three spells a stored record: only `test_docs_progress.py`, a target, holds the version literal. Say that they are not edited.
- `task_12_plan.md`: say that discarding the row's saved walk does not drop an unanswered park, because `run_single_row` finds one by its open question (`host/row_walk.py` → `open_park_nodes`), and test it at the engine level. Task 11 tests it only for the row.
- Story index, `## Scope register` row 16: the reason names only the resolved-check rule. The same document's **A failed function call parks and resumes at its own node, in every flow, except in two setup rows.** also becomes false, because Task 12 discards the documents row's walk and every launch enters at `next`. Add it to the reason and to the `corpus_staleness` entry.

## Nice to Have
- `task_4_plan.md`: `existing_documents` could say in its own words that the token's paths are relative to `docs_root`. The bullet leaves it to the parameter and the cited section.
- `task_1_plan.md`: the wrapper takes the title from the document's first heading, while the engine session uses the checklist's title. One clause saying that the writer's template makes them equal would explain "the subject the engine session uses today".
