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

**Deviations from plan:**

- **Assumption:** Task 14 made `plugin/instructions/plan_orchestration_instructions_autonomous.md` a new citer of `plugin/instructions/untrusted_input.md` → `## The rule`, in words other than the pointer `cli/test/untrusted-input-corpus.test.mjs` pins. That test holds the plugin entries of the list equal to the files carrying a pinned pointer, so an entry for the fork would fail it. The section names the fork in its opening paragraph instead. Reversible: once the test's rows cover the fork, the sentence becomes an entry.
- The same list gained `devscene-flow-host/src/devscene_flow_host/records/digest_keys.py`, a citer outside the plugin that was already missing.
- Added beyond the named passages: the `Override H` sentence in section 7, and the pointer from the `needs_review.md` note in section 10 to `### The docs target list`.
