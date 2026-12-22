# Task plan review — round 0

verdict: FAIL
review_mode: full

## Must Fix
1. **`task_7_plan.md` — the unwritable-write case cannot end with a clean tree by the put-back the task prescribes**
   With `leave_clean`, the task returns a digest `HEAD` holds "to its bytes at `HEAD`" after `not_written`, and names only the present mechanism for it. That mechanism, `ClarificationDigestFunctions._put_back_committed`, calls `records/atomic_file.py` → `replace_file`, the same call `_write_file` makes. `replace_file` creates its temporary file in the target's own directory, so a digest directory that refuses the write refuses the put-back too. The suite's existing unwritable case makes the write fail exactly so (`test_an_unwritable_digest_directory_is_not_written_and_keeps_the_file`, `chmod(0o555)` on the directory). With uncommitted blocks on disk the digest therefore stays modified, the put-back is one `NOT_PUT_BACK_LINE`, and `git status --porcelain` is not empty. `tick` then resolves `R5c`, Task 8's exemption ends, and the next launch parks at `check_tree`, the outcome this task's Goal rules out. The unreadable-questions half of the same case is sound.
   **Raised against:** "an unwritable or unreadable write over a tracked digest with uncommitted blocks answers `not_written` and leaves `git status --porcelain` empty for it"
   **Must hold:** Every failure for which the task requires a clean digest is one its prescribed put-back can clean, and each test expectation is reachable by the behaviour the Work bullets state.
   **Class:** Wrong build
   **Failure:** If the implementer builds the put-back as the task states and writes the case "an unwritable … write over a tracked digest with uncommitted blocks", then `replace_file` raises `PermissionError` in the put-back as it did in the write, `git status --porcelain` still lists the digest as modified, and the required test fails.
   **Fix:** In `task_7_plan.md`, in **The clean tree.**, state a put-back for `leave_clean=True` that does not need the digest's directory to be writable: where the file's bytes already equal `HEAD`'s, do nothing; otherwise use `replace_file`, and where that fails with an `OSError`, write `HEAD`'s bytes into the existing file in place. A failure of that too stays `NOT_PUT_BACK_LINE`. Keep the task run's default path unchanged. In **Tests**, name how the unwritable case is made (the digest directory at `0o555`, the file itself writable, a question with no block yet so that a write is attempted) and keep its clean-tree expectation; add that an unwritable directory over a digest already at `HEAD`'s bytes narrates no `NOT_PUT_BACK_LINE`.

## Should Fix
1. **Story index, `## Scope register` — sites no derivation entry reaches.** D1, D2 and D3 were re-run; every site they reach has a row. These sites state something this branch changes and are reached by none of them:
   - `plugin/instructions/autonomous_pause_and_ledger.md` → §1.3, **A round the run driver started**: Task 5 edits it, no row (row 37 covers the template line only).
   - same file → §1.5, the sentence listing what the run driver flips: Task 5 edits it, no row (row 38 covers the fork table only).
   - `docs/watcher.md` → the round sequence's step 1, *"After an interrupted drive, the check leaves out the files"*: the list of what the working tree check leaves out will lack the digest while `R5o` is resolved and `R5c` open. No task edits it; it belongs to Task 16.
   - `docs/watcher.md` → the paragraph after the round sequence, naming the suites and decision sections: Task 16 edits it, no row.
   - `.claude/context/devscene-flow-host.md` → `## Records, and which one is the truth`, the bullet listing the rows handed `row_ran`: the new row is handed it too. Its row is `no-change`, the reason cell saying what becomes stale, and the item goes to `corpus_staleness` as `stale-rule`.

   Corrected derivation, strictly wider than D1: add `-e "R5o" -e "the check leaves out the files" -e "test_user_review_statistics_interruptions.py"` to D1's patterns, and add an entry D4, `git grep -n -o -e "row_ran" -- .claude/context`. The wider D1 also reaches `plugin/commands/branch-start-user-review-fix-autonomous.md` → `## Retaining improvement observations — read before step 1`, `plugin/instructions/improvement_observations_instructions.md` → its `R5o` mention, and the `R5o` mentions in Override I of `plugin/instructions/user_review_fixes_instructions_autonomous.md`; each is `no-change`, since it states the observations step alone.
