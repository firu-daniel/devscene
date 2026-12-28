### Task 10 — Prove which round goes on until the end

**Goal:** A newer review file waits until the older round is finished, whatever starts the next call, and a finished round typed again changes nothing.

**Depends on:**

- Task 4: a typed start goes by the ledger's round while any entry up to `R5` is open in `HEAD`, after an answered held push of the last commit, and while the completion walk is saved before its end.
- Task 5: `summary:` names the file with the ledger's round's section, and one `note:` says `the review file <path> waits: type <command> to start its round`.
- Task 6: `plant_observed`, the kills and the held pushes of the last two commits; `resolve_closing_steps`, which commits `R5s` to `R5` ticked.

**What is there.** `test_terminal_round_starts.py` proves this up to `R5o`, and that the `run` after `R5o` starts the newer round.

### Targets

- `devscene-flow-host/tests/test_terminal_round_starts.py`

**Work:**

- [ ] Bring the cases about the hand-over at `R5c` in line with a round that goes to its end: what the session found there is now what a finished round leaves, with the digest and the section committed and no file of the run's uncommitted.
- [ ] A newer review file dropped while `R5c` is open, while `R5` is open, and beside an open question of the completion check: the command typed again and the answer both finish the older round, whose digest and section are at `HEAD`; the action names the older round's section and the note names the waiting file; the `run` after that starts the newer round.
- [ ] The same file beside a held push of the last commit, and after a kill right after that commit landed: the older round's end is shown once more before the newer round starts.
- [ ] A finished round typed again, after a typed and after a headless run: no commit, no agent, every file the user left uncommitted unchanged, the note `the run was already finished`.
- [ ] A headless run started beside the newer file while `R5c` is open starts the newer round at once, as before. The newer round's digest then also holds the older round's questions, since the digest is the branch's. Correct the module docstring.

**Verification:**

- Each case asserts the ledger's first line, the round in every new commit and the bytes of the older round's section.
- One place of the round is enough where the code takes the same branch. The docstring names the places left out.

**Deviations from plan:**

- The case of an uncommitted tick of `R5c` moved: its planted digest is now the user's change, which the digest's step asks about, and that is Task 12's. The tick taken back is proved by a third variant of the case about a documented round's first open step.
- A round with `R5o` resolved and a later step's leftovers has no case of its own any more. That third variant and the finished round typed again cover it.
- The bytes of the older round's section are compared before and after the newer round's start, not with a literal: the section's text is Task 8's literal. Its title, heading and outcome line are literals here.
- The case of what a round leaves planted an answered question of the digest's step, which the session ran then. The flow host runs that step now, so the case expects the pair archived.
