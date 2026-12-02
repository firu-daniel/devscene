### Task 6 — Ride `P1`–`P3` on the planning fork's round, UI-test-plan and task-plan commits

**Goal:** Make the session-driven planning path commit what the headless graph commits, so "terminal flows and the headless path describe the same commits":
- `P1` rides on the converged round's `plan-round` commit;
- `P2` rides on the UI-test-plan commit, or flips alone on `no_ui`;
- `P3` rides on the task-plan commit.

**Depends on:** Task 4 and Task 5.
- **From Task 4:** the walker still prints `ledger: P1` with the converged round's `round: <n> PASS` line, and `ledger: P2` on the UI-test review's `PASS` and the writer's `no_ui`. The `entries` list now holds `commit_task_plan` in place of `commit_ui_test_plan`.
- **From Task 5:** §1.6 states the ride-on form `--flip <entry-id>` and its refusals. This task cites §1.6 rather than restating it.

The orchestration fork and the ledger module are not edited here.

### Targets

- `plugin/instructions/task_plan_writing_instructions_autonomous.md` (Overrides 3, 4, 5 and 6)

**Work:**

- [ ] Override 6 (each plan-review round): when the action carrying `round: <n> PASS` also carries `ledger: P1`, the round's call is `bash <MAIN_REPO>/<scripts_dir>/commit-on-branch.sh --repo <repo_root> --artifact plan-round --round <n> --flip P1 --push`, issued once, alone. A `FAIL` round keeps the call without `--flip`. Change "before acting on … a `ledger: P1` flip" so it says the flip rides on this commit.
- [ ] Override 3 (UI-test plan): the call becomes `… --artifact ui-test-plan --flip P2 --push`. The `no_ui` short-circuit and the run-mode skip still commit no artifact. On `no_ui`, the `P2` flip is the flip-alone form of §1.6. Add exit 4 to the "Surface every refusal" sentence beside exits 1 and 2.
- [ ] Override 4 (task plan): the call becomes `… --artifact task-plan --flip P3 --push`. An already-`[x]` `P3` with nothing left to commit is exit 3, and a resumed run whose plan is already tracked but whose `P3` is still `[ ]` commits the ledger alone through the same call. Add exit 4 to its "Surface every refusal" sentence too.
- [ ] Override 5 (the planning flips):
  - `P1` and `P2` now name their carrying commits, Override 6 and Override 3. `P2`'s `no_ui` arm keeps its own flip-alone call.
  - `P3` names Override 4's commit as its flip, which is still the last planning action before `<terminal_handoff>`.
  - The resume paragraph ("With `P1` and `P2` resolved and `P3` `[ ]` … Overrides 3 and 4 run again idempotently through exit 3, and `P3` is flipped") says that Override 4's call carries the flip.
  - Keep the `[-]` sentences unchanged.
  - The session's `--entry convergence` stays as written. Override 2's `<existing_artifact_decision>` names no node id and is unchanged.
- [ ] Grep the file for `ledger-flip --entry P1`, `ledger-flip --entry P3` and `--artifact ui-test-plan --push`, and leave none: each is replaced by its ride-on form. `ledger-flip` stays only for `P2`'s `no_ui` arm and the `P0` lines the fork already carries.

**Verification:**

- `grep -nE -- '--flip P[123]' plugin/instructions/task_plan_writing_instructions_autonomous.md` finds Override 6's `P1`, Override 3's `P2` and Override 4's `P3` calls.
- `grep -n 'ledger-flip' plugin/instructions/task_plan_writing_instructions_autonomous.md` finds only `P2`'s `no_ui` arm and the fork's existing `P0` / general §1.6 references.
- Every heading of the file is byte-identical to before. `## Override 3 — commit the UI-test plan after it converges`, `## Override 4 — commit the task plan after it converges` and `## Override 6 — commit each plan-review round` are cited from `plan_orchestration_instructions_autonomous.md`.
