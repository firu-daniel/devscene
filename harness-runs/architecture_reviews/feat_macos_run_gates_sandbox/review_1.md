# Architecture review — round 1

verdict: PASS
review_mode: full

## Should Fix

1. **`task_2_plan.md` — the Seatbelt builder's passwd-home lookup would be a second copy of the one `lsg_bwrap_args_var` already does.** Work item 6 of `lsg_seatbelt_profile_var` says *"Read that home from `getent` where it answers, else from `dscl . -read /Users/<user> NFSHomeDirectory`"*. `cli/templates/scripts/launch-sandboxed-gates.sh` already computes that home inside the `bwrap` vector (`home="$(getent passwd "$(id -u)" …`). `.claude/context/conventions.md` → `### Where a new responsibility goes` says *"Before adding a copy of anything, grep for it"*, and gives `cli/src/core/repoPaths.ts` as the cost of two drifting copies. Name one helper in the launcher that answers the account's passwd home: `getent`, then `dscl`. Both builders call it, so the `bwrap` arm gains the `dscl` fallback too, or deliberately does not, and the header says which. This is not gating: both copies would sit in one file, and no observable wrong result follows today.

## Nice to Have

- Every target sits in the layer its `_(layer: …)_` tag names, and each follows the file-naming row that applies to it:
  - **`cli`:** Tasks 1–4. They touch `cli/templates/scripts/lib/harness-run-lib.sh`, `cli/templates/scripts/launch-sandboxed-gates.sh`, `cli/test/gate-sandbox-probe.test.mjs` (new, kebab-case), `cli/test/launch-sandboxed-gates.test.mjs` and `cli/templates/claude/settings.autonomous.json`.
  - **`plugin`:** Task 5, `plugin/docs/AUTONOMOUS_FLOW.md`.
  - **`general`:** Tasks 6–9, under `docs/`.
- Dependency direction holds:
  - The launcher reaches the new probe through the run library it already sources (`. "$hr_lib"`).
  - The probe classifies through `hr_host_kind_var`, the declared mirror of `cli/src/doctor/sandboxPrerequisites.ts` → `sandboxHostKind`. It adds no second classification.
  - Nothing in `cli/` reaches into `plugin/` or `devscene-flow-host/`. `host/gate_round.py` and `records/gate_lane.py` are consumed by contract, not edited (`.claude/context/conventions.md` → `## The layers`).
- Every new unit of behaviour has a test: Task 1's probe gets its own suite, and Task 2's launcher arm is covered by Task 3. The new suite reads one fixed file, so it is not a tree guard and owes no `treeGuards` entry (`unit_loop_core.md` → `## The test-run rule`, point 8).
- No **Verification:** bullet asks for a forbidden test run. It names no `commands.test`, no gate script and no test file its task neither creates nor edits. Tasks 1 and 3 each run only their own suite.
- Untrusted task-prompt text in the story index's scope register and in `task_9_plan.md` stays between the markers. No line outside them tells an agent how to work without tracing to a harness contract.
