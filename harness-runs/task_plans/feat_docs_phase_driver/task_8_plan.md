### Task 8 — Put a skipped document back and record what a person must read

**Goal:** Add `host/docs_files.py`, the docs phase's file work outside the target list: putting a document back as it was at `HEAD`, choosing review files, and adding entries to `needs_review.md`.

**Constraints.**

- The content of a skipped document must never land in a later commit. A user-review fix run in the same run copy commits every changed and untracked path, so a skipped new document has to leave the disk, and a skipped update has to be restored.
- A skipped update leaves the existing document as it was.
- Never write or delete through a symbolic link: the file behind it may be outside the run copy.

**Where this task stops.** It decides nothing about when a document is skipped or recorded. Tasks 10 and 11 do.

### Targets

- `devscene-flow-host/src/devscene_flow_host/host/docs_files.py` (new)
- `devscene-flow-host/src/devscene_flow_host/host/docs_documents_templates/` (new: `open_findings.md`, `revision_not_made.md`, `review_not_made.md`, `untrusted_report.md`)
- `devscene-flow-host/tests/test_docs_files.py` (new)

**Work:**

- [ ] `put_back(repo_root, rel) -> None`, in this order:
  1. Refuse a path with a symbolic link in any component, changing nothing.
  2. `unstage` it. This comes before the test for deletion, because git does not list a staged new file as untracked, and a refused commit or an agent can have staged it.
  3. When `HEAD` holds the path, write its exact bytes back. When it does not, delete the file only if git now lists it as untracked and not ignored.

  The refusal in step 1 and a git call that fails are each a `RecordError` with a one-line message, and no file is written or deleted.
- [ ] `unstage(repo_root, rels) -> None`: `git reset --quiet -- <rels>` through `run_git`, with `-c core.hooksPath=/dev/null`, because a refused commit can leave its paths staged and `refresh-branch.sh` refuses a staged change. Today's only copy of this is `host/docs_survey_step.py` → `_restore_committed`, which Task 12 replaces with `put_back`.
- [ ] `review_folder(state_dir, slug) -> str` is `<state_dir>/docs_catalog/reviews/<slug>`, with every character of the slug outside `A-Za-z0-9._-` and a leading `.` replaced by `-`, since an agent chose the slug. `next_review_path(repo_root, state_dir, slug) -> str` is that folder's `review_<i>.md`, `<i>` one past the highest index present, `0` with none.
- [ ] `append_needs_review(repo_root, state_dir, entries) -> None` appends each entry to `<state_dir>/docs_catalog/needs_review.md`, creating it when absent and leaving out one the file already holds, so a repeated call adds nothing. Four functions build an entry from the templates, each one list item naming the slug and the branch: a review that still fails after its revisions (the summary and the findings file); a revision that could not be made (the cause, the summary and the findings file); a review that could not be made (the cause); an instruction reported and not followed (the report, verbatim).
- [ ] `test_docs_files.py`, over real git repositories: an update restored byte for byte, non-UTF-8 bytes included; a new file deleted; a new file that is staged deleted too, and gone from the index; a staged update restored; an ignored file and one behind a linked folder left alone; a staged path unstaged with no hook run; `status --porcelain` empty after each put-back; the folder for a slug with `/`, `..` and a space; the next index with gaps; each entry's literal text; a repeated append.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_docs_files.py` passes.
- The templates are read through `importlib.resources`, and no entry text is held in code.

**Deviations from plan:**

- `put_back` also restores the executable bit, since `replace_file` writes mode `0644` and the document would stay changed. A path that is a folder, a link or a submodule at `HEAD` is a `RecordError`, because its content cannot be written back as a file.
- **Assumption:** `append_needs_review` raises the same `RecordError` when the register or a folder above it is a symbolic link, from the constraint against writing through one. Reversible: one call in one function.
- **Assumption:** an entry's values are flattened with `one_line`, so a report with line breaks is verbatim but for those. Reversible: one line in `_entry`.
