# Task plan review — round 2

verdict: FAIL
review_mode: converging

Round 1's Must Fix 1 is resolved in `task_2_plan.md`, `task_3_plan.md`, `task_10_plan.md` and `task_12_plan.md`. Round 1's Must Fix 2 is resolved for the case it quoted, a target's document or the `INDEX` with `HEAD`'s text on disk. The new list entry leaves out the other files with the same gap, which is the finding below. Derivation entries A and B were re-run and entry C re-walked: every site they reach has a row.

## Must Fix
1. **`task_3_plan.md` — the new "only staged" case names the documents and the `INDEX`, but the target list, the register and the review folders lose a staged version the same way**
   The reason the new text gives, "only the disk is compared with `HEAD`", holds for all three answers of `docs_phase_changes`, since each starts from `uncommitted_changes`. A version of the target list, of `needs_review.md` or of a file in a target's review folder that the user staged, with `HEAD`'s text on disk, is therefore seen by no guard.
   The run then drops it. Every commit of the phase names the list, the register and the target's review folder (`host/docs_document_commits.py` → `save` and `_commit_list`). `scripts/commit-on-branch.sh` expands the folder to every file in it and calls `hr_commit_paths_var` with the index sync `always`, which writes the disk's bytes over the index entry of each path, changed or not (`scripts/lib/harness-run-lib.sh`). After a refused commit `_unstage` drops the same entries, and `put_back` does so for the list.
   The entry also requires "`HEAD`'s text on disk". A new document that is staged and then deleted from the disk, at a path `HEAD` does not hold, is no change to `uncommitted_changes` either (absent on both sides), and `put_back` unstages it too.
   The task prompt asks that a user's change is not discarded "in the documents, the target list, the registers and the review folders as in any other file", and that the documentation lists the cases the run cannot tell apart. Task 18 holds `docs/cli.md` to exactly this list, so these cases reach no reader.
   **Raised against:** "a version of a target's document or of the `INDEX` that is only staged, with `HEAD`'s text on disk, which is not seen because only the disk is compared with `HEAD`, and which the run unstages when it starts on that document"
   **Must hold:** For every kind of file the phase puts back or commits (the target list, a target's document, the `INDEX`, `needs_review.md`, a file in a target's review folder), a version that is only staged while the disk equals `HEAD`, both lacking the file included, is either asked about or named in the docstring list with what happens to it.
   **Class:** Wrong behaviour
   **Failure:** If the running program commits the phase's list with `needs_review.md` and a target's review folder while the user has a version of one of them only staged, then the index entry is overwritten with the disk's text, the staged version is lost with no question, and no document names the case.
   **Fix:** In `task_3_plan.md`, widen the docstring case to every file the phase puts back or commits: a version of the target list, a target's document, the `INDEX`, `needs_review.md` or a file in a target's review folder that is only staged, while the disk is as at `HEAD` (or neither holds the file). Say that the run unstages a document when it starts on it, and replaces the staged version of the others with the disk's text at its next commit. Widen the matching `**Verification:**` bullet to the list, the register and a review file. Tasks 10 and 18 already take their cases from that list and need no change. Counting such a path as the user's change in its own answer, with a verification case for each, also satisfies this.

## Incidental findings (not gating)
- **`task_12_plan.md`** — the `**Verification:**` bullet "The tree guards these files select pass, each run through the single-file command" repeats what every unit does anyway under `plugin/instructions/unit_loop_core.md` → `## The test-run rule` point 7. It names no guard file, and it can be dropped.
