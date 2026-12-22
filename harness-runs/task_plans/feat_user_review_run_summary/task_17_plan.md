### Task 17 — Record the decisions and the maintainer rules for the round's section

**Goal:** Keep the reasons behind the round's section where a maintainer looks for them, and correct the two maintainer documents the work makes incomplete.

**Depends on:** Tasks 3, 5, 9, 11, 12 and 13, whose names it cites: `host/open_round_summary.py` → `unfinished_summary_paths`; `records/review_round_scope.py` → `RoundScope`; the verbs `write-round` and `put-back`; `hr_round_summary_heading`; and `plugin/instructions/user_review_fixes_instructions_autonomous.md` → `## Override M — the round's section of the run summary (autonomous fork only)`.

This is a catch-all layer task: its implementer reads every configured layer's conventions document. Earlier dated sections of `docs/flow-graph-walker.md` are records and are not edited.

### Targets

- `docs/flow-graph-walker.md`
- `docs/instruction-files.md`
- `docs/cli.md`

**Work:**

- [ ] `docs/flow-graph-walker.md`: a section `### A user-review round's section of the run summary` directly after `### A user-review round's clarification digest`, in that section's form, opening **Decision 2026-12-22 (`feat_user_review_run_summary`).** Each decision with its reason:
  - a script writes the section and the engine session runs it, with the driver on or off; moving the completion check, `R5` and this write to the driver is a later branch;
  - the round's own ledger write is the one boundary for every figure, because the Done summary already counts from it;
  - the section and `R5` land in one commit, so a session killed before it finds `R5` open and finishes the step; the task run's engine session flips `D` first;
  - a refused commit is undone by `put-back`, never by an agent, because a round's launch parks on a modified or staged file. **Cost:** on a branch with no summary file the section stays on disk uncommitted, and the next round commits both;
  - the working tree check leaves the file out while `R5c` is resolved and `R5` open in `HEAD`. **Cost:** a person's edit in that window cannot be told from the session's;
  - a round's section carries no conventions-document reports, because no agent of a round makes one.
- [ ] The same section, **Not yet run.**: what a real round must still show, namely the commit, the notification, the comment in a GitHub job and a session entering at `R5`, and the suites that hold each part until then.
- [ ] `docs/instruction-files.md`: **The fork's override letters match** says that the task run's summary override is `L` and the round's is `M`; the bullet on the driver's closing steps says the two **D.2 Done summary.** rules now serve Override M's fallback only, and that a change to how a round's facts are recorded is also an edit to the readers under `devscene-run-report/src/devscene_run_report/records/`.
- [ ] `docs/cli.md`, the paragraph on the shipped scripts: `run-summary.sh` is also run by a user-review round's engine session, to write the round's section and to take back one that could not be committed.

**Verification:**

- `git diff` on `docs/flow-graph-walker.md` only adds lines.
- Every symbol, file and heading the three documents cite exists: grep each.
- No sentence describes the later branch as scheduled work; it is named only as not part of this one.

**Deviations from plan:** The new section of `docs/flow-graph-walker.md` also carries a "This supersedes, above" paragraph, which the Work list does not name. The three earlier round sections say the engine session's Done summary reports the driver's statistics, observations and digest by the fork's rules, and those rules now serve Override M's fallback only. Those sections are records and stay unedited.
