### Task 11 — Name the file in a round's `completed` notification

**Goal:** A round's `completed` notification names the run summary file when the branch's committed file holds that round's section, and is unchanged otherwise.

**Depends on:** Task 8, whose section opens with the exact line `## User-review round <n>`, `<n>` a plain decimal.

**Background.** `autonomous-watcher.sh` → `classify_run_exit` already adds `run summary on the branch: <path>` for a `task` run whose file is committed at the run copy's `HEAD`. That arm does not change. It tests the file only, so a round needs its own test: the file may hold just the task run's section or an earlier round's.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/templates/scripts/autonomous-watcher.sh`
- `cli/test/ledger-phases.test.mjs`
- `cli/test/watcher-completed-summary.test.mjs`

**Work:**

- [ ] `harness-run-lib.sh`: `hr_round_summary_heading <ledger_text>` prints `## User-review round <n>` from the text's first line when it carries `(engine: user_review, round <n>)` with an all-digit `<n>`, read base 10, and returns 1 printing nothing otherwise. Place it beside `hr_ledger_phases`, and declare in the header's mirrors that the heading is `devscene-run-report/src/devscene_run_report/render/review_round.py`'s. Task 12 calls it too.
- [ ] `autonomous-watcher.sh`: a `user_review` arm in the `case "$completed_engine"` block. It reads the ledger and the summary at the run copy's `HEAD` with `git show`, and sets `summary_rel` only when the summary holds the heading as a whole line. Any failure leaves the detail as it is today, with no log line. Update the comment above the block and any header sentence that says a round's detail never names the file.
- [ ] `ledger-phases.test.mjs`: `hr_round_summary_heading` for rounds 1, 2 and 10, a zero-padded round, a task header, a header with no digits, and an empty text.
- [ ] `watcher-completed-summary.test.mjs`: a round whose ledger and section are committed names the file, alone and after the headless detail joined by `; `. A round is not named when the section is uncommitted, when the file holds only the task run's section, when it holds only another round's, `## User-review round 10` for round 1 included, or when there is no ledger. A task run on a branch whose file also holds a round's section keeps today's detail. Restate the rule in the file's header.

**Verification:**

- Every existing case in both test files still holds with its expected strings unedited.
- The function uses nothing newer than bash 3.2 and sets no shell option.
- The two edited test files pass.
