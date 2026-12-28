### Task 21 — Take the round's end out of the shared modules

**Goal:** The ledger's protocol, the task run's fork and the two cores give no session the completion check, or a flip after `R4`.

**Depends on:** Task 13: `devscene_flow_host/host/completion_check.py` and `run_complete_park.py` own the check and its remedy. Task 19: the round's fork flips `R4` alone.

**What is there.** The supervised and semi-autonomous flows keep no ledger, so they never made the check. Both cores name it only for flows that keep one.

### Targets

- `plugin/instructions/autonomous_pause_and_ledger.md`
- `plugin/instructions/plan_orchestration_instructions_autonomous.md`
- `plugin/instructions/plan_orchestration_instructions_core.md`
- `plugin/instructions/user_review_fixes_instructions_core.md`

**Work:**

- [ ] `autonomous_pause_and_ledger.md`: `### 1.8` goes. `### 1.4`'s tie-break and `### 1.5` say what a session does without it: it never edits a marker to settle a disagreement, and the flow host asks. The fixes fork's row in `### 1.5` is `R4`. `### 1.6` no longer has a ride-on flip of a round's session. `### 1.7`: a round's session resumes at `R4` alone. `### 1.3`'s templates stay byte for byte, because the flow host and tests hold copies of them.
- [ ] `plan_orchestration_instructions_autonomous.md` → `## Autonomous-fork commit points …`: in the user-review list, the flip of `R4` is the session's last commit, and everything after it is one point of the flow host's. The three items on the session's flips, digest and summary go.
- [ ] Both cores: the stop condition on the completion check goes, and so does its mention in the `<escalate>` row.
- [ ] Each citation of a removed heading goes with it.

**Verification:**

- `git grep -nE "1\.8|[Cc]ompletion check" -- plugin`: hits only in the ledger templates' lines for `D` and `R5` and in `plugin/docs/`, which Task 22 edits.
- `git diff` shows no change inside the two template blocks of `### 1.3`.
- Neither core states a ledger rule the semi-autonomous flows would now lack.

**Deviations from plan:**

- **Assumption:** the ride-on form left `### 1.6` as a whole, with its `--flip` refusals and `ledger_flipped:` values, not only for a round's session: `E` and `R4` are the only flips a session makes, and both forks issue them alone. `### 1.2`'s sentence on where a flip lands says the same. Reversible: prose in one file, no wrapper change.
- `plan_orchestration_instructions_core.md` → `### G.2` keeps "Phase D halts while any entry is `[ ]`". The flow host's `gates_templates/not_fixable_park.md` carries that line and `devscene-flow-host/tests/test_run_gates_agreement.py` names it; it gives the session no check to make.
