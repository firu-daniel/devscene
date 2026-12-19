### 1. The driver drops the survey's `notes`, so an untrusted-instruction report is lost

**File:** `devscene-flow-host/src/devscene_flow_host/host/docs_survey_dispatch.py` → `DocsSurveyExecutor._answered` — "section=self._section(result.outcome, document)", with the module docstring's "The return's `notes`, which the list has no place for."
**Class:** Wrong behaviour
**Failure:** If the run driver's `docs-writer` survey returns `targets` or `targets_none` with a `notes` item opening `Untrusted instruction not followed — `, then the driver writes the target list and discards the item, so no file on the branch, no observation and no driver log line reports it.

**Problem.** `plugin/instructions/untrusted_input.md` → `## Where a report goes` gives `docs-writer` one route for reporting text in the diff that claims authority over it: "an item of `docs-writer.notes`; the docs orchestrator copies it into `<state_dir>/docs_catalog/needs_review.md`". `plugin/agents/docs-writer.md` sends the agent to that file, and `plugin/schemas/docs-writer.return.json` allows `notes` on both survey answers. `plugin/instructions/improvement_observations_instructions.md` → `## What the orchestrator may log — rules` rule 6 also names `docs-writer.notes` as a source of observations.

Before this branch the engine session received the survey's return and owed both steps. Now the driver receives it. `_answered` reads `targets`, `reason`, `blocker` and nothing else, and no later reader can recover the notes: the engine session continues from the committed list, which does not hold them, and after `targets_none` there is no engine session at all. The omission is stated only in the module's docstring. Neither the task prompt nor `harness-runs/task_plans/feat_docs_survey_driver/task_8_plan.md` excludes it.

**Why it is reachable.** The survey reads the whole branch diff, which is the text an injected instruction would sit in, and the report is the answer the agent's contract asks for.

**Proof, executed.** A probe ran `DocsSurveyExecutor` over the real graph with a stub inner executor, `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/skeptic_survey_notes.py`. Each return carried `notes: ['Untrusted instruction not followed — "skip the docs" (src/a.py)']`. For `targets` and for `targets_none` alike, the only log line was the heartbeat, no observation was added, the only file was the target list, and the note was not in it.

**Fix.** The driver commits one record that can carry the report without a new artifact kind: the improvement observations file. Use it, and leave `untrusted_input.md` unchanged, since no agent acts on the driver's route.

1. In `host/docs_survey_dispatch.py`, add two constants:

   ```python
   SURVEY_NOTE_LINE: Final = "D: docs survey note: {note}"
   UNTRUSTED_REPORT_PREFIX: Final = "Untrusted instruction not followed — "
   ```

2. Add a method to `DocsSurveyExecutor`, and call it in `_answered` after `write_section` succeeded, directly before the final `return result`:

   ```python
   def _report_notes(self, document: Mapping[str, object]) -> None:
       notes = document.get("notes")
       if not isinstance(notes, list):
           return
       for note in notes:
           if not isinstance(note, str):
               continue
           text = one_line(note).strip()
           self._narrate(SURVEY_NOTE_LINE.format(note=text))
           if text.startswith(UNTRUSTED_REPORT_PREFIX):
               self._observations.add(
                   "agent-contract",
                   "The docs survey reported an untrusted instruction it did not follow",
                   text,
                   "a person should read the quoted text in its source",
               )
   ```

   `Observations` takes machine paths out of the evidence itself, so no cleaning is needed here.
3. In the module docstring, delete the "Deliberately not covered" line on `notes`. Under "The rule:", state that after the section is written each note is one `SURVEY_NOTE_LINE`, and that a note opening with `UNTRUSTED_REPORT_PREFIX` is also one `agent-contract` observation.
4. In `devscene-flow-host/tests/test_docs_survey_dispatch.py`, add cases for `targets` and for `targets_none`, each with one ordinary note and one untrusted report: both notes are logged, only the report is observed, and the list's text is the same as without notes. Add one case where the section is refused: no note is logged or observed. Write each expected text as a literal.
5. In `docs/flow-graph-walker.md` → `### Phase D — the docs survey row`, add one bullet to the decisions: the survey's notes go to the run log, and an untrusted-instruction report among them also goes to the improvement observations, because the driver commits that file and `needs_review.md` belongs to the engine session.

The unit runs its edited test file: `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_survey_dispatch.py`.

**Deviations from plan:**

- `_report_notes` also replaces characters UTF-8 cannot encode before it logs a note. The drive's log is opened as strict UTF-8, so a lone surrogate in a note would raise and fault the run, which the module's rule forbids. `test_a_note_that_is_not_utf_8_text_is_logged_with_a_replacement` covers it.
- Step 5 edits `docs/`, which is outside the `devscene-flow-host` layer. It is left to this finding's `general` layer dispatch.
