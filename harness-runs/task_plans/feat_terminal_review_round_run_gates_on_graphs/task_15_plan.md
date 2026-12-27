### Task 15 — Take the gates out of the shared autonomous modules

**Goal:** The ledger and pause module and three files that hold shared contracts no longer give the session of a typed user-review round its gates or the flip of `RG`.

**Depends on:** Task 6. In a user-review round typed in a terminal:

- The flow host writes `R0` and flips `R1`, `R2`, `R3`, `RU` and `RG`. It writes the question files of every step it drives, reads their answers, and makes every commit of those steps.
- The session runs the interactive tests while `R4` is open, flips `R4` and returns to its calling command, which starts the flow host again.
- From the first open entry after `RG`, `R5d` in a full ledger, the rest of the round is the session's, with the flips of `R5d`, `R5s`, `R5o`, `R5c` and `R5`.

**What binds the text.** The reader of an instruction file is the agent that runs it. State what that session does, and nothing about how the flow host works beyond the facts it needs.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/task_plan_writing_instructions_autonomous.md`
- `plugin/instructions/improvement_observations_instructions.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md` §1.5: `RG` leaves the fixes fork's row and joins what the flow host flips in every autonomous round. §1.7: a round's session resumes at `R4`, or at the first open entry after `RG`. When the first `[ ]` entry is `RG`, or `RU` or an earlier one, it runs nothing and returns to its calling command. The paragraph **The Run gates entry of a round.** goes, since no session of this module derives a gate round any more. The ledger template and the markers keep their text.
- [ ] `plan_orchestration_instructions_autonomous.md`, the commit points of the user-review-fix flow: the flow host's first point still runs to the flip of `RU`. The session's next ones are the dispatch-additions record of the interactive tests, their commits and the flip of `R4`. A second point of the flow host's follows, from the first gate round to the flip of `RG`, the test fix plans, the test fixes and their reviews included: commit none of it here. The later points stay.
- [ ] `task_plan_writing_instructions_autonomous.md`, the clarification channel: which part of a round the flow host drives, and that an origin that opens `Phase G` is read by the flow host alone in every autonomous flow. The pairs of a round's gates join those a session never reads. The two headings stay byte-identical.
- [ ] `improvement_observations_instructions.md`: the two passages on a round the flow host drove in a terminal name its gates too. The paragraph **A gate run stopped, re-launched or lost is always noted.** goes: every flow that follows this module now leaves the gates to the flow host.

**Verification:**

- `git grep -nE "\bRG\b|Phase G|after .?RU|UI-test plan update" --` over the four files: every hit agrees with the facts above.
- `git grep -n "stopped, re-launched" -- plugin`: no remaining text sends a reader to the paragraph that went.
- Headings, wire literals and commit subjects quoted in these files are byte-identical. The supervised and semi-autonomous flows read none of the changed passages.

**Deviations from plan:**

- The first verification command, run as written, printed no line for `RG`, because this machine's `git grep -E` does not take `\b` as a word boundary. `git grep -nw "RG"` over the same four files covered those hits.
- The commit points listed the dispatch-additions record once for every phase. It is now two points, the interactive tests' before the flip of `R4` and Phase D's after the statistics, because the flow host's second point stands between them.
