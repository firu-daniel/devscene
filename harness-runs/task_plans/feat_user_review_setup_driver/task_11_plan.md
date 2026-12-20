### Task 11 — Prove a round's start through whole drives, and document it in the package

**Goal:** Show through the run driver's command that a round starts, parks and resumes as required, and describe the engine in the package's README.

**Depends on:** Task 10, after which `devscene-run-driver --engine user_review` walks `user_review_setup` and prints `consumed:` then `next: <entry>` on a hand-off, or `stopped: park` with optional `consumed:` and `held:` lines. Its nodes run in this order: `check_review_file`, `write_ledger`, `commit_ledger`, the screen, `mark_screened`, `commit_marked`, `check_tree`.

### Targets

- `devscene-flow-host/tests/test_user_review_setup_drive.py` (new)
- `devscene-flow-host/README.md`

**Work:**

- [ ] The drive suite, over the real graph and plugin with a planted repository under `tmp_path`, the fake agent session (`fake_claude.py`) and the fake scripts (`drive_scripts.py`). Where a case needs the screen's own file list, run the real `cli/templates/scripts/prompt-injection-screen.sh`, read only.
- [ ] Cases for a start:
  - a first round over a finished task ledger: the round's ledger is committed, earlier screening records are kept, and only new or changed files are dispatched to the reviewer;
  - no review file: one question naming it, no ledger written, no agent dispatched; after the file is added and the question answered, the drive hands off at `R1`;
  - a headless start with `phases.qa` on records `remote-skipped: qa`, `RU` `[ ]` and `R4` `[-]`.
- [ ] Cases for the screen and the tree:
  - the task prompt, every review file and every clarification answer are each screened;
  - an unsafe file parks with no other agent dispatched;
  - a modified source file parks after the screen; an untracked file in the state directory does not; an edit to a tracked review that the screen passes is committed and does not park.
- [ ] Case for a newer round: after round 1's start, a round 2 review replaces the ledger, starts at the graph's start and hands off at `R1`, with no graph question.
- [ ] `README.md`: describe the `user_review` engine where the README lists engines, setup rows, the `--engine` values, the function table checks and the graph-change gate's place. Say that the driver does a round's start only, and that everything from fix planning on is the engine session's.

**Verification:**

- `bash scripts/python-service.sh --package devscene-flow-host test tests/test_user_review_setup_drive.py` passes.
- `git grep -n "task_setup" -- devscene-flow-host/README.md` shows no sentence that still calls it the only setup graph.
- `bash scripts/python-service.sh --package devscene-flow-host lint` and `… typecheck` pass.
