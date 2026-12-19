# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`put_back` leaves a staged new document on disk** — `task_8_plan.md`
   The deletion test runs before the unstage. `git ls-files --others` does not list a path that is in the index, so a new document that is staged is not deleted, and the unstage that follows turns it into an untracked file. Two routes stage it. The commit wrapper's exit 4 leaves the given paths staged (`cli/templates/scripts/commit-on-branch.sh` → **LOUD-FAILURE CONTRACT**), and Task 11 unstages only after it has written the `refused` record, so a drive killed between the two resumes at `close` with the path staged. A `docs-writer`, which has `Bash`, can also stage its file and then return `blocker`.
   **Raised against:** "When it does not, delete the file only if git lists it as untracked and not ignored. Then `unstage` it."
   **Must hold:** after `put_back` of a path `HEAD` does not hold, a file that is not ignored is gone from the disk and from the index, whether or not it was staged when the call began.
   **Class:** Wrong behaviour
   **Failure:** If the running driver calls `put_back` for a skipped new document that is staged, then the file stays in the run copy as an untracked file and the next user-review fix run commits it, against "The content of a skipped document never lands in a later commit".
   **Fix:** In `task_8_plan.md`, make `put_back` unstage the path first and then decide on deletion, keeping the symbolic-link refusal ahead of both. Add a case to `test_docs_files.py`: a new file that is staged is deleted, and `git status --porcelain` is empty afterwards.

2. **A missed slug the list cannot hold has no route** — `task_6_plan.md`
   `with_missed` builds its entries with the checks of `docs_target_list.py`, whose `_entry` raises `ValueError` for a slug that is empty after cleaning or holds a backtick. The reviewer's schema asks only for `minLength: 1` (`plugin/schemas/docs-reviewer.return.json` → `missed_docs`), and Task 9 only flattens the text and takes machine paths out of it. No task says what happens to such a slug. Task 11 calls `with_missed` inside `save()`, where a list that cannot be written is `refused`, and again inside `close()`, where it is `stopped`.
   **Raised against:** "Build new entries with `docs_target_list.py`'s entry template and checks, widened to a skipped entry with the path `none`."
   **Must hold:** no value a review returns in `missed_docs` can stop the reviewed document from being committed, or end the phase while targets are open.
   **Class:** Wrong behaviour
   **Failure:** If `docs-reviewer` returns `missed_docs` with the item `` `limits` ``, backticks included, then `with_missed` raises `ValueError` in `save()` and in `close()`, so the reviewed document is not committed and the phase ends with its other targets open.
   **Fix:** In `task_6_plan.md`, state that `with_missed` never raises for a slug: it strips surrounding backticks and white space, and leaves out a slug that is then empty or still holds a backtick. Add both cases to `test_docs_target_edits.py`.

3. **`close()` has no answer when there is no progress record** — `task_11_plan.md`
   `close()` takes its target and its cause from the progress record, and clears the record before it answers. A drive killed after the clear and before the walk saves `closed` leaves a saved `Call` at `close`, which the next drive continues directly (`devscene-flow-host/src/devscene_flow_host/host/single_row.py` → "a saved `Call` is continued with `outcome=None`"). The record is then gone and `DocsDocumentsState` is empty. `save()` states this case (`recheck`); `close()` does not. Its one nearby clause can be read as skipping whatever target is open next.
   **Raised against:** "Write the list with the entry `[-]` and the record's cause (`no cause was recorded` without one)"
   **Must hold:** `close()` is safe to run again after it has finished: with no record, or a record whose target is not in the list, it changes nothing and gives an outcome from which `next` decides.
   **Class:** Wrong build
   **Failure:** If the implementer builds `close()` as written, then a drive that continues a saved `close` whose record is already cleared has no target to close, and it either raises out of the function or marks the next open target `[-]`, which was never tried.
   **Fix:** In `task_11_plan.md`, add the arm: with no progress record, or one whose target the list does not hold, `close()` writes and commits nothing and answers `closed`. Say that `no cause was recorded` is only for a record whose `cause` is `None`. Add a case to `test_docs_document_commits.py` for a `close()` repeated after it finished, with a second target still open and left `[ ]`.

## Should Fix
1. **The scope register misses a document that states where a commit subject comes from** — story index, `## Scope register`
   `docs/sandbox-record.md` (**The trailer rests on the commit point.**) says every `--artifact` commit's subject is built "from the plan and its artifact table". Task 1 makes `docs-document` take its subject from the document's first heading, so the sentence becomes false. No step in it fails. No derivation entry reaches the site. A corrected second entry that does: `git grep -lE "docs-targets|docs_targets|DOCS_TARGETS|needs_review\.md|artifact table" -- '*.md' '*.txt' ':!harness-runs' ':!examples'`. It also reaches `docs/watcher.md` (the `commit-on-branch.sh` row, already Task 18's), `ROADMAP.md`, `cli/templates/claude/context/conventions.md` and two research records.
2. **Task 12 allows names that differ from the contracts it restates** — `task_12_plan.md`
   "Follow the landed names where they differ" weakens the interface stated on both sides. Tasks 9 to 11 should fix the constructor arguments of `DocsDocumentCommits`, which Task 11 does not list.

## Nice to Have
1. `task_10_plan.md`: case 3 says `put_back` is called before a path is checked; state the path check first, so a path outside `docs.root` is never restored or deleted.
