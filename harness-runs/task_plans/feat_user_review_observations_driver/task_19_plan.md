### Task 19 — Record the round's closing-observations decision in `docs/flow-graph-walker.md`

**Goal:** Record, beside the round's closing-entry decision, that the run driver now writes a headless round's closing observations, each decision with its reason, what it supersedes, and what no real run has shown yet.

**Depends on:**

- Task 9: the round's four counted conditions over its own units — its commits from the one changing its review file, and the review files those commits first added — and its label, `# User-review fix round <n>`, then ` — ` and the fix plan's titles.
- Task 8: the drive-end commit, the record and the next drive's `start` never carry an uncommitted round block.
- Task 11: a saved `Call` at `commit` while `HEAD` keeps `R5o` open writes again (`host/review_observations_run.py` → `REWRITE_LINE`); `write` goes out whatever the time left only when no row ran before it in the drive.
- Task 4: an engine session that finds `R5o` resolved skips Override I and reports the driver's entries in its Done summary; with `R5o` open, or the setting off, it runs the step as today.
- Tasks 14 and 15: `devscene-flow-host/tests/test_user_review_observations_drive.py` and `test_user_review_observations_interruptions.py`.

**Where this task stops.** It records decisions and owed evidence, with no figure. The dated sections above it stay as they are. This is the catch-all layer's task: its implementer reads every configured layer's conventions document.

### Targets

- `docs/flow-graph-walker.md`

**Work:**

- [ ] **A new section, `### A user-review round's closing observations`**, directly after `### A user-review round's closing entries`. It opens with **Decision 2026-12-21 (`feat_user_review_observations_driver`).**: with `execution.scriptDrivenPlanning` on, once a headless round's `R5s` is resolved, the driver walks `cli/templates/scripts/flows/user_review_improvement_observations.graph.json`, writes the round's closing observations under the round's label after its own sections, commits the file with `R5o` ticked, and hands off at `R5c`; the row is last in the user-review table and narrates `[roundobs-drive] ` (`host/phases.py` → `REVIEW_OBSERVATIONS_PHASE`; `host/review_observations_run.py` → `run_review_observations_row`).
- [ ] **Its decisions, each with its reason.** A script writes the file and no agent does, and the trip-wires that need judgement — reviewer overlap, a repeated defect class, and the net-new or re-raised split — are left out, a unit's rounds being a count (reason: the task prompt decides it, as it did for the task run on 2026-12-14). The label names the round's number, and any text after it comes from committed files (reason: the task prompt). Only this round's units count, scoped by its commits and by the review files they first added (reason: unit labels and the fixes' review folders repeat across rounds and the task run). The step is best-effort: a failed write or commit is logged and `R5o` still ticked, and no resume repeats a resolved step (reason: the closing-entry decision above). No commit but the step's own lands the block, and a stopped drive's block is written again on the next launch with no duplicate (reason: a GitHub job's next checkout lacks an uncommitted file, and a drive-end commit of a half-written block would read as the round's). A job whose remaining time does not fit the step stops cleanly before it (reason: as for the statistics). The engine session skips the step when `R5o` is resolved and reports the driver's entries in its Done summary (reason: the task prompt).
- [ ] **What it supersedes**, as the closing-entries section lists its own: in `### A user-review round's closing entries`, that the driver updates the round's branch statistics *"and nothing else of the closing phase"* and hands off at `R5o`, and that the observations stay with the engine session: the driver now goes on to the observations and hands off at `R5c`.
- [ ] **Not yet run.** No real run has closed a round's observations this way, locally or in a GitHub job. Still to be shown by one: the driver's observations commit on a real round, with the round's label and counted entries; that a session entering at `R5c` writes no observations and reports the driver's in its Done summary; and that a job stopped on its time budget before the step is continued by the next job. The behaviour is held with the agent runner stubbed by the two suites named above.

**Verification:**

- `git grep -n "### A user-review round's closing observations" -- docs/flow-graph-walker.md` prints one line, directly after the closing-entries section.
- `git diff -- docs/flow-graph-walker.md` changes no line above the new section.
