# Review plan meta-review — iteration 0

## Should Fix

1. **The fix leaves one case of its own failure open and does not say so** — refers to review finding #2, `finding_2.md`.
   Fix step 1 keeps a new document that is staged on disk while it cannot be unstaged. The finding quotes the task prompt's rule that "the content of a skipped document never lands in a later commit", and that case still breaks it. A probe, run with `bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<name>.py`, called `close` under `.git/index.lock` with the proposed `put_back` patched in memory. An update, staged or not, went back to its `HEAD` bytes, and an unstaged new document was deleted. A staged new document still held `# Half` with its entry at `[-]`. By reading only: `cli/templates/scripts/commit-on-branch.sh` stages into the checkout's own index, so a commit killed after staging can leave this state.
   **Fix:** in `finding_2.md`, state under **Problem** or **Fix** that a staged new document under a lock is a remaining case, and why it is accepted.

2. **The index gives no clean-pass rationale for four touched layers** — refers to "Structure", the index `feat_docs_phase_driver_skeptic_review.md`.
   The diff touches `cli`, `plugin`, `devscene-run-report` and `general`, and both findings are in `devscene-flow-host`. The Context says only that graph nodes and functions are reached and that cited decisions hold. It names no check for the other four layers. This is not a Must Fix: reading the commit wrapper, commit library and `plugin/` diffs showed no missed defect, and the committed code review records clean passes for `cli`, `devscene-run-report` and `general`.
   **Fix:** in the index's Context, add one line per layer naming what was checked there.

## Nice to Have

1. **"The other caller of `put_back`" is one of three** — refers to review finding #2, `finding_2.md`, **Verification**.
   Besides `DocsDocumentCommits`, `put_back` is called from `docs_survey_step.py`, `docs_next_target.py` and `docs_documents_dispatch.py`. No existing case in the last two callers' suites uses a lock, so none pins the old behaviour.
   **Fix:** in `finding_2.md`, write "another caller", or name all three.
