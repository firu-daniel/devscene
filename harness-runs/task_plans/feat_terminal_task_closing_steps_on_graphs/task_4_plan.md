### Task 4 — Tell the user's changes in the closing files from the run's

**Goal:** One function names the closing files whose uncommitted change is the user's: the branch statistics, the improvement observations, the clarification digest and the run summary.

**Depends on:** Task 1, whose `Observations.users_edit()` answers this for the observations file.

**Where this task stops.** It reads, keeps one small record and answers. Tasks 5 and 6 ask the user, and Task 7 uses the answer for the end-of-run checks and notes the digest of the run reports record.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/closing_files.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/users_changes.py` (only to share the test of a written summary)
- `devscene-flow-host/src/devscene_flow_host/records/run_reports.py`
- `devscene-flow-host/tests/test_closing_files.py` (new)

**Work:**

- [ ] The record: `<stateDir>/.flow_walker_state/closing_files/<quote(branch)>.json`, repo-relative path to the SHA-256 of the bytes the run last left there. `note(rel)` stores a file's digest, `forget(rel)` drops it. It is written whole and under `RefusalStore`'s lock. A record that does not decode reads as empty.
- [ ] `users_closing_changes(repo_root, state_dir, branch, *, main_repo: Path, home: str | None, observations, graphs) -> tuple[str, ...]`, and `runs_closing_changes(…)` with the same parameters, the other changed closing files. `main_repo` is the main checkout and `home` the drive environment's `HOME`, as `ClarificationDigestFunctions` takes them. A change is a path of `uncommitted_changes`, less `stored_as_committed`. Each is the run's when the record holds its digest, or by its own rule:
  - the statistics: the record has no digest for it, and the saved walk of `task_branch_statistics` stands at `write` or `commit`, so an agent was out or its file was about to be committed;
  - the digest: the bytes are what the writer, `host/clarification_digest_step.py` → `_write_file`, would have made: `append_blocks(existing, questions, clean)` with `HEAD`'s text, the question files whose blocks the disk holds (it skips those `HEAD` holds), and `machine_path_cleaner(worktree=str(repo_root), main_repo=str(main_repo), home=home)`, decoded and encoded as the writer does. This rule alone answers for a digest a headless drive left, since only a typed run notes its digest;
  - the summary: `HEAD`'s text, or the title line, followed only by one `## Task run` section. Share the byte test with `host/users_changes.py`, whose own answers stay as they are;
  - the observations: `users_edit()` is false.
- [ ] `runs_closing_changes` also names the run reports record, `run_reports_path` (`<state_dir>/run_summaries/<branch>_reports.json`), when it is changed and the record of digests holds its digest. There is no rule by form for it: a user can write the same JSON. No closing step writes that file, so `users_closing_changes` never names it, and a user's edit of it is left to the end-of-run question. Task 7 notes its digest where the flow host writes it.
- [ ] `records/run_reports.py`: `TASK_RUN_HEADING = "## Task run"` beside `DOCS_CATALOG_HEADING`, with its line in the docstring. Task 16 has the run summary's package import it.
- [ ] The docstring lists what cannot be told apart: an edit of the statistics while the writer is out, or after an interrupted writer or one of a headless run; an edit inside the summary's uncommitted section; an observation added in the run's own form that the record holds; and a version that is only staged.

**Verification:**

- `test_closing_files.py`, over a planted repository, per file: the run's own text by digest, the run's own text by form with no record, and a user's edit of each; a file deleted on disk; one staged and then committed.
- The digest with a quoted END marker, with a question asked after it was written, and with a user's word changed in an older block.
- The digest with no recorded digest, written by the real `ClarificationDigestFunctions` from a question and an answer that name a path in the main checkout and one in the home directory: the run's. The same file with one word changed is the user's.
- A walk at `write` whose file the record knows with another digest is the user's change.
- The run reports record, untracked and as a change to a committed one: named by `runs_closing_changes` with its digest noted; named by neither function with no digest, or once a byte of it has changed.
- An edit of any other file is named by neither function.

**Deviations from plan:**

- `devscene-flow-host/tests/test_run_reports.py`, not a listed target, also asserts the literal of `TASK_RUN_HEADING`, beside `DOCS_CATALOG_HEADING`'s.
- **Assumption:** a closing file that is deleted, or is no regular file, is the user's in every case, also the statistics while the walk stands at `write` or `commit`. The run never leaves one so. Reversible: one condition in `_told_apart`.
- **Assumption:** a summary whose section `HEAD` already holds is the user's when it is changed, because the run writes that section once. Reversible: one condition in `_is_task_run_summary`.
- The docstring also lists a case the plan does not: a digest a headless drive left counts as the user's once a question file it quotes was edited, answered or moved to the archive, because the writer would then make other bytes.
