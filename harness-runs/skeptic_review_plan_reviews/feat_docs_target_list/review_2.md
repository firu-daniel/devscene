# Review plan meta-review — iteration 2

## Must Fix
1. **Finding 1's fix depends on a raw `git add`, which is refused in a remote job, so the document stays changed there** — refers to review finding #1. File to change: `harness-runs/skeptic_reviews/feat_docs_target_list_skeptic_review/finding_1.md`.
   Step 1 of the fix writes `HEAD`'s content back, then runs `git add -- <output_path>` as its own Bash call. The finding shows that call is open only in a local run copy (`docs/sandbox-verification.md` row CS3). The docs phase also runs in a remote job: `qa` is the only phase a job skips (`plugin/instructions/autonomous_pause_and_ledger.md`, the `remote-skipped:` line). There the sandbox refuses the call: row CS6 records "`git add` refused at layer sandbox, index unchanged", and row CS6 (runner) records the same on a GitHub-hosted runner. After a ref lock the refused update is then still staged.
   A job honours a PAUSE as a local run does, and a hosted job drops its own to continue in the next job (`docs/remote-execution.md` → "the job drops its own `PAUSE`"). The **Scope** paragraph names two unrepaired cases and not this one. `harness-runs/lessons.md` → `## Unattended control loops` requires a recovery to cover "the local watcher and the remote job alike".
   The call also contradicts the rule the edited section cites: `plugin/instructions/docs_orchestration_instructions_autonomous.md` → `## Commit mechanics (single source of truth)` says "Commit **only** through the wrapper — never a raw `git add` / `git commit`".
   Proof, executed: `bash scripts/scratch-run.sh harness-runs/scratch/meta_review_job_add_refused.py` ran the shipped `commit-on-branch.sh` in throwaway repositories, each an ordinary checkout, not a job. The refused `git add` was simulated by leaving the call out; the refusal itself was read from the rows above.

   | Case | Whole-tree `git status --porcelain` afterwards |
   |---|---|
   | Ref lock, then the fix's other steps without the `git add` | `MM docs/a.md` |
   | Ref lock, no `git add`, the step 2 wrapper call also naming the document | no output |
   | Writer `error`, no review, the same wrapper call | no output; that call exited 3 |

   **Class:** Wrong build
   **Failure:** If the implementer adds finding 1's block as written, then in a remote job, after an update's commit is refused twice by a ref lock, the `git add` is refused, `git status --porcelain` still prints `MM <output_path>`, and a PAUSE is still not honoured.
   **Fix:** in `finding_1.md`, drop the `git add` from step 1 and name `<output_path>` in step 2's wrapper call beside `needs_review.md` and `reviews/<slug>/`, only where step 1 wrote `HEAD`'s content back. Never name it for a new document or one left as it is, because the call would commit that document. The wrapper runs outside the sandbox and syncs the index for the paths it is given, so this covers a local run and a job. Re-run the finding's probe on the changed sequence, its lock-still-held case included: the document may then stay staged, so correct the **Scope** paragraph and the **Proof** table to what it shows. Remove the `git add` bullets from the list of calls open to a run copy.
