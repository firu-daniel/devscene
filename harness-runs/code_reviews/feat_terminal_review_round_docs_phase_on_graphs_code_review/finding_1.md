### 1. The session does not show the user that the docs phase stopped or that its list could not be read

**File:** `plugin/instructions/user_review_fix_plan_writing_instructions_autonomous.md` (`## The session's part`, step 3) — "that says a survey, a document, a commit or a push of the documentation phase failed, was refused or was skipped"
**Class:** Wrong action from operative text
**Failure:** If the session of a typed round does step 3 after a call printed `note: D: the docs phase stopped: docs.root is not set`, then it shows the user nothing about it, although documents were left unwritten.

Step 3 is the only place that has the session show the documentation phase's notes: `plugin/instructions/terminal_walk.md` has it show `note:` lines only on `action: stopped`. Step 3 names four subjects (a survey, a document, a commit, a push) and three verbs (failed, was refused, was skipped). These notes of a phase that ended early match none of them:

- `D: the docs phase stopped: {cause}` — `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` (`STOPPED_LINE`)
- `D: the docs phase stopped: the target list was not written: {cause}` — `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` (`STOPPED_LINE`)
- `D: the committed docs target list does not parse: {cause}` — `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` (`UNREADABLE_LINE`)

In each case the round goes on, `R5d` is ticked and the open documents are not written. The task prompt asks that the user be told what went wrong in the phase. `docs/cli.md`, **What does not stop the documentation phase.** under **A user-review round typed in a terminal**, promises a note for these cases too.

Confirmed by reading the instruction and the narrated lines; no real session was run.

**Fix:** in step 3, replace the paragraph that opens "When `next:` names a later entry than `R4`" with:

```markdown
   When `next:` names a later entry than `R4`, show the user, word for word, each `note:` line of this session's calls, the earlier ones included, that says one of these about the documentation phase: a survey, a review, a revision, a document, a commit or a push failed, was not made, was refused or was skipped; the phase stopped; its target list could not be read, written or committed; or a file was not put back. Leave out a line that says no survey was needed or that there was nothing to write. Show nothing when there is none.
```

Keep the paragraph's three-space indent and change nothing else in the step.
