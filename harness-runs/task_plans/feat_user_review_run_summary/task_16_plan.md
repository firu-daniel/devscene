### Task 16 — Document where a round's section is shown

**Goal:** Say in the documents an adopter reads that an autonomous user-review round adds its own section to the run summary, and that the notification, the GitHub comments and `/devscene:branch-status` show it.

**Depends on:** Tasks 9 to 15, whose behaviour it states:

- the section is headed `## User-review round <n>`; the engine session writes it with `run-summary.sh write-round <branch>` and commits it with `R5`; `run-summary.sh put-back <branch>` undoes an uncommitted one;
- a round's `completed` notification ends `run summary on the branch: <path>` only when the committed file holds that round's section;
- a round's `completed` comments carry its `**Outcome:**` line and the link, and nothing when it has no section;
- `/devscene:branch-status` prints every section's outcome and owed items, each labelled with its run, and with no file prints `Run summary: none on <source> yet — a task run or a user-review round writes its section when it completes`.

This is a catch-all layer task: its implementer reads every configured layer's conventions document.

### Targets

- `docs/watcher.md`
- `docs/remote-execution.md`
- `docs/github-run-control.md`

**Work:**

- [ ] `docs/watcher.md`: **One notification per lifecycle event** states the round's condition beside the task run's, and the closing list of notifications without the clause no longer names every round. The `run-summary.sh` row gains the two verbs, their caller and a citation of the fixes fork's `## Override M — the round's section of the run summary (autonomous fork only)`.
- [ ] `docs/remote-execution.md`, **Done.**: a round's comments carry its own outcome line and the link, by the same rules.
- [ ] `docs/remote-execution.md`, the `/devscene:branch-status` row: every section is shown, and the quoted no-file line is the new one.
- [ ] `docs/remote-execution.md`, `### The interactive-test phase`: a headless round's section carries the skip twice, as a task run's does, worded by `render/run_summary.py` and `render/review_round.py`; Override K words it only when the section could not be written. The notification bullet covers the round.
- [ ] `docs/github-run-control.md`, the `completed` row: replace *"a round's comment carries neither"* with the round's rule.

**Verification:**

- `grep -n "carries neither\|a user-review round's, a docs run's" docs/watcher.md docs/github-run-control.md docs/remote-execution.md` finds no sentence that denies a round's section.
- Every quoted string equals the one the script or the command prints: grep each in `cli/templates/scripts` or `plugin/commands`.
