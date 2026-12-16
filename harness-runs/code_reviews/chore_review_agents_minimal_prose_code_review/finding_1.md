### 1. The UI-test plan reviewer's phase-gate sentence was reworded from an instruction into a description

**File:** `plugin/agents/ui-tests-plan-reviewer.md` (the paragraph opening `**Skip this phase unless `phases.qa` is `true` in `devscene.config.json`.**`) — "A dispatch with the phase off and no index on disk returns `blocker`"

The branch cut the narrative from this paragraph, which is in scope. But it also turned the remaining rule from an instruction to the agent (the old text: "with no index on disk, return `blocker` by the **no-plan guard** at `## Process` step 0") into a third-person description of what "a dispatch" does. `.claude/context/plugin.md` → `## Writing agent prose` says **"A rule is a direct instruction."** The same branch rewrote the matching sentence in `business-parity-reviewer.md` and `docs-reviewer.md` as an instruction: "On a dispatch with the phase off, read no plan, … and return an `outcome` of `blocker` …". So the three phase-gate sentences now read differently across the files this branch edited. Behaviour does not change, because `## Process` step 0 still says "return the `blocker` outcome immediately". This is a wording fix only.

**Fix:** in `plugin/agents/ui-tests-plan-reviewer.md`, replace the sentence

```
A dispatch with the phase off and no index on disk returns `blocker` by the **no-plan guard** at `## Process` step 0.
```

with

```
On a dispatch with the phase off and no index on disk, return `blocker` by the **no-plan guard** at `## Process` step 0.
```

Leave the bold `**Skip this phase unless `phases.qa` is `true` in `devscene.config.json`.**` sentence before it and the `**no-plan guard**` / `## Process` step 0 wording unchanged.

No test reads this sentence. `git grep -n 'no index on disk' -- cli/test devscene-flow-host/tests plugin docs` matches only this line and two unrelated comments, in `devscene-flow-host/tests/test_loop_exits.py` and `devscene-flow-host/tests/test_run_gates_drive.py`, and neither reads this agent file. So the edit owes no test run of its own; the Run gates phase runs the full suite.
