### 1. `docs-writer.md` repeats the instruction its survey dispatch already gives

**File:** `plugin/agents/docs-writer.md` → `### Survey (`mode: survey`)` — "Run both commands of the dispatch, the names first, before you classify anything."
**Class:** Broken contract
**Failure:** If `docs-writer` loads `plugin/agents/docs-writer.md` for a survey, then it reads "Run both commands of the dispatch, the names first, before you classify anything.", which changes nothing it does.

The branch adds that sentence, and it also adds the dispatch block of `plugin/instructions/docs_phase_instructions.md` → `### The survey dispatch`, whose second line reads "Branch diff: run both commands, the names first. Together they are the whole range to survey." Both survey routes send that block: the engine session by `## Loop` step 1, and the run driver through `host/docs_survey_dispatch.py` → `DocsSurveyPromptBuilder`. So every survey session is given the same instruction twice, in two files that can drift apart. `.claude/context/plugin.md` → `## Writing agent prose` requires each rule to be stated once.

The block is the copy to keep. It sits beside the commands it speaks about, and `devscene-flow-host/tests/test_docs_survey_dispatch.py` asserts its text. The words "before you classify anything" add no step: the agent classifies the diff those commands print.

**Fix:** in `plugin/agents/docs-writer.md`, delete the sentence and the blank line after it, so that `### Survey (`mode: survey`)` opens again on:

```
**Analyze the diff and decide what it means for the documentation.** For each affected feature, classify:
```

This deliberately reverses the part of `harness-runs/task_plans/feat_docs_survey_driver/task_3_plan.md` that asks for `### Survey (`mode: survey`)` to open by telling the agent to run both commands before it classifies anything, because the dispatch block carries that instruction.

Leave the `Inputs:` line of `## Invocation contract` → **Survey** as the branch has it, and change nothing in `docs_phase_instructions.md`.
