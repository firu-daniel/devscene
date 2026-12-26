### Task 20 — Cut the orchestration fork down to the interactive tests

**Goal:** `plan_orchestration_instructions_autonomous.md` gives the session of a typed task run Phase E, its fixes, the flip of `E` and its notes on what went wrong there, and nothing of Phase D.

**Depends on:**

- Task 19, by which `plugin/commands/branch-start-plan-autonomous.md` sends the session here for Phase E alone and takes it back to the flow host after the flip.
- Task 3: the flow host takes the session's notes from `<state_dir>/scratch/session_observations/<branch>.md`, a file git ignores. It rewrites machine paths, drops a note whose heading is already recorded, and commits.
- Task 17: `cli/test/run-gates-park-answer.test.mjs` accepts the sentence below without its exception.

**Where this task stops.** The core keeps its Phase D: the semi-autonomous and supervised flows run it, and the statistics graph cuts its prompt from `### D.1`. The user-review files do not change.

### Targets

- `plugin/instructions/plan_orchestration_instructions_autonomous.md`

**Work:**

- [ ] The opening: Phase E is the fork's whole part, and after the flip of `E` the session returns to the calling command. `### Override D`, `## Override J` and `## Override L` go, and so does what only they used. The other overrides keep their letters. `<next_step_note>` is bound to `none`, since the fork closes no run. The no-read sentence becomes *"No step of this fork reads a question and answer pair under `<state_dir>/clarifications/<branch>/`, whatever origin its question names."*
- [ ] `## Override G` flips `E` alone, and every other entry is the flow host's. The dispatch additions of Phase E are still written and committed before that flip.
- [ ] `## Override I` covers the interactive tests alone. The session notes a problem when it meets it, by appending an entry to the notes file with the file tool, in the module's entry format and under its rules, and checks first that no entry with that heading is there. Before it flips `E`, it adds what it reads off the committed files for this phase's units, the UI tests and the QA findings: three or more QA rounds, and a finding closed without a fix. It writes no other observation, runs no path check, and neither commits the file nor flips an entry for it. A halt leaves the file for the next session.
- [ ] `## Autonomous-fork commit points`: in a task run every commit after Phase E's own, from the gates to the end-of-run fixes, is one point, made by the flow host. The user-review flow's list keeps every point, and takes over the citations it shared.
- [ ] `## Per-run statistics / Done summary across parallel runs` goes with its content, `### Override E` keeps its rule under a heading of its own level, and `## What this file does NOT redefine` names the changes that are left.

**Verification:**

- No line has the session write, commit or tick the statistics, the observations file, the digest or the summary, or run the completion check.
- `git grep -nE "Override [DJL]" -- plugin` finds the user-review fork, its command and texts about them, and `plugin/docs/AUTONOMOUS_FLOW.md`, which Task 22 changes.
- Every heading of the file that another plugin file or a test under `cli/test/` cites is still there or no longer cited.
- Followed literally, a session that halts in Phase E and a second one that finishes it leave each note once.
- The tree guards this file selects pass, each run through the single-file command.

**Deviations from plan:**

- **Assumption:** the two entries read off the committed files have fixed headings, so a second session finds them, and those headings differ from the flow host's own closing entries (`ROUNDS_PROBLEM`, `NO_FIX_PROBLEM` in `closing_observations.py`), because the flow host drops a note whose heading is already recorded. Reversible: two headings in `## Override I`.
- **Assumption:** a QA round counts towards the three when it failed, which is the module's rule for a round-suffixed folder. A round that passed leaves no merged index and is not counted. Reversible: one sentence in `## Override I`.
- **Assumption:** a round count that changed after a halt is corrected inside the entry already there, so the note stays single and true. Reversible: one sentence.
- **Assumption:** a blocked test's cause and an unverified dev-server liveness, which the core's Phase E keeps for its Done summary, are noted as problems, because this fork no longer writes a summary. Reversible: one sentence.
- **Assumption:** the resume rule names Phase E's two detail indices, so a second session finishes the open findings of a committed QA round before it tests again. It follows `review_files.md` → `## Reading a saved review`, which `review-files-corpus.test.mjs` expects this fork to cite while `docs/instruction-files.md` lists it. Reversible: one sentence in `## Override G`.
- This fork no longer cites `plan_review_rounds.md` or `untrusted_input.md`. `docs/instruction-files.md` still says it does, which Task 24 corrects.
- `## Override I` keeps its heading text, which `docs/flow-graph-walker.md` cites.
- `git grep` for `Override [DJL]` also finds this fork's own list of the user-review flow's commit points, which cites that fork's overrides.
