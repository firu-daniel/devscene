### 1. Documents the docs phase never reached are missing from what the session's observations read

**File:** `plugin/instructions/plan_orchestration_instructions_autonomous.md` (`## Override I — improvement observations intake (autonomous fork only)`) — "**What went wrong in the documentation phase is taken from committed files too**"
**Class:** Wrong behaviour
**Failure:** If a session that did not see the documentation phase's calls writes the observations by `## Override I` after that phase stopped early, then the intake file has no entry for the targets still `[ ]` in the committed list, although those documents were never written.

The bullet lists three items a session must log from committed files, "whether or not this session saw its calls": a skipped document (`[-]`), a line in `needs_review.md`, and no survey recorded. A fourth outcome also ends the phase with `Dd` at `[x]`: the phase stops before its last document, and the remaining targets stay `[ ]`. Two code paths lead there:

- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` (`NextDocsTarget.run`) — "except Exception as error:" answers `DONE_OUTCOME`, and its docstring says "the open targets stay open". The cause can be a `docs.root` that was removed in the middle of the run, for example.
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` (`DocsDocumentCommits.close`) — "return Completed(STOPPED_OUTCOME)", when the target list cannot be written.

In `cli/templates/scripts/flows/task_docs_survey.graph.json`, `done` and `stopped` both lead to `finish`, and then `tick` ticks `Dd`. Both paths add a `silent-failure` observation, which a headless run writes to its intake file. A typed run keeps no observations (`commands/terminal_run.py` builds a new `Observations()` for each call), so only the `note:` line carries the event. A later session never sees that line. The committed list still shows the open entries, but no instruction tells the session to look for them. The task prompt requires that "what went wrong in the documentation phase still reaches them".

This was confirmed by reading the two modules, the graph and the override. No run was executed.

**Fix:** make these three edits.

1. In `plugin/instructions/plan_orchestration_instructions_autonomous.md` → `## Override I`, add this sub-item directly after the "**A skipped document**" sub-item, at the same indentation:

   ```markdown
     - **A document never reached** — each `[ ]` entry under `## Survey — task` in that target list while `Dd` is `[x]`. `evidence` names the slug and the path, and says that the phase ended before it.
   ```

   Leave the condition on `Dd` as written: with `Dd` at `[-]` the user chose to finish without the remaining documents.

2. In `docs/instruction-files.md`, in the bullet that opens "**`## Override I` of `plugin/instructions/plan_orchestration_instructions_autonomous.md` reads the committed list and `needs_review.md`**", replace "to the `[-]` mark," with "to the `[-]` or `[ ]` mark,".

3. In `docs/flow-graph-walker.md` → `### A task run's documentation phase typed in a terminal`, in the bullet that opens "**The session takes its observations of the phase from the calls' notes and from committed files**", replace "The files are the target list, for a skipped document or a missing survey, and `needs_review.md`." with "The files are the target list, for a skipped document, one the phase never reached or a missing survey, and `needs_review.md`."
