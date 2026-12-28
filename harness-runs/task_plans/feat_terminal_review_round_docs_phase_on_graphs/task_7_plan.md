### Task 7 — Prove which round is at work and where it goes on

**Goal:** Prove that a typed round goes from its gates to its documents to the step after them without the user typing anything, that a newer review file mixes no two rounds and loses no document, and that nothing of the task run or of an earlier round is taken for this round's.

**Depends on:** Task 6: `RoundPlanningRun` with `docs`, `plant_gated` with earlier sections, the docs agents' answers, and the stand-in session. Task 4's rules, restated: with `R3`, `RU` and `RG` resolved and `R5d` open in `HEAD`, a fresh typed `run` goes by the ledger's round; once `R5d` is resolved there, the next one starts a newer round. A headless run goes by the newest review file.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py`

**Work:**

- [ ] One typed command from the review file to `next: R5s`: with the documentation phase on, with it off, with a branch that needs no survey, and with interactive tests in between, where the stand-in ticks `R4`.
- [ ] A newer review file dropped while each of the phase's agents is out and beside an open question, then the call that follows, a fresh `run`, and the `run` after a question is answered: the section, the prompts and the ledger stay the older round's up to `R5d`. Only the `run` after that starts the newer round, with its own ledger and with no saved walk of the older one.
- [ ] A headless run that starts the newer round while the older one still has open targets, and a session that goes on from there: the newer round's own docs phase takes the open targets over and writes each once.
- [ ] A branch whose task run and first round each left a section with an open target, a skipped one and a written one, and an answered question about the switched-off phase. The second round surveys only what changed since the last section, takes over the open targets alone, and asks its own question when its phase is off. The older sections change only in the marks of what was taken over.
- [ ] A round whose documentation phase is over, typed again with a later step's files uncommitted and with a later entry ticked but not committed: it answers with the first open entry and leaves the files as they are. The existing cases that said a newer round starts once `RG` is resolved now say so for `R5d`, or have `R5d` `[-]`.

**Verification:**

- Every case names the entry handed over, the section headings of the target list and the ledger's first line as literals.
- What the session needs after the phase is asserted from disk, on a fresh round and on a resumed one: the round's number in the ledger's first line, its fix plan and findings folder, the committed test fix plans, and no uncommitted file of the run's.
- The module docstring says that the ledger's round is at work until its documentation phase is over.

**Deviations from plan:**

- The existing cases about a newer round after the gates plant `phases.docs` off, so `R5d` is `[-]` there and their expectations stay. The module docstring now says so.
- `_LATER_PAIR`, the answered question of a phase the session runs after the hand-off, named the docs phase. That phase is no longer the session's, so the pair now names the statistics phase.
