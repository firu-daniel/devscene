### Task 10 — Choose the next step of the docs phase from what is on disk

**Goal:** Add `host/docs_next_target.py` → `NextDocsTarget`, the work of the graph's `next` node: from the target list, `HEAD` and the progress record it decides what the docs phase does next.

**Constraint.** The answer comes from disk alone, never from memory, because `next` is where every resumed drive arrives. It never fails the run: an error it cannot get past ends the phase, with the cause logged.

**Depends on:**

- Task 2, the outcomes of `next`: `write`, `review`, `revise`, `index`, `save`, `close`, `done`.
- Task 5: `parse_docs_section(text, path) -> DocsSection(surveyed, follows_another, targets) | None` and `read_survey_range(repo_root, config, branch, *, end=None)`.
- Task 6: `with_index(text, docs_root)`, `is_index_step(target, docs_root)`.
- Task 7: `TargetProgress` and its steps `open`, `written`, `failed`, `passed`, `refused`; `DocsProgressStore`; `describes(progress, surveyed=, target=)`; `document_digest(path)`.
- Task 8: `put_back(repo_root, rel)`, which raises `RecordError`.
- Task 9: `DocsDocumentsState(target, range, written)`, which this task fills before every dispatch.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` (new)
- `devscene-flow-host/tests/test_docs_next_target.py` (new)

**Work:**

- [ ] `NextDocsTarget(*, repo_root, state_dir, branch, state, progress, narrate, observations)` with `async run() -> Completed`. Read the list on disk. When it is missing, does not parse or has no task section with targets, put it back to `HEAD`'s and read again. Fill `state.range` with the section's `surveyed` commit as `end`; when git does not know that commit, log it and use `HEAD`.
- [ ] Take the first case that holds. `P` is the progress record when it describes the target, and its document still has `P.digest` for the steps `written` and `passed`, or still exists for `failed`:
  1. An entry `[x]` on disk but not at `HEAD`: a commit was cut short, by this driver or by an engine session. `close` when its `P` is `refused`; else `save`, writing a `passed` record with the document's digest when there is no `P`. With no document on disk there is nothing to commit, and `save` would send the walk back here for ever: write a `refused` record with that cause and answer `close`.
  2. The first `[ ]` entry. By `P`'s step: `written` → `review`; `failed` with fewer than `MAX_FIXES` (3) revisions → `revise`, else `save`; `passed` → `save`; `refused` → `close`.
  3. The first `[ ]` entry with no `P`, or with the step `open`: nothing complete is on disk. `put_back` its document, write an `open` record, and answer `index` for `is_index_step`, else `write`. A path that is absolute, holds `..` or is not under `docs.root`, and a document that cannot be put back, is a `refused` record with that cause and `close`.
  4. No `[ ]` entry, and `<docs_root>/INDEX.md` exists, the section has an `[x]` entry and none for that path: write the list with `with_index` and take case 3 with the new entry.
  5. Otherwise `done`, with the progress record cleared.
- [ ] Any `Exception` is `done`, logged `D: the docs phase stopped: {cause}` with one `silent-failure` observation. The targets still open stay open in the list, for the run summary to show.
- [ ] `test_docs_next_target.py`, over real git repositories: one case for each arm above, and: a list an engine session half finished; an uncommitted tick of an engine session, with its document and without it; a half-written update put back before `write`; a document changed after its review, written again; a stale record of another survey ignored; the index not asked for twice, nor when every target was skipped, nor when no index exists; a survey's own index entry going to `write`.

**Deviations from plan:**

- **Assumption:** a record written over an earlier one of the same target keeps that one's `missed` and `reports`, which are still to be recorded; reversible, one line in `_record`.
- **Assumption:** a `P` at the step `open` under an uncommitted `[x]` counts as no `P`, since the tick is newer than the record and `save` has no case for `open`; reversible, one condition in `_cut_short`.
- `records/docs_targets.py` → `_entries` raises `ValueError`, not `RecordError`, for `- result: targets` with no entry (its strict `zip`), since before this branch. `NextDocsTarget` reads that as a list with no targets and puts it back. The reader itself is unchanged: it is not a target of this task, and the survey step and the run summary read through it.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_next_target.py` passes.
- Two calls with nothing changed between them give the same answer.
