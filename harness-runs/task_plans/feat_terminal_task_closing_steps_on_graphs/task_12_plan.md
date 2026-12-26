### Task 12 — Hold the observations of both routes against each other

**Goal:** Prove that the improvement observations of a typed run hold what a headless run records of the same events, from every part the flow host drove, with nothing twice and each difference named.

**Depends on:** Task 9's planted run with `closes`. What Tasks 1 to 3 built, restated: one typed `run` with its `returned` calls is one `# Run driver — <ts>` section; until the observations step the entries are held in a record outside the branch; the session's notes are read from `state/scratch/session_observations/feat_x.md` and follow the closing entries.

### Targets

- `devscene-flow-host/tests/test_terminal_observations_agreement.py` (new)

**Work:**

- [ ] Each case drives both routes over the same events and compares the committed files entry by entry, the sections' times taken out. The events: an agent tried again after a failure, one that ended in error, an undelivered dispatch, a plan writer's stale documents, a question, a failed push, a held push, a skipped document, a failed survey, a statistics writer that wrote nothing, a unit with three rounds, a review that changed nothing, a unit closed without a fix.
- [ ] The same run cut into one, three and many calls, and over two sessions, gives the same entries. After a stop or a question the next `run` opens a new section, as a headless launch does.
- [ ] The interactive tests: notes written while the run is handed over at `E` are in the file once, after the closing entries; notes of a session that ended before it ticked `E` too; and with no notes file nothing is added.
- [ ] What is recorded after the observations were committed, a refused digest commit and a failed summary among them, lands in a second commit of the file on both routes.

**Verification:**

- The differences are literals in the module docstring with their reasons, and each is asserted: no duration, cost or refused tool call of an agent is known in a terminal; the number shown for a session counts the sessions of its own typed drive from 1, where a headless drive counts on from the branch's stream files, and it is not the dispatch number of the heartbeat, which starts again within a drive; a run handed over at `E` has one section more; an interrupted agent's changed files are named by a note of the call instead of the restore line; the notes of the interactive tests, which a headless run skips.
- Over a run that crosses the planning, implementation and review rows, the session table has one ended row per agent session on both routes, with the same nodes, agents, attempts and outcomes.
- No heading of a closing entry or of a note occurs twice in a file, and no machine path occurs in one.
- Before the observations step no typed case has an observations file on disk that `HEAD` does not hold.

**Deviations from plan:**

- The plan lists five differences. Four more show up between the routes. Each is in the module docstring and asserted:
  - A reviewer's return that asks questions has `-` for its number, duration and cost in a headless run's session table, because `NodeSessions._pair` finds no usage for a result the loop re-routed. A typed run numbers it.
  - After a held push the answer is screened a second time in the terminal, at its archived path, so the typed table has one row more.
  - A headless drive that ends before the `Do` step commits its observations as it ends. A typed run keeps them for its next section.
  - After a STOP with an agent's work uncommitted, only the headless run has the entry about redone work, with its restore line.
- A run with an agent takes at least two calls, so "one, three and many calls" uses a run with no agent left: `A` open, every review done and `Ds` ticked by hand. The calls differ by how long the gate round runs. Another case takes a run with agents over two sessions.
- The one-ended-row check goes over a run from the task prompt to its end, so it also crosses the documentation phase and the statistics.
- **Assumption:** the clock of both commands is replaced by one that moves a minute per reading, because two drives in one second share a heading and so a section. Reversible: one fixture of the new suite.
