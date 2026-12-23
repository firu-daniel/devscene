### Task 7 — Prove the start through whole drives

**Goal:** Show with a stubbed agent and the real screen script that a whole `devscene-run-driver --engine docs` drive starts the run as specified.

**Depends on:** Task 6, whose command takes `--engine docs` and answers `0` with `consumed:` and `next: checklist` on a hand-off, `3` with `stopped: park` on a park, and `2` with `run-driver: no docs checklist at <path>` on stderr for a missing checklist.

**What Task 8 consumes.** The support module below. It exports a class that plants a run copy on a branch with a git history, beside a main checkout with the screen and commit scripts, and drives `main` once per call. A drive returns its status, stdout and stderr, the prompts of the sessions it launched, and the commits it made. Every drive runs with `PD_BACKOFF_SECS` set to `0`, a drive in a child process included, so a retried session starts with no wait and Task 8 sets nothing itself. A copy can also be cloned to a second directory, to stand for a fresh checkout.

### Targets

- `devscene-flow-host/tests/docs_catalog_drive_run.py` (new)
- `devscene-flow-host/tests/test_docs_catalog_setup_drive.py` (new)

**Source:** `devscene-flow-host/tests/test_user_review_setup_drive.py`, whose planted checkouts, real screen script and recording agent this suite follows. Do not edit that suite.

**Work:**

- [ ] Write the support module, opening with *"The rule this module exists to enforce"*. Plant everything under `tmp_path`, turn `phases.docs` on, commit a checklist at `<stateDir>/docs_catalog/<branch>_docs.md`, and use the checkout's own `flows/` and `plugin/` read-only. The commit wrapper stub accepts only the `rescreened-input` artifact, so any other commit fails the drive. Set `PD_BACKOFF_SECS` to `0` in the module for every drive, as `devscene-flow-host/tests/docs_drive_run.py` and `devscene-flow-host/tests/fix_plan_drive_run.py` do: unset, each retry waits 60 seconds, and the suite named as the source does not set it.
- [ ] Cover the ordinary start: one reviewer session for the checklist, with `Engine: docs` in its prompt; the hand-off; no commit, ledger, observations file or question; the checklist's bytes unchanged. Repeat it with every box ticked, which hands off the same way.
- [ ] Cover the resume: a second launch screens the checklist again, though the first passed it.
- [ ] Cover the unsafe checklist, once by the reviewer's verdict and once by the script's own scan: the run parks, and no agent but the reviewer starts, or none at all for the scan. An answer with the file edited has it screened again, commits the edit as `chore: Commit re-screened input edit for <branch>` and hands off. An answer with the file unchanged parks again with no session.
- [ ] Cover the missing checklist, which starts no session and asks no question, and a reviewer that fails on every attempt, which parks once with the screen's halt question and, once answered, screens again.

**Verification:**

- `devscene-flow-host/tests/test_docs_catalog_setup_drive.py` passes.
- Its header names each behaviour it holds and what it leaves to other suites, and every expected text is a literal written from this plan.

**Deviations from plan:**

- **Assumption:** the support module also commits `state/docs_catalog/README.md`, which `init` leaves in every state directory; it is fixture content and reversible. Without any state directory in the run copy, the missing-checklist drive answers `2` with `[Errno 2] No such file or directory: '…/state/.dispatch_counter.…'` in place of `no docs checklist at <path>`, because `run_setup` resets the dispatch counter before the walk. The source is unchanged.
- **For Task 8:** the driver reads the kill switch once, before the walk (`run_engine` step 1). A probe (`bash scripts/python-service.sh --package devscene-flow-host probe harness-runs/scratch/<file>.py`) that created `state/AUTONOMOUS_STOP` in the main checkout while the reviewer ran got `0` and `next: checklist`, where `STOP` and `PAUSE` got `stopped: stop` and `stopped: pause`. The `stopped: kill-switch` case must therefore plant the file before the launch. The same probe showed `killed_drive`, `clone_afresh`, the `flows` argument and the refusal of another commit work as the module states; no case of this task uses them.
