### Task 26 — Record the decisions and update the watcher reference

**Goal:** `docs/flow-graph-walker.md` has a dated entry for a typed round's statistics and observations, and `docs/watcher.md` says what holds now.

**Depends on:** Tasks 1 to 21 for the behaviour, and Task 25, whose section of `docs/cli.md` the entry points to.

**The decisions to record**, each with its reason and its cost:

- The call that ends the documentation phase goes straight on, and the round is handed over at the first open entry after `R5o`.
- The ledger's round stays at work until `R5o` is committed. Cost: a newer review file waits, and the older round's digest and summary are not made once the newer round starts. A headless run does not wait, and the older round's open steps are then not done.
- The session's notes of the interactive tests go through a file named for the round, and both routes read it. Cost: a note the session does not write is lost.
- An uncommitted block of the round is recognised by deriving it again from `HEAD`, and not from a record. Cost: an entry the user adds in the same words counts as the run's.
- A round whose statistics or observations were written and not committed does that step again, as a headless one does, where a typed task run goes on at the commit. Cost: a statistics writer may run twice.
- The fetching call and the record's mark are removed with no reader left for an old record.
- The flow host's derivation from the committed files is the headless round's. Cost: the entry on a unit with three or more reviews gives the counts, no longer how many findings were new and how many raised again, but for the interactive tests, where the session still says so.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a new section `### A user-review round's statistics and observations typed in a terminal`, after the one on the documentation phase, opening **Decision 2026-12-28 (`feat_terminal_review_round_statistics_and_observations_on_graphs`).** Follow the form of the section before it: the decisions, what it supersedes above by heading and bullet, that no graph file changed, and **Not yet run.** with the suites that hold the behaviour. Older entries keep their text.
- [ ] Among what it supersedes, for a round typed in a terminal up to the tick of `R5o`: the hand-over after `R5d`; the bullets on the observations waiting for the session's step and one call handing them over; the notes that stay in the session while the gates run; the limit at `R5d` for a newer review file; and, in the sections on a round's statistics and observations, what a session skips or runs by itself.
- [ ] In the same section say that the `description` of `cli/templates/scripts/flows/user_review_branch_statistics.graph.json` and of `cli/templates/scripts/flows/user_review_improvement_observations.graph.json` still says that no session walks the graph, that this is out of date, and why it stays.
- [ ] `docs/watcher.md`: the rows on `commit-on-branch.sh`, on the two graphs and on `flow-walker.sh`, and every passage that says how far a typed round is driven or names the removed call.

**Verification:**

- Each heading and bullet the entry supersedes exists above it with the words quoted.
- Every suite named exists, and no figure of a real run is claimed.
- `git grep -nE "observations. (call|verb)|flow-walker\.sh observations|after .?R5d" -- docs/watcher.md`: no hit offers the call, and each other hit agrees with the hand-overs at `R4` and after `R5o`.
