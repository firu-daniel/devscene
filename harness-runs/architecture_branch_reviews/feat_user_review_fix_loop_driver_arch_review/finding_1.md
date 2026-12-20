### 1. The engine session re-decides a Should Fix's commit type the fix plan already states

**File:** `plugin/instructions/unit_loop_core.md` → `#### Row UR-A — user-review fix items`, the bullet **`--prefix` on the Should Fix arm only.** — "To decide, read **only the first paragraph of `<finding_file>`**"

**Problem.** This branch gives the choice between `refactor` and `chore` a home. `plugin/agents/user-review-fix-plan-writer.md` → `## Process` step 4 has the writer choose by row `UR-A`'s criterion and record the result as a `**Commit type:**` line in each Should Fix finding file. The run driver reads that line (`devscene-flow-host/src/devscene_flow_host/records/fix_severity.py` → `read_commit_type`).

Row `UR-A` was not changed. Where an engine session implements the fixes (a supervised or semi-autonomous round, or a headless one with `execution.scriptDrivenPlanning` off), it still makes the same choice again from the finding's first paragraph and is never told of the recorded line. One decision therefore has two owners, and the same fix plan can commit a finding as `refactor` under the driver and `chore` under a session, against what the plan states.

This goes against `.claude/context/conventions.md` → `### Where a new responsibility goes`: "A responsibility that already has a home does not get a second one."

It is a Should Fix: both values are legal prefixes the wrapper accepts, so no commit fails.

**Fix.** In that bullet, keep the criterion, because the fix-plan writer cites it, and make the recorded line the session's source. Replace the sentence that opens "On a `## Should Fix` entry pass" and the one that opens "To decide, read" with:

> On a `## Should Fix` entry pass the type `<finding_file>`'s `**Commit type:**` line states. Where the file has no such line, pass `--prefix refactor` if the finding is a code-structure / architecture change, `--prefix chore` otherwise (style / docs / workflow / small polish), decided from **only the first paragraph of `<finding_file>`**. Use that read for nothing else: routing still comes from the readiness entry's `_(layer: …)_` tag (step 2).

Keep the heading `#### Row UR-A — user-review fix items` byte-identical, since `plugin/agents/user-review-fix-plan-writer.md` cites it. Leave the `## Substitution table` row `UR-A` as it is: `devscene-flow-host/tests/core_agreement.py` reads it.

In `docs/instruction-files.md` → `### The fixes loop`, the bullet **The driver reads lines two agents write.** names the readers of the `**Commit type:**` line. Add that row `UR-A` of `plugin/instructions/unit_loop_core.md` reads it too, so a rewording reaches both.
