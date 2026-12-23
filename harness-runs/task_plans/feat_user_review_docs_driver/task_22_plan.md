### Task 22 — Record the decision in `docs/flow-graph-walker.md`

**Goal:** A dated section, `### A user-review round's docs phase`, holding what was decided for the round's docs row, why, and what it supersedes.

**Depends on:** Tasks 5 to 17, the code and suites it cites; Task 21, whose `docs/watcher.md` this task edits next, adding one heading to a list.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md` — the list of decision sections that closes the round's sequence (*"the decisions and their reasons are"*).

**Work:**

- [ ] The section goes last in the file's round sections, after `### A user-review round's completion`, in the form of its neighbours: an opening **Decision 2026-12-23 (`feat_user_review_docs_driver`).** saying what the driver walks, its row, entry and narration, then one bullet per decision with its **Reason:** and, where there is one, its **Cost:**, each citing the module that holds it.
- [ ] The decisions, with their dates: the survey covers what changed since the branch's last survey, commits made by hand included, or the whole branch, and never continues another run's section (2026-12-18); a target that could not be written is closed with its cause and never tried again (2026-12-18); the phase is best-effort (2026-12-13, now for a round); the driver covers the same changes and takes over the same targets as the engine session, because that session keeps its docs phase until it is removed from headless runs (2026-12-22); the working tree check leaves out what an unfinished docs step left modified, with the accepted cost that a person's edit then cannot be told apart (2026-12-22); a round an engine session finishes gets no end-of-run checks (2026-12-22); an unreadable committed list and a phase found off go to the engine session, a later branch settling both (2026-12-23); a round in flight gets no migration (2026-12-04).
- [ ] The choices this branch made to hold them: a graph of its own, kept equal to the task run's by a test; the step's modified files returned to `HEAD` before `R5d` is ticked, and that a target whose closing could not be committed is then open for a later run; a saved call restarted at `check` while `R5d` is open; and, where `docs.root` is the repository root, the check leaving out only the documents the list names.
- [ ] **This supersedes:** in `### A user-review round's closing entries`, the hand-off at `R5d` in its opening paragraph and in its **Not yet run.**, and that the docs phase stays with the engine session; and, in the later round sections, any statement that a round with the docs phase on is always handed off at `R5d`. The earlier sections stay as the record of what was decided then.
- [ ] **Not yet run.**: that no real run has walked the row, locally or in a GitHub job, what a real one still has to show, and which suites hold the behaviour with the agents stubbed. In `docs/watcher.md`, add `### A user-review round's docs phase` to the list named above.

**Deviations from plan:**

- The section supersedes statements of `### A user-review round's closing entries` only: `grep -n "R5d" docs/flow-graph-walker.md`, run before the edit, matched no line of a later round section, so no later statement hands a round off at `R5d`.

**Verification:**

- Every module, constant and suite the section cites exists under the name given.
- No earlier section of the file is edited.
