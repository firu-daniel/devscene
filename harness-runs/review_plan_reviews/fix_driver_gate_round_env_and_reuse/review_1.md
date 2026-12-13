# Review plan meta-review — iteration 1

## Must Fix
1. **Finding 1's new park text is wrong for a run in a GitHub job, where its `.commit` remedy cannot be carried out** — refers to review finding #1. File: `harness-runs/code_reviews/fix_driver_gate_round_env_and_reuse_code_review/finding_1.md`, the `plugin` fix, the `devscene-flow-host` fix step 1 (`rerun_note.md`) and step 4 ("The question file is machine-local.").
   The note says without a condition that "An answer alone runs no gate" and that the resumed phase collects the round's `fail` again, then offers `delete <commit_path>`, an absolute path in the run's checkout. That holds for a local run only. An answered job resumes in a new job from a new checkout. The state bundle it restores does not carry `test_run_logs/` (`cli/templates/scripts/lib/harness-run-lib.sh` → `hr_remote_bundle_write` copies the status, clarifications, pause file, walker state, run log and planning drafts), and git ignores that lane (`.gitignore` → "harness-runs/test_run_logs/*"). So there is no verdict to reuse, the answer alone does run the gates, and the file named is on a runner that has gone.
   Step 4's reason is false there too: `cli/templates/scripts/remote-run.sh` → `forge_question_body` posts the question file's text as a GitHub comment, runner path included.
   The branch already states this exception in `plan_orchestration_instructions_core.md` → `### G.5 Re-run, and the round cap` ("or where the checkout no longer holds that run's files"). The round-cap bullet of `### G.1 Run the gates`, which finding 1's G.2 sentence cites, omits it ("runs the gates again only after one of two acts"), and the review does not report that. `harness-runs/lessons.md` → `## Unattended control loops` requires a recovery to cover "the local watcher and the remote job alike".
   Confirmed by reading the files named above; no job was run.
   **Class:** Wrong build
   **Failure:** If the implementer adds `rerun_note.md` as finding 1 writes it, then the question comment of a `questions` park in a GitHub job tells the user to delete a `.commit` file on a runner that no longer exists, and says the answer runs no gate when the next job runs the gates.
   **Fix:** in `finding_1.md`:
   - Reword `rerun_note.md` so that the reuse and the two acts apply only where the resumed phase runs in the same checkout, and so that it says a run resumed in a new GitHub job starts from a new checkout, runs the gates again, and needs neither act.
   - Put the same condition in the sentence to append in `### G.2`, and add a fix step giving G.1's round-cap bullet the exception G.5 already states, so the two sections agree.
   - In step 4, drop "The question file is machine-local." and say that a job's question is posted to GitHub.
   - Keep step 5's expected bodies equal to the reworded note.

   The index needs no new entry: finding 1's entry and its layer tag already cover these files.
