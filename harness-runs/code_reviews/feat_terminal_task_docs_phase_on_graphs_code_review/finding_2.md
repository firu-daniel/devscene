### 2. `docs/cli.md` does not say that the documentation phase can end with documents left open

**File:** `docs/cli.md` (`## 5. The wrapper-script contract`, **A task run typed in a terminal.**) — "**What does not stop the documentation phase.** The session tells you about each of these in a note, and the run goes on:"

The list names a failed survey, a skipped document, a document that still fails its review and a failed push. It leaves out two outcomes in which the run also goes on and ticks `Dd`:

- The phase stops before its last document. `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` (`NextDocsTarget.run`) prints `STOPPED_LINE`, "D: the docs phase stopped: {cause}", and `host/docs_document_commits.py` (`DocsDocumentCommits.close`) prints its own `STOPPED_LINE` when the target list cannot be written. The remaining entries stay `[ ]`, and this run does not try them again once `Dd` is ticked.
- The committed target list cannot be read. `host/docs_survey_step.py` (`DocsSurveyFunctions._unreadable`) prints `UNREADABLE_LINE`, and the graph goes to `tick`.

A user who finds a `[ ]` entry in the list after the run has no text that explains it. No documented step fails, so this is not a Must Fix. It was confirmed by reading the code and the graph, not by a run.

**Fix:** in that list, add these two sub-items directly after the one that opens "A document could not be written, or its commit was refused twice.", at the same indentation:

```markdown
  - The phase could not go on to its next document, for example because `docs.root` was removed during the run or the list could not be written. The documents still `[ ]` in the list are not written, and this run does not try them again. A later hands-on-review round with the documentation phase on takes them over.
  - The committed list could not be read. No further document is written, and the list stays as it is.
```
