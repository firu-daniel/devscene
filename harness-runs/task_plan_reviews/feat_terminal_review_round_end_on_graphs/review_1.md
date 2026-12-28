# Task plan review — round 1

verdict: FAIL
review_mode: full

## Must Fix

1. **Register row 28 keeps a document that describes a removed step and cites a heading Task 19 deletes** — `feat_terminal_review_round_end_on_graphs_story_plan.md` (`## Scope register`, row 28) and `task_27_plan.md`
   Both derivation entries reach `docs/remote-execution.md`, and row 28 gives it `no-change` because it speaks "of jobs, or of what a person types". That does not hold for one sentence. Under `### The interactive-test phase` → **What the run records.**, the bullet on the run's section of the run summary ends: "Only when a flow started from a terminal finishes such a round and cannot write its section does the autonomous fork's `## Override K — headless QA skip (autonomous fork only)` word the skip, in that session's Done summary". Task 19 deletes Override K and the fork's `## Done summary`, and after Task 4 no session writes a Done summary for a round. No task has the file as a target.
   **Raised against:** "`docs/development.md`, `docs/remote-execution.md`, `ARCHITECTURE.md` | — | A, B | `no-change` | speak of this repository's checks, of jobs, or of what a person types"
   **Must hold:** `docs/remote-execution.md` is a `change` site owned by a task. After that task it names no Override of the round's fork and no Done summary written by a session.
   **Class:** Wrong build
   **Failure:** If the implementers follow the plan with row 28 as `no-change`, then `docs/remote-execution.md` still describes the session's fallback summary and cites `## Override K — headless QA skip (autonomous fork only)`, a heading Task 19 has deleted, so the prompt's "nothing in the repository still offers or describes one" is not met.
   **Fix:** In the story index, take `docs/remote-execution.md` out of row 28 and give it its own row, `change`, Task 27. In `task_27_plan.md`, add `docs/remote-execution.md` to `### Targets`, and add to **Work:** that the sentence on Override K goes: the flow host writes the round's section on both routes, and when it cannot be written a `note:` line says so. Add a Verification check: `git grep -nE "Override [JKLM][^A-Za-z]|Done summary" -- docs/remote-execution.md` finds nothing about a round.

## Should Fix

- **Row 17's reason does not hold for one sentence of the shipped profile** — story index, `## Scope register`, row 17. The `_README` text of `cli/templates/claude/settings.autonomous.json` says that "the session of a flow typed in a terminal runs three of them", `run-summary.sh` among them. After this story no session's instructions issue that script. Task 15 corrects the same fact in `cli/src/generators/outerLoopScripts.ts`. Make the row `change`, owned by Task 15, for that sentence alone, with no permission entry changed. The live copy named in the next item is then re-rendered too, by a `general` task such as Task 23.
- **The register's derivations do not reach `examples/`** — story index, `## Scope register`. The patterns of entries A and B also match `examples/notes-app/.claude/settings.autonomous.json` (the live rendering of row 17's template) and `examples/notes-app/README.md`. Neither is a row. Corrected entries: add `examples` to the pathspecs of A and of B, before the exclusion, and add a row for each file. The README looks like `no-change`.
- **A test-support docstring will cite a removed heading** — `task_13_plan.md`. `devscene-flow-host/tests/ui_test_plan_drive_run.py` says that `done_summary` follows the rule that `user_review_fixes_instructions_autonomous.md` → `## Override L` states, and that "the session of a flow typed in a terminal writes" the Done summary. Task 19 deletes that override, and no task has the file as a target.
- **A module docstring will still give the session the round's section** — `task_4_plan.md`. `devscene-flow-host/src/devscene_flow_host/host/open_round_summary.py` names "the session of a flow typed in a terminal" as a writer of the section and says that committing it may be "that session's". No task has the file as a target.

## Nice to Have

- `task_13_plan.md`: "reads it, so a missing file fails the check" is not what `tests/core_agreement.py` does. `_read` returns no lines for a missing document, and neither digest graph has a dispatch node, a findings folder or a cap to compare. The mapping is still worth changing, since it would name a deleted file.
