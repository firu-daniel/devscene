### Task 13 — Name the file in a docs catalog run's `completed` notification

**Goal:** Have a docs catalog run's `completed` notification name the summary file when the branch's committed file holds that run's section, and leave every other notification as it is today.

**Depends on:** Task 11, which adds to `cli/templates/scripts/lib/harness-run-lib.sh` the constant `HR_DOCS_SUMMARY_HEADING` (`## Docs catalog run`) and `hr_summary_holds_docs_only <summary_text>`, status `0` when that heading is the text's only `## ` line. Task 12, which edits `classify_run_exit` in the same script.

### Targets

- `cli/templates/scripts/autonomous-watcher.sh` — the `completed` arm of `classify_run_exit` and its comment.
- `cli/test/watcher-completed-summary.test.mjs` — the docs cases and the header.

**Work:**

- [ ] Add a `docs` arm: read `HEAD:<state_rel>/run_summaries/<branch>.md` in the run copy, and set `summary_rel` when a whole line is `$HR_DOCS_SUMMARY_HEADING`, matched as the round's heading is. The detail then reads `run summary on the branch: <path>`. It holds for a run either engine finished.
- [ ] `task` arm: name the file as today, except when `hr_summary_holds_docs_only` holds for its committed text. A branch with only a docs catalog section had no file before this change, so the notification of a task run whose own section is missing must stay without the clause.
- [ ] Update the comment above the arm and the test file's stated rule.
- [ ] Tests: a docs launch whose section is committed names the file; one whose section is written and not committed does not; one whose file holds only a task run's or a round's section does not; a task launch over a file holding only the docs section does not; a task launch and a round whose file also holds a docs section name it as before.

**Verification:**

- `npm test --workspace cli -- test/watcher-completed-summary.test.mjs` passes, with no existing case's expected detail edited.
- With no summary on the branch, a docs run's `completed` notification carries no detail, as today.
