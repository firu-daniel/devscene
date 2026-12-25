### Task 14 — Bring the other shipped comments and state-directory READMEs in line

**Goal:** Correct the shipped texts that say a task run typed in a terminal does its start and planning by its session.

**What is true after this branch.** In a task run typed in a terminal the flow host creates the ledger, runs the prompt-injection screen, commits every plan round and plan, and writes the question file of anything it has to ask. The session does implementation and everything after it, and only a user-review round's session still runs the screen itself.

### Targets

- `cli/templates/scripts/lib/harness-run-lib.sh`
- `cli/templates/scripts/prompt-injection-screen.sh`
- `cli/templates/state-dir/flow_progress/README.md`
- `cli/templates/state-dir/clarification_digests/README.md`
- `cli/templates/state-dir/ui_test_plans/README.md`

**Work:**

- [ ] `harness-run-lib.sh`, comment only: `THE PLANNING PATHS ARE A MIRROR` names `unit-commit-lib.sh` → `ucl_artifact`, the kinds `plan-round`, `ui-test-plan` and `task-plan`, in place of the planning file's Overrides 3, 4 and 6.
- [ ] `prompt-injection-screen.sh`, comment only: in **READERS OF THESE STRINGS**, the task engine's reader of the `Raised by:` line is `devscene-flow-host/src/devscene_flow_host/host/planning_entry.py`; the citation of `## Clarification channel — file format (canonical, single source of truth)` stays. Where the header says who calls the verbs, the session does so for a user-review round only.
- [ ] `flow_progress/README.md`: the file is created by the flow host for a task run, on both routes, and by the round's session or the run driver for a user-review round.
- [ ] `clarification_digests/README.md` and `ui_test_plans/README.md`: change a sentence only where it says that the session of a task run asks the planning questions with no file, or commits the UI-test plan. Leave a sentence that stays true.

**Verification:**

- `git diff` of the two scripts touches comment lines alone.
- `git grep -n "Override [2-6]" -- cli/templates` has no hit that names the planning file.
- The five files name no path of this machine and no repository of an adopter.
