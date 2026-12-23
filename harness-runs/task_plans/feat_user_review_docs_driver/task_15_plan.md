### Task 15 — Drive a round's docs phase over earlier sections and through its hand-offs

**Goal:** Prove what a round surveys and takes over when earlier runs left sections in the list, and the two cases in which it still goes to the engine session.

**Depends on:** Task 14, `tests/review_docs_drive_run.py` → `ReviewDocsRun`: round 2 with `R5d` open, earlier sections and the round's own section planted by argument, committed, each target's text and mark the case's own, `docs-writer` and `docs-reviewer` scripted, one `docs-targets` commit for the list and one `docs-document` commit per document.

The rules proved, from `plugin/instructions/docs_phase_instructions.md`: the range runs from the last section's `surveyed` commit, or is the whole branch when that commit is not in the history; an open target of an earlier section moves into the round's section and becomes `[-]` with the cause `moved to user_review round 2`; a target taken over is written over the whole branch.

### Targets

- `devscene-flow-host/tests/test_user_review_docs_earlier_sections_drive.py` (new)

**Work:**

- [ ] **Earlier sections of a task run and of round 1**, each with an open, a written and a skipped target, and a commit made by hand since. The survey's prompt carries the since-last-survey commands, which name the hand-made change and nothing before the last survey. Both open targets join the round's section and are written; every other byte of the earlier sections is unchanged; the skipped targets are not tried.
- [ ] **Nothing that needs a survey changed.** With an open earlier target no survey session starts and the target is written; with none, the list's commit carries the `R5d` tick and no docs session starts.
- [ ] **The round's own section already committed**, once as the driver writes it and once as an engine session does, its first target written: no survey, and the drive goes on at the first open target. A section of its own with every target closed ticks `R5d` with no session.
- [ ] **The two hand-offs.** A committed list that is not UTF-8 text, one whose task section does not parse, and one whose own section does not, and `phases.docs` off with `R5d` open: each answers `next: R5d` with no docs session, no later row run, no end-of-run check, and the list byte for byte.
- [ ] **A hand-off between two launches.** A drive stopped after one document, then the phase switched off, or the list broken, by a commit: the next drive hands off at `R5d` with the list as that commit left it, no target closed.

**Verification:**

- `tests/test_user_review_docs_earlier_sections_drive.py` passes, its expected texts literals.
- In every case but the hand-offs, each target open before the drive is `[x]` or `[-]` in the round's section, or open there, and open in no other section.
