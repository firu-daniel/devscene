### 1. The on-disk target list is read and judged in three host modules, around a reader that raises `ValueError`

**Site:**
- `devscene-flow-host/src/devscene_flow_host/records/docs_targets.py` → `_entries`, `zip(starts, [*starts[1:], len(section)], strict=True)`
- `devscene-flow-host/src/devscene_flow_host/host/docs_next_target.py` → `_list_on_disk`, `_section`
- `devscene-flow-host/src/devscene_flow_host/host/docs_document_commits.py` → `_list_text`, `_section`
- `devscene-flow-host/src/devscene_flow_host/host/docs_survey_step.py` → `_decide` (`except ValueError:`), `_held_on_disk`

**Class:** Broken contract
**Failure:** If `devscene-run-summary` reads a committed target list whose `## Survey — task` section has `- result: targets` and no entry, then `read_docs_targets` raises a `ValueError` that `_guarded` does not catch, and the command exits 2 with `internal error: ValueError: …` and writes no summary, instead of rendering the docs line as `could not be read — <cause>`.

**Problem.** Two rules of `.claude/context/devscene-flow-host.md` are broken together.

- `## The internal layers`: "Reading a record into a value is `records`". This branch adds two more `host` copies of the same read: bytes, UTF-8 decode, the messages `<path>: no such file` and `<path>: not UTF-8 text`, then the parse. `docs_survey_step.py` → `_held_on_disk` already held one.
- `## Errors`: "`RecordError` is the one anticipated failure of reading a repository record — absent, or not readable as the harness writes it". For `- result: targets` with no entry the reader's strict `zip` raises a bare `ValueError`. The branch rewrote that function (`_targets` became `_entries`) and kept the fault, then worked around it in three `host` modules, each with the comment "The reader's strict `zip` raises this for `result: targets` with no entry."

The workaround protects only those three callers. `devscene-run-report/src/devscene_run_report/records/task_run_phases.py` → `_guarded` catches `RecordError` and `OSError` alone, as its own layer's document requires, so it is left exposed. The task plans (Tasks 6 and 10) note that the strict `zip` predates the branch; that explains the fault and does not license placing the verdict in `host`.

**Fix.**

1. In `records/docs_targets.py` → `_entries`, raise `RecordError(f"{path}: no entry under '{RESULT_PREFIX} {RESULT_TARGETS}'")` when the section has no entry, before the `zip`. Add the case to the module docstring's list of `RecordError` shapes.
2. In the same module, add one reader of the list on disk, for example `docs_list_text(path: Path) -> str | None`: the file's bytes decoded as UTF-8, so `\r\n` survives; `None` when the file is missing; `RecordError(f"{path}: not UTF-8 text")` when it does not decode; any other `OSError` unchanged.
3. Use it in the three `host` modules and delete their own decode blocks. Each caller keeps its own rule for a missing file: `NoDocsTargetList` in `docs_survey_step.py`, `RecordError(f"{self._path}: no such file")` in the other two.
4. Delete the three `except ValueError` blocks and `docs_survey_step.py` → `NO_ENTRY_CAUSE`. The `_decide` log line keeps its present text, since the `RecordError` carries the same cause. The `section is None` check in `docs_next_target.py` and `docs_document_commits.py` stays, for a list with no targets section for this run; the `not section.targets` half becomes unreachable and goes.
5. In `host/docs_target_edits.py`, change the docstring sentence "A text with no task section of targets, or one with no entry, is a `ValueError`": a section with no entry is now the reader's `RecordError`.
6. Tests, all under `devscene-flow-host/tests/`:
   - `test_docs_targets.py`: a no-entry case asserting the exact `RecordError` message through `parse_docs_targets` and `parse_docs_section`, and cases for the new reader (present with `\r\n` kept, missing, not UTF-8).
   - `test_docs_next_target.py`: the case for `- result: targets` with no entry expects the new cause in place of `no targets for this run`.
   - `test_docs_survey_step.py`: the `_NO_ENTRY` case keeps its expected line.

**Verification:** the edited test files pass, each through the single-file command, and the type check is clean.
