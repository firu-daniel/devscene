### Task 25 — Record the decisions and update the reference documents

**Goal:** `docs/flow-graph-walker.md` has a dated entry for a user-review round's documentation phase typed in a terminal, and `docs/watcher.md` and `docs/sandbox-record.md` say what holds now.

**Depends on:** Tasks 1 to 20 for the behaviour, and Task 24, whose section of `docs/cli.md` the entry points to.

**The decisions to record**, each with its reason and its cost:

- The call that sees the gates pass goes straight on to the documents, and the round is handed over at the first open entry after `R5d`.
- At the end of the phase a typed round returns only what is shown to be the run's to the last commit. Cost: a stray edit an agent made in a document no target names stays on disk, uncommitted, where a headless round puts it back.
- The ledger's round stays at work until `R5d` is committed. Cost: a newer review file waits for the documents, unless a headless run starts its round.
- An answer about the switched-off phase counts only when this round's walk stood at that question. Cost: when that walk was lost, the user is asked again. A headless round still takes an older round's answer that was never used.
- A tick of `R5d` that no commit holds is taken back at the next `run`. One the user committed ends the phase.
- The flow host's modules own the target list's format and the survey's range, and the instruction file keeps the prompts' text alone. Cost: a change to them is a change to code.

### Targets

- `docs/flow-graph-walker.md`
- `docs/watcher.md`
- `docs/sandbox-record.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a new section `### A user-review round's documentation phase typed in a terminal`, after the one on the gates, opening **Decision 2026-12-27 (`feat_terminal_review_round_docs_phase_on_graphs`).** Follow the form of the section before it: the decisions, what it supersedes above by heading and bullet, that no graph file changed, and **Not yet run.** with the suites that hold the behaviour. Older entries keep their text.
- [ ] Among what it supersedes: the sentences of the three docs-row sections that hold the code equal to `docs_phase_instructions.md` through `test_docs_survey_agreement.py`, and the reason given there, that a session keeps its own docs phase.
- [ ] In the same section say that the `description` of `cli/templates/scripts/flows/user_review_docs_survey.graph.json` still says that no session walks this graph, that this is out of date, and why it stays.
- [ ] `docs/watcher.md`: the passages on who commits through the wrapper, on `flow-walker.sh`'s callers, on who runs a round's docs phase and on which graphs a typed round walks.
- [ ] `docs/sandbox-record.md`, the bullet **The trailer rests on the commit point.**: the plain commit form has no flow caller left. The fact that it adds no trailer and checks none stays.

**Verification:**

- Each heading and bullet the entry supersedes exists above it with the words quoted.
- Every suite named exists, and no figure of a real run is claimed.
- `git grep -nE "passed gates|after .?RG|tick of .RG" -- docs/watcher.md`: every hit agrees with the hand-overs at `R4` and after `R5d`.
- `git grep -n "commit_calls" -- docs ":(exclude,glob)docs/*-research/**"`: no hit but in older dated entries.
