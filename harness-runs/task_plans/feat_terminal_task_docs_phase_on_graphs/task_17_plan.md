### Task 17 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer which files a change to the documentation phase reaches, now that the flow host runs it in a typed task run.

**Depends on:** Tasks 6, 13 and 14. The facts: the task flow's autonomous fork no longer activates the docs phase and has no `Override H`. `docs_phase_instructions.md` serves the session of a user-review round started from a terminal as steps, and every task run and every headless round as the source of the prompts. The modules that ask about the user's files are `host/docs_list_changes.py`, `host/docs_phase_changes.py` and `host/terminal_docs_phase.py`, and `host/docs_row_state.py` keeps the row's state.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] The lists of citers in `## 1. Who cites each shared module`, and the note on `docs_phase_instructions.md` as a module of families 1 and 3: which fork still runs it.
- [ ] The paragraphs on the three autonomous forks and on family 2: the flow host's part goes from the gates on to the documentation phase, and the session's second part starts after it.
- [ ] `### The docs target list`: a change to the list's format, to the entries of `needs_review.md` or to where reviews are saved also reaches the three modules above, and the committed files `## Override I` of the task fork reads.
- [ ] `## 4. The ledger and the pause protocol` and the note on the `next:` line: who flips `Dd` in a typed task run, and that the line names the first open entry after it.

**Verification:**

- Every path, symbol and heading the changed paragraphs name exists.
- The lists of citers match a fresh grep for each module Tasks 13 and 14 changed or stopped citing.
- The tree guards this file selects pass, each run through the single-file command.
