### Task 24 — Update the maintainer notes on the instruction files

**Goal:** `docs/instruction-files.md` tells a maintainer which files a change to a closing step reaches, now that the flow host runs them in a typed task run.

**Depends on:** Tasks 4, 5, 8 and 19 to 21. The facts:

- The task flow's autonomous fork activates neither the digest module nor the whole observations module any more. The user-review fork activates both.
- The session's notes of the interactive tests have two owners: `## Override I` of the task fork writes the file, and `devscene-flow-host/src/devscene_flow_host/records/session_notes.py` reads it. Its path is `SESSION_OBSERVATIONS` in `records/branch_artifacts.py`.
- `host/closing_files.py` knows the run's own text in the statistics, the observations, the digest and the summary, and `host/terminal_closing.py` says which function touches which file.
- One start command, the user-review one, still has its session read two passages of the observations module at its start.

### Targets

- `docs/instruction-files.md`

**Work:**

- [ ] The lists of citers in `## 1. Who cites each shared module`, for each module whose citers Tasks 19 to 21 changed, and the paragraphs on the three autonomous forks: the task fork is Phase E alone.
- [ ] `### The clarification digest` and `## 9. The improvement observations`: which fork activates each module, the passages read at session start, and the notes file with its two owners and its form.
- [ ] `### The docs target list`: the bullet on what `## Override I` reads from the list and from `needs_review.md` goes, since the flow host records those events itself.
- [ ] `## 4. The ledger and the pause protocol` and the note on the `next:` line: who flips `Ds` to `D`, that `next:` names `E` alone, and that a change to a closing file's form also reaches `host/closing_files.py`.

**Verification:**

- Every path, symbol and heading the changed paragraphs name exists.
- The lists of citers match a fresh grep for each module Tasks 19 to 21 changed or stopped citing.
- The tree guards this file selects pass, each run through the single-file command.

**Deviations from plan:**

- The plan's work list does not name `### The fixes loop`. Its bullet on the override letters still gave the orchestration fork a run summary override, which Task 20 removed, so that bullet was corrected too.
