## Goal

Add a section for an autonomous docs catalog run (`/devscene:branch-start-docs-autonomous`) to the branch's run summary file, have the run write and commit it as it ends, and show that section wherever a task run's and a user-review round's sections are shown today.

Today only task runs and rounds write to that file. A docs catalog run that the run driver finishes reports its results nowhere but in the log, and one that an engine session finishes reports them only in the session's closing message. The `completed` notification, the GitHub comment and `/devscene:branch-status` say nothing about them.

## Decided

- 2026-12-15, for the task run, and now for a docs catalog run: a script writes the section and no agent does. An engine session adds to its closing message only what it alone saw.
- 2026-12-24: whoever finishes the run writes the section through that one script: the run driver, or the engine session of a run that does not take the driver, a run typed in a terminal included.
- There is one summary file per branch. A docs catalog run has one section in it, and a section once written is never changed, whoever wrote it. The one exception is a fix that an end-of-run check makes.
- 2026-12-16, for the task run, and now for a docs catalog run: the section is best-effort. One that could not be written or committed is logged and never blocks, fails or parks the run.
- 2026-12-19, for the task run, and now for a docs catalog run: the end-of-run checks run after every other step that writes a file on the branch, so they cover the section too.
- 2026-12-21: the run gets no flow-progress ledger. The checklist's boxes stay its only record of progress. The run never parks to ask about a claim the writer cannot check.
- 2026-12-23: a change to the driver's graphs between two launches never parks a docs catalog run.
- 2026-12-17, for the task run, and now for a docs catalog run: the GitHub comment carries the section's outcome line and a link to the file at the pushed commit, never the file's contents.
- 2026-12-04: this work is not released yet, so a docs catalog run finished before it lands gets no section and needs no migration.

## Not this branch's work

- What a task run's and a round's sections say, and when they are written.
- The docs phase of a task run or a user-review round.
- End-of-run checks for a docs catalog run that an engine session finishes.
- Walking the graphs in a run typed in a terminal.

## Done when

For a docs catalog run, whether the run driver or an engine session finishes it:

- When the run completes, the summary file holds a section named for the docs catalog run, committed and pushed. An engine session's closing message shows it.
- The section gives the run's outcome, every fact the run's Done summary reports from files today, and what is still owed before the branch is merged. That includes each document that needs a person's review, with the reason.
- The figures are this run's alone, in a repository where runs on other branches also added to the needs-review and parity gap registers. They cover the whole run when it took several launches.
- With the parity phase off, the section says so, and never gives a count of zero gaps instead.
- A fact whose source cannot be read is reported as unreadable, with the cause, and the rest of the section is still written.
- No section is written while an entry is open.
- Sections already in the file are left byte for byte as they were. A branch with no summary file gets one. Writing the section a second time adds nothing.
- The section contains no path from the machine that ran the run.

With the run driver, shown by tests with stubbed agents:

- The section lands before the end-of-run checks run, and a finding in it is fixed as in any other file.
- A section that cannot be written, or whose commit is refused, is logged, and the run still goes on to the checks and completes.
- A run stopped for any reason after its last box is ticked and before the driver has tried to write and commit the section is not reported as completed, with or without a check configured. The next launch, in the same run copy or in a fresh checkout, starts no docs agent and lands the section once.
- A launch on a checklist with no open entry adds the section when the branch has none, and nothing when it has one.
- In a GitHub job, a run out of time before the section is continued by the next job, which writes it.
- No engine session starts, no flow-progress ledger is written, and a changed graph parks nothing.

And:

- The `completed` notification of a docs catalog run names the file when the branch's committed file holds that run's section, and is as it is today when it does not.
- In a GitHub job, the run's `completed` comments carry its outcome line and the link, and are as they are today when there is no section.
- `/devscene:branch-status` shows the outcome and the owed items of the docs catalog run's section, labelled as that run's, beside those of the other sections on the branch. A file with only one kind of section is not an error.
- The sections, notifications and GitHub comments of task runs and rounds are as they are today, also on a branch whose file holds a docs catalog run's section.
- With the docs phase off, a docs catalog run writes no section.
- The documentation says that a docs catalog run adds its own section, who writes it, and where it is shown.
