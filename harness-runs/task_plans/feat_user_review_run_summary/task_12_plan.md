### Task 12 — Carry the round's outcome line and link in its GitHub comments

**Goal:** In a GitHub job, a round's `completed` comments on the pull request and the issue carry that round's outcome line and a link to the summary file at the pushed commit, as a task run's do.

**Depends on:** Task 8, whose section opens with the exact line `## User-review round <n>` and holds one line opening `**Outcome:** `; and Task 11, which adds `hr_round_summary_heading <ledger_text>` to `lib/harness-run-lib.sh`: it prints that heading for a user-review ledger and returns 1 printing nothing for any other text.

### Targets

- `cli/templates/scripts/remote-run.sh`
- `cli/test/remote-deliver.test.mjs`

**Work:**

- [ ] `verb_deliver`: pick the section's heading first. For an engine of `task` or empty it is `## Task run`. For `user_review` it comes from the ledger on `refs/remotes/origin/<branch>`, `<state_dir>/flow_progress/<branch>_progress.md`, through `hr_round_summary_heading`. Any other engine has none. The loop that finds the outcome line then takes the heading in place of its literal.
- [ ] For a round, build the block only when the file on origin holds the heading as a whole line. With no ledger, no file or no such section, the comments stay as they are today and nothing is printed: the `has no run summary` line stays the task run's.
- [ ] For a round whose section has no outcome line, the comments carry the link alone, as a task run's do. The comments never carry any other text of the file.
- [ ] Rewrite the header paragraph on the `completed` comments: whose section each engine's comment quotes, how the round is known, and that a round with no section changes nothing.
- [ ] `remote-deliver.test.mjs`: let the fixture commit a ledger text. Cases: a round's two comments carry its own outcome and the link, from a file that also holds the task run's section and another round's with different outcomes; the issue-only comment carries them when no pull request can be opened; no block when the file holds only the task run's section, when there is no ledger, and when the ledger is a task run's; the link alone with no outcome line; a task run's comments are the same when the file also holds a round's section. Restate the rule in the file's header.

**Verification:**

- The existing case *a round's comments carry no summary even when one is committed* keeps its assertions, since its file holds no round's section and its fixture no round's ledger; only its title may change to say so.
- The edited test file passes.
