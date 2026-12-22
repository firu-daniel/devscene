## Goal

Add a section for each autonomous user-review round to the branch's run summary file, and show that section wherever the task run's section is shown today.

Today only a task run writes to that file. A round reports its results only in the engine session's closing message, so they are not on the branch, and the `completed` notification, the GitHub comment and `/devscene:branch-status` say nothing about the round.

## Decided

- 2026-12-15, for the task run, and now for a round: a script writes the section and no agent does. The engine session adds to its closing message only what it alone saw, such as gate runs that were not collected.
- There is one summary file per branch and one section per round. A section once written is never changed, whoever wrote it.
- 2026-12-16, for the task run, and now for a round: the summary is best-effort. A section that could not be written or committed is logged and never blocks, fails or parks the round.
- 2026-12-22: the engine session writes the section for now, with `execution.scriptDrivenPlanning` on or off. Moving the round's completion check, its last ledger entry and this write to the run driver is a separate, later branch.
- 2026-12-22: the record of what agents reported as out of date in the conventions documents stays one per branch. No agent a round dispatches makes such a report, so a round's section does not repeat the task run's.
- 2026-12-22: `/devscene:branch-status` shows what every section says is owed, not only the newest one's, because a finished round does not settle what the task run or an earlier round left owed.
- 2026-12-17, for the task run, and now for a round: the GitHub comment carries the section's outcome line and a link to the file at the pushed commit, never the file's contents.
- 2026-12-04: this work is not released yet, so rounds finished before it lands get no section and need no migration.

## Not this branch's work

- The round's completion check, last ledger entry and end-of-run checks on the run driver.
- The round's docs phase on the run driver.
- The content of the task run's section.
- A summary for a docs catalog run.
- The supervised and semi-autonomous user-review flows.

## Done when

For an autonomous user-review round:

- When the round completes, the file holds a section named for that round, committed and pushed, and the engine session's closing message shows it.
- The section gives the round's outcome and every fact the round's Done summary reports today, plus what is still owed before the branch is merged. That includes the interactive tests a headless round skipped.
- The assumptions recorded for the round's fixes and for its test fixes are listed.
- Fixes, test fixes, gate rounds, assumptions and units closed without a fix are only this round's, on a branch that also has a task run and earlier rounds.
- The observation and clarification counts are what this round added to each file, and equal what the round's Done summary reports today, whether the run driver or an engine session wrote them.
- A step that was skipped, turned off, or resolved without writing anything is reported as such, never as a zero or a success.
- A fact whose source cannot be read is reported as unreadable, with the cause, and the rest of the section is still written.
- The task run's section and earlier rounds' sections are left byte for byte as they were. A branch with no summary file gets one.
- Writing a round's section a second time adds nothing.
- No section contains a path from the machine that ran the round.
- When the section cannot be written, the closing message still reports the round's results and names the failure. When it cannot be written or committed, the round still completes, and nothing it leaves behind parks a later round's launch.

And:

- The `completed` notification of a round names the file when the branch's committed file holds that round's section, and is as it is today when it does not.
- In a GitHub job, a round's `completed` comments carry that round's outcome line and the link, and are as they are today when the round has no section.
- `/devscene:branch-status` on one branch shows the outcome and the owed items of the task run's section and of each round's, each labelled with the run it belongs to. A file with only one kind of section is not an error.
- A task run's section, notification and GitHub comment are as they are today, also on a branch whose file holds rounds' sections.
- The documentation says that a round adds its own section, and where that section is shown.
