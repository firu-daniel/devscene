### Task 10 — Describe the two verbs and the round's section in the shipped script and READMEs

**Goal:** Make the shipped `run-summary.sh` and the two READMEs beside it say that a user-review round adds its own section.

**Depends on:** Task 9, which adds `write-round <branch>` (prints `written: <path>` or `unchanged: <path>`, then the round's section) and `put-back <branch>` (prints `put back: <path>` or `unchanged: <path>`) to `devscene-run-summary`.

**Background.** `run-summary.sh` already hands every first argument but `report` to `devscene-run-summary`, so its body does not change. The self-adopted copies `scripts/run-summary.sh`, `scripts/README.md` and `harness-runs/run_summaries/README.md` are re-rendered after the merge: do not edit them.

### Targets

- `cli/templates/scripts/run-summary.sh`
- `cli/templates/scripts/README.md`
- `cli/templates/state-dir/run_summaries/README.md`
- `cli/test/run-summary-script.test.mjs`

**Work:**

- [ ] `run-summary.sh`, header only: the opening paragraph's routing sentence, the two new forms under `USAGE`, each with its first output line, and exit `0`'s meaning. Name who calls each: the round's engine session.
- [ ] `cli/templates/scripts/README.md`: extend the clause on `run-summary.sh` with the two verbs.
- [ ] `run_summaries/README.md`: a task run and each user-review round append one section, headed `## Task run` and `## User-review round <n>`; the reports record feeds the task run's section only; a round's section that could not be committed is taken back out, or stays on disk uncommitted where the branch had no summary file.
- [ ] `run-summary-script.test.mjs`: the routed case that proves *any other first argument* also covers `write-round` and `put-back`, with both arguments passed through untouched.

**Verification:**

- `git diff` on `run-summary.sh` changes comment lines only.
- No sentence in the three files still says that only a task run writes to the summary.
- The edited test file passes.
