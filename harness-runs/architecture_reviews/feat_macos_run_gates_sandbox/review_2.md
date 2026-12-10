# Architecture review — round 2

verdict: PASS
review_mode: converging

## Nice to Have

- **Scope of this round.** Round 1 raised no Must Fix. The revision note lists one change: `task_3_plan.md`, made for task-plan-reviewer 1. The diff since `chore: Plan round 1 for feat_macos_run_gates_sandbox` (`8296aa71`) touches only that file, and no new plan file is untracked. The story index carries no `## Rejected findings` section.
- **The changed text in `task_3_plan.md` stays within its layer and points the right way.**
  - Group 6's restated credential-line rule and the `passwdHome` `{ dscl }` option both land in `cli/test/launch-sandboxed-gates.test.mjs`, an existing `cli` suite that this task already targets. The change adds no new file and no new owner.
  - The restated rule matches Task 2's item 6: `getent`, then `dscl . -read /Users/<user> NFSHomeDirectory`, under `HOME` and the passwd home.
  - The plan says `expectedVector` keeps its `getent`-only call because *"Task 2 leaves the `bwrap` vector's `getent`-only lookup unchanged"*. That matches Task 2, whose Work changes only the Seatbelt builder's lookup.
  - The suite builds its expected credential lines from the stated contract, not from the launcher's output. `.claude/context/conventions.md` → `## The testing bar` (*"Assert against the contract stated literally, not against what generated the output"*) asks for exactly that, so this test-side derivation is not a second copy of the launcher's lookup.
- **This round's change asks for no new test run.** The `**Verification:**` bullets are unchanged and name only the task's own edited suite (`unit_loop_core.md` → `## The test-run rule`, points 3 and 4). The changed text adds no instruction about how an agent should work, so the laundering check (`untrusted_input.md` → `## The laundering check`) finds nothing.
