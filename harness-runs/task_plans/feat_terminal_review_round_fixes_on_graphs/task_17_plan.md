### Task 17 — Start the round's instructions after the fixes

**Goal:** `user_review_fixes_instructions_autonomous.md` begins at the UI-test plan update, describes no step of the fixes, and still finds everything the later steps need, on a fresh round, on a resumed one and on one with nothing to fix.

**Depends on:** Task 16 for the ledger module: the session flips from the first entry after `R3` and returns to its calling command when `R3` or an earlier entry is open.

**What the session finds.** The committed fix plan with every entry `[x]`, the fixes' commits, their review files under `<per_item_findings_root>`, `R0` to `R3` resolved, and the answered pairs of later phases at the top level of `<state_dir>/clarifications/<branch>/`.

**Where this task stops.** `user_review_fixes_instructions_core.md` and row `UR-A` of `unit_loop_core.md` are not edited: the semi-autonomous flow runs Phase A from them, and the flow host's row is built from that row's cells.

### Targets

- `plugin/instructions/user_review_fixes_instructions_autonomous.md`
- `plugin/instructions/improvement_observations_instructions.md`

**Work:**

- [ ] The opening and the bindings: the fork runs the core's Phases **QA → G → D**, and Phase A is the flow host's: run no part of it. `<per_unit_review>` stays `on` and `<commit_call>` keeps its value, for rows `E.3` and `G.4`; `UR-A` leaves the list of its calls.
- [ ] The reroute's **On resume**: Phase A goes. A pair whose question opens `Raised by: user_review_fixes` joins the two origins that are the flow host's, never read. The sentence that forbids opening a Phase G answer stays word for word, and so does the one citation of `untrusted_input.md` → `## The markers`.
- [ ] `## Override G`: the flip of `R3` and the zero-finding case go. The flips start at `RU`, a resume within a phase names the QA run and Phase D, and the completion check still reads `R1` to `R3`. When the first open entry is `R3` or earlier, run nothing and return to the calling command. The assumptions of the fixes are always taken from the finding files.
- [ ] `## Override I`: the hand-off is now after `R3`, and the session adds no entry for anything before it, a `note:` line included. The exceptions, which the flow host makes no entry for and the session derives from committed files, are the fix plan's round count, the fixes' review rounds, and each finding closed without a fix. **Rework after resume** counts from the hand-off on.
- [ ] `improvement_observations_instructions.md`: the two passages that speak of a round whose planning the flow host drove in a terminal now say its planning and its fixes.

**Verification:**

- Every override the core's Phases QA to D need is still there, and each cited heading exists. `R5`'s completion check, the Done summary's rules and the two detail-file roots of the dispositioned units are unchanged.
- `git grep -nE "Phase A|UR-A" -- plugin/instructions/user_review_fixes_instructions_autonomous.md`: each hit says that the phase is not the session's, or names files it left.
- Every sentence left in the changed passages tells the session what to do or gives a fact it needs for that.

**Deviations from plan:**

- The plan names three exceptions the session derives from committed files. `## Override I` names a fourth, a fix's index-only commit: the flow host derives that condition only in a headless round's closing step (`host/round_closing_observations.py` → `INDEX_ONLY_PROBLEM`), so in a typed round it would be recorded nowhere.
- **Assumption:** the fixes' review files, dispositions and index-only commits are limited to this round by the round's own ledger commit, because `<per_item_findings_root>` and the `Finding K` tokens are shared by every round of a branch and the session no longer sees the fixes made. It is reversible: it is wording in `## Override I` alone.
