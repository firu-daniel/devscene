# Review plan meta-review — iteration 0

## Must Fix
1. **Finding 1's fix uses `git stash push`, which a run copy refuses by design** — refers to review finding #1. File: `harness-runs/skeptic_reviews/feat_docs_target_list_skeptic_review/finding_1.md`.
   The defect the finding describes holds: `plugin/instructions/autonomous_pause_and_ledger.md` → `### 2.2` defers a PAUSE on any tracked change, and `ucl_stage_set` stages every changed path. The fix does not repair it. It adds "run `git stash push --include-untracked -- <the printed paths>`", and supports that only with the profile's `Bash(git stash:*)` allow entry. The sandbox is a second layer, and it refuses the call in a run copy:
   - `cli/src/generators/writeProtection.ts` module header: "a sandboxed `git commit`, `git switch`, branch creation and `git stash push` are refused in a run copy, and no flow issues them". `COPY_GIT_PATHS` write-denies the clone's `.git/HEAD`, `.git/refs/heads` and `.git/packed-refs`.
   - `docs/sandbox-record.md` → "Ref-moving git calls in a run copy are refused, by design." says the same.

   The paragraph's own "Log a failure and go on" then leaves the tree as it was. The edit would also make the header's "no flow issues them" false.

   Confirmed by reading only. Both sources call the `git stash push` refusal derived, not measured (`docs/sandbox-verification.md` row CS16, owed). No stash was run here.
   **Class:** Wrong build
   **Failure:** If the implementer follows `finding_1.md`, then `docs_phase_instructions.md` tells the docs orchestrator to run `git stash push`, which the run copy's sandbox refuses, so the refused document stays in the working tree and the PAUSE is still not honoured.
   **Fix:** in `finding_1.md`, replace the `git stash push` paragraph and correct the **Proof.** paragraph's claim that the profile allows the command. The new fix may use only calls an unattended run copy can make. `git checkout`, `git restore`, `git reset`, `git rm` and `git clean` are on the profile's `ask` list, which `dontAsk` refuses (`cli/templates/claude/settings.autonomous.json`), and `rm` is refused too. For a tracked document, one route to check is writing `git show HEAD:<path>`'s content back with the `Write` tool, then `git add -- <path>`, which leaves neither a working-tree nor a staged change. That route cannot remove a new document, staged or untracked, so the finding must say what happens to one, or narrow its scope and its **Failure:** sentence to the case the fix repairs. Keep the index pointer and readiness entry, and reword their titles if the scope changes.

## Should Fix
1. **No clean-pass rationale for the `devscene-flow-host` layer** — refers to "Structure". File: `harness-runs/skeptic_reviews/feat_docs_target_list_skeptic_review.md`.
   The diff adds `DOCS_TARGETS` to `devscene-flow-host/src/devscene_flow_host/records/branch_artifacts.py`, and the index's "Checked and found sound" paragraph names nothing in that layer. This is not a Must Fix because reading the change found no defect: the value equals the path in `docs_phase_instructions.md` and the `docs-targets` row of `ucl_artifact`, and `devscene-run-report` imports it instead of restating it.
   **Fix:** add one clause to that paragraph of the index recording the `DOCS_TARGETS` check.
