### 1. A document the user edits while no agent is out is deleted, reverted or rewritten without a question

**File:** `devscene-flow-host/src/devscene_flow_host/host/users_changes.py` (`_is_records_document`) — "if record.step in (OPEN_STEP, FAILED_STEP):"
**Class:** Wrong behaviour
**Failure:** If a user puts a draft at an entry's path after that entry's writer returned a `blocker`, and types the command again, then `next_catalog_entry` deletes the untracked draft, or puts a tracked document back to `HEAD`, and asks nothing.

The task prompt requires: "A change of the user's that the run did not make is neither discarded nor committed". `_is_records_document` counts the document as the run's whenever the progress record is at step `open` or `failed`, whether or not an agent could have changed it. Two ordinary stops leave the record at such a step with no agent out:

- **After a failed writer.** `host/catalog_commits.py` → `leave` puts the document back and writes the record at `open`, and the run stops as `unfinished`. The user then writes or edits that document and types the command again. `users_changes` returns `()`, and `host/next_catalog_entry.py` → `_start` calls `put_back`.
- **After a failed review.** STOP or PAUSE is placed while the reviewer is out, so the run stops with the record at `failed` and no reviser handed out. The user corrects the document by hand and types the command again. `users_changes` returns `()`, and `revise` is dispatched over the user's edit, which the next save then commits.

Both were run with a probe over `run_catalog_row`, using the fixtures of `devscene-flow-host/tests/test_users_changes.py`, by `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/branch_review_probe.py`. It showed:

- after a `blocker`: `users_changes` was `()`, the next call answered `write` with 0 questions, the untracked draft was gone, and the tracked document was back at `HEAD`'s bytes;
- after a review `FAIL` under STOP: `users_changes` was `()`, and the next call answered `revise` with 0 questions. That the edit is then committed was read from `CatalogCommits.save`, not executed.

The run can tell these cases apart, because it knows when it hands an agent out.

**Fix:** record whether an agent may have changed the document since the record last described it, and decide by that instead of by the step.

1. `host/docs_progress.py`: add the last field `agent_out: bool = False` to `TargetProgress`, and state in its docstring: "`agent_out` is true from the hand-out of an agent that writes the document until its answer is accepted or the document is put back." Set `_VERSION` to `3`. In `_decode`, refuse a value that is not a `bool` with `ValueError("agent_out is not a boolean")`, and pass the field on.
2. `host/docs_documents_dispatch.py` → `DocsDocumentsExecutor.run`: inside the existing `try` that calls `_held_record`, when `name != REVIEW_NODE` and `record.agent_out` is false, set `record = replace(record, agent_out=True)` and write it with `self._progress.write(record)`. This comes before `self._inner.run(dispatch)`, so a terminal hand-out has stored it before `TerminalDrive.hold` takes the digests. In the module docstring, under "`DocsDocumentsExecutor.run` narrates", make two changes:
   - replace "narrates the node's `heartbeat` and `TARGET_LINE`, then acts on the inner result:" with "narrates the node's `heartbeat` and `TARGET_LINE`, stores `agent_out` in the record before a `write`, `revise` or `index` agent goes out, then acts on the inner result:";
   - replace "`undelivered` is returned as it came, with nothing recorded." with "`undelivered` is returned as it came, with nothing further recorded."
3. In the same file, `_written` sets `agent_out=False` in both `replace` calls it returns. Every other path keeps the value.
4. `host/catalog_commits.py` → `leave`: set `agent_out=False` in `reopened` only when `put_back` succeeded, otherwise keep `record.agent_out`. Have `_attempt` return whether `act` succeeded.
5. `host/users_changes.py` → `_is_records_document`: after the path test, use

   ```python
   if record.agent_out:
       return True
   return record.digest is not None and document_digest(repo_root / rel) == record.digest
   ```

   Remove the imports this leaves unused. In the module docstring, replace the sub-item "the record's document at step `open` or `failed`, and at a later step while its digest is the record's;" with "the record's document while `agent_out` is set, and otherwise while its digest is the record's;". In the item "A user's edit of a document an interrupted writer left half done", delete the sentence that begins "The record of an entry left open".
6. `devscene-flow-host/README.md`, the bullet **What cannot be told apart**: replace "or of one an interrupted or failed writer left at step `open`" with "or of one an interrupted agent left half written".
7. `docs/flow-graph-walker.md` → `### A docs catalog run typed in a terminal`, the bullet that begins "**The run asks about the user's changes**": replace "one of a document an interrupted or failed writer left" with "one of a document an interrupted agent left half written".

**Tests:**

- `tests/test_users_changes.py`: give `_AT_OPEN` `agent_out=True` where a case plants a half-written document (`test_a_half_written_document_is_the_runs`, `test_an_interrupted_writers_document_is_put_back_and_written_again`), and `agent_out=False` in `_PASSED`. Add these cases, each asserting one question, the user's bytes on disk and an unchanged `HEAD`:
  - a writer's `blocker`, then a user's draft at the entry's path, untracked and tracked, then a new call;
  - a review `FAIL` taken under `state/STOP`, then STOP removed, a user's edit of the document, and a new call.
- `tests/test_docs_progress.py`: move the pinned version to `3` and the refused neighbours to `2` and `4`, and add `agent_out` to the stored document and to the wrong-type cases.
- Update any literal progress record in the other suites of `devscene-flow-host/tests/` that this changes.
