### 7. Three `<scripts_dir>` rows keep a sentence about guard hooks the reader never invokes

**File:** the `<scripts_dir>` row of `## Resolved values` in `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/instructions/user_review_fixes_instructions_autonomous.md` and `plugin/instructions/autonomous_pause_and_ledger.md` — "ship as plugin hooks and are **not** under it"

The sentence tells the orchestrator that two guard hooks are named without a path prefix. An orchestrator never runs a guard hook, so no step resolves either name and nobody reaches a wrong answer without the sentence. In the two forks, `allow-safe-compounds.sh` is named nowhere except in this sentence, so it describes a mention that exists only because the sentence does.

`plan_orchestration_instructions_autonomous.md` is one of the nine files in scope, and the sentence is a shared block, so the cut belongs in all three copies. Task 3 cut the neighbouring sentence of the same cell and kept this one as an example of "any other sentence in the cell", without naming a reader who needs it.

**Fix:** delete the sentence from each row.

In `plan_orchestration_instructions_autonomous.md` and `user_review_fixes_instructions_autonomous.md`:

```markdown
 The two guard hooks this file names (`allow-safe-compounds.sh`, `git-commit-branch-guard.sh`) ship as plugin hooks and are **not** under it: they are named bare and take no prefix.
```

In `autonomous_pause_and_ledger.md`:

```markdown
 The two guard hooks it names (`allow-safe-compounds.sh`, `git-commit-branch-guard.sh`) ship as plugin hooks and are **not** under it either: they are named bare and take no prefix.
```

Keep every other sentence of the three cells.
