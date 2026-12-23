### Task 14 — Drive a round's docs phase end to end, with stubbed agents

**Goal:** One planted run that every whole-drive suite of the round's docs phase shares, and the suite that shows a round finishing with no engine session.

**Depends on:** Task 11, the docs row in the user-review table (narration `[rounddocs-drive] `, entry `R5d`); Task 13, the working tree check's new paths.

**Where this task stops.** Tasks 15, 16 and 17 import `ReviewDocsRun` and add no helper to it, so what they need is listed in the first bullets.

### Targets

- `devscene-flow-host/tests/review_docs_drive_run.py` (new)
- `devscene-flow-host/tests/test_user_review_docs_drive.py` (new)

**Work:**

- [ ] `ReviewDocsRun`, over `review_complete_drive_run.py` → `ReviewCompleteRun` with `R5s`, `R5o`, `R5c` and `R5` open, round 2 active and `R5d` open: `phases.docs` on and a `docs.root` in the run copy's committed configuration, `docs=true` on the `- phases:` line of every ledger `plant_round` writes, so the completion check agrees and a case can plant round 3 after a drive with the inherited `plant_round` and `tick`, base documents, an optional documentation index, and a `main` branch at the base commit, which the survey's range needs. It scripts `docs-writer` and `docs-reviewer` beside the agents the parent scripts, and its arguments plant earlier sections of the list and, after them, round 2's own section, all committed before the drive, with their `surveyed` commits real ones and each target's text and mark the case's own.
- [ ] Its commit wrapper also makes the `docs-targets` and `docs-document` commits as `cli/templates/scripts/commit-on-branch.sh` does: the paths of `ucl_artifact` with each `--path`, a missing record skipped, the document's subject from `ucl_document_subject`, exit `3` with nothing staged. A drive can be told, for one or more artifact kinds, which commits of the kind to refuse: single ones by number, or every one from the k-th on. The number counts the wrapper's calls of that kind within the drive, from 1, a second try included, and no refusal outlives its drive. A refused call stages its paths and exits `1`, as `docs_drive_run.py` → `on_commit`'s `refuse` does. The wrapper can also kill the driver at a commit before or after it landed. Two helpers leave the run copy as the watchdog's reset does and as a fresh checkout does; the second may keep the saved walk and progress record, as a GitHub job's restore does. The module docstring lists what it leaves out.
- [ ] The suite's first drive: the gates pass, one survey, the round's section after a task run's, two documents written, reviewed and each committed with its tick, the index updated, `R5d` ticked, then the statistics, observations, digest and completion commits and the configured end-of-run check, answer `next: done`. Assert the sessions in order, every commit's subject and files, the list's final text and no question.
- [ ] A round on a branch with no earlier section surveys the whole branch. With `phases.docs` off and `R5d` `[-]` the round ends `done` with no docs session and no list.
- [ ] After the finished round a second launch runs no session and does not park: the tree holds no modified tracked file.

**Verification:**

- `tests/test_user_review_docs_drive.py` passes.
- Every expected list, command, line and commit is a literal written from `plugin/instructions/docs_phase_instructions.md` and the ledger template; only commit ids are read from git.

**Deviations from plan:**

- The inherited run already puts `main` at the branch's first commit. The base documents are committed on `main` after it and merged into the branch, so `main` is the merge base the survey's range reads and no base document counts as a change of the branch.
- **Assumption:** `RG` is `[x]` unless a case passes `gates_open=True`, as the first drive does. It is a keyword default, so reversible.
