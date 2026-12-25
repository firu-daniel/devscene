### Task 5 — Protect the user's own changes in a terminal docs run

**Goal:** In a terminal run, a file the user changed is never put back and never committed by the documents row. The run asks about it instead. An edit of the checklist made while the run is going is screened before anything reads or commits it.

**Depends on:** Task 2, which defines `TerminalRecord.users_paths: tuple[str, ...]` and `TerminalRecordStore(repo_root, state_dir, branch).read()`; Task 3, whose `TerminalDrive.hold` fills `users_paths` at every hand-out with the paths that are uncommitted at that moment, and whose `resumes(flow)` says whether a row continues; and Task 4, which gives `RowRequest` its `terminal` and its `screened_checklist`, the SHA-256 of the checklist the run may commit. This task only reads that field off the request. Task 7 has `run_engine` fill it: from the setup row's outcome, or on a resumed documents row from `TerminalRecord.checklist` on disk.

**Why it is needed.** A headless run owns its working copy, so its `next` step puts back whatever it finds at the document's path, and its commits take the registers as they are on disk. In the user's own checkout the same steps would delete a draft or commit an unfinished edit.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/users_changes.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/catalog_run.py`
- `devscene-flow-host/src/devscene_flow_host/host/single_row.py`
- `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py`
- `devscene-flow-host/tests/test_users_changes.py` (new)
- `devscene-flow-host/tests/test_docs_documents_dispatch.py`

**Work:**

- [ ] `users_changes.py` → `users_changes(repo_root, state_dir, branch) -> tuple[str, ...]`: the uncommitted paths (`records/git_tracked.py` → `uncommitted_changes`, less `stored_as_committed`) that the documents row would put back or commit and that the run did not make. The paths it looks at are the document of every open entry, the `INDEX` when its entry is open, `needs_review.md`, `parity_gaps.md`, the review folder of the entry being worked on, and the branch's run summary.
- [ ] What counts as the run's own, read from the docs progress record and `HEAD`, so that it also holds after a headless run stopped halfway:
  - the record's document at step `open` or `failed`, and at a later step while its digest is the record's;
  - the record's review folder;
  - `needs_review.md` and `parity_gaps.md` when they are `HEAD`'s text plus only lines the record's own save would add (`report_entries`, `ending_entries` and the gap lines of `append_parity_gaps`);
  - a run summary that is `HEAD`'s text plus only the `DOCS_CATALOG_HEADING` section, with its title line when `HEAD` has no such file.
- [ ] `GuardedCatalogFunctions`, a `FunctionHost` around `CatalogFunctions` that `run_catalog_row` uses only with a `terminal`. Before `next_catalog_entry` and `commit_catalog_entry`, a checklist whose SHA-256 is not the one the run may commit is noted on a `ChecklistEditLatch` the row creates, and the function returns `Failed("agent", …)` without running the inner one. No function raises for it, by the rule `host/push_points.py` → `HeldPushLatch` follows for a held push. `run_single_row` gains `before_acting: Callable[[], None] | None = None`, called right after `raise_after_held_push` and before the exit is acted on; `run_catalog_row` passes one that raises `ChecklistEdited` when the latch is noted, so no question is written. Task 7 answers that exception, raised out of the row, with a new screen. Before those two and the two summary functions, a non-empty `users_changes` answers `Failed("agent", …)` naming the paths and saying: commit them or move them away, then answer. Every one of these nodes routes `error` to `<ask>`, so the run asks and nothing was touched. The SHA-256 the run may commit starts as `request.screened_checklist` and, after a `committed` document, becomes that of the checklist at `HEAD`; `run_catalog_row` gives `TerminalDrive.hold` this current value as `checklist`.
- [ ] `docs_documents_dispatch.py`: `DocsDocumentsExecutor` takes `may_put_back: Callable[[str], bool]`, true for every path by default. `_put_back_named` asks it first, and a path it refuses stays as it is with one narrated line. A terminal row passes a function that refuses the paths that were already uncommitted when the agent went out (`TerminalRecord.users_paths`). When the row resumes, `run_catalog_row` reads that field once from the record on disk, through `TerminalRecordStore.read()`, before the walk goes on and so before a new hand-out writes the record again. A row that starts fresh takes no agent's answer before its first hand-out, so it reads no record.
- [ ] State in the module docstring what cannot be told apart: a user's edit of the very document an agent is writing at that moment, or of one an interrupted writer left half done.

**Verification:**

- `test_users_changes.py`, one case per rule above over a planted repository, each asserting the bytes on disk and `HEAD`: a draft at an open entry's path, untracked and tracked; an edit of a document after its review passed; an edited `needs_review.md`; an unrelated edited file, which is neither named nor touched; a half-written document with an `open` record, which is the run's; a register left by a save that was cut short, which is the run's; and a checklist edited before `next` and before `save`: the guarded function returned a `Failed`, the inner one did not run, `run_catalog_row` raised `ChecklistEdited`, no question file was written and no box was ticked.
- `test_users_changes.py`, over `run_catalog_row` with a new `TerminalDrive` per call and the record `hold` wrote, never a planted one: the user has an untracked draft in the docs tree, at a path no entry names, when `docs-writer` goes out, and its answer names that draft. The attempt fails, the draft's bytes stay on disk, and one line says it was not put back. The same case with a tracked document the user had edited keeps the edit. A file the agent itself created after it went out, and named, is put back as today.
- In every asked case, the file's bytes are the user's and no commit was made.
- `test_docs_documents_dispatch.py`: one new case for a refused put-back; the others pass unchanged.

**Deviations from plan:**

- `host/docs_files.py`, not a target, was changed too: the byte computation of `append_needs_review` and `append_parity_gaps` moved into `with_needs_review`, `with_parity_gaps` and `gap_line`, so `users_changes` compares a register with what the save would write instead of holding a second copy of that rule. What the two functions write is unchanged.
- `GuardedCatalogFunctions` is in `host/catalog_run.py`, beside `CatalogFunctions` and the function names it guards; `ChecklistEditLatch` and `ChecklistEdited` are in `host/users_changes.py`.
- **Assumption:** when the uncommitted changes cannot be read, the guarded function also answers `Failed("agent", …)` and the run asks. Reversible: one `except` branch.
- **Assumption:** a put-back is also refused for a folder that holds a path of `users_paths`. Reversible: one expression in `_executor`.
- **Assumption:** the document of an open entry outside `docs.root` is not looked at, since the row refuses such an entry and touches nothing. Reversible: one condition in `_open_work`.
