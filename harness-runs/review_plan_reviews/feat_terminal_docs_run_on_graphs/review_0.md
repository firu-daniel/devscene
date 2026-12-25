# Review plan meta-review — iteration 0

## Must Fix
1. **The fix for the `action: ask` bullet adds a rationale clause to an instruction file** — refers to review finding #2. File: `harness-runs/code_reviews/feat_terminal_docs_run_on_graphs_code_review/finding_2.md`.
   The defect the finding reports is real: the question templates put the cause and the remedy above `## Q1`. Its replacement text, however, has the implementer write "since what they must act on stands above its `## Q<k>` sections" into `plugin/instructions/terminal_walk.md`. The instruction "show the user the whole text of each `question:` file" is complete without that clause, and the session does the same thing with or without it. `.claude/context/plugin.md` → `## Writing agent prose` says "Drop rationale the agent does not act on", and `finding_grades.md` → `## Calibration` grades a finding that asks for such text as a Must Fix. Confirmed by reading.
   **Class:** Wrong build
   **Failure:** If the implementer follows the `**Fix:**` of `finding_2.md`, then `plugin/instructions/terminal_walk.md` gains "since what they must act on stands above its `## Q<k>` sections", which changes nothing its reader does.
   **Fix:** in `finding_2.md`, change the replacement text to "show the user the whole text of each `question:` file and wait." Keep the rest of the finding, its index pointer and its readiness entry.

## Should Fix
1. **The fix leaves a docstring sentence false** — refers to review finding #1. File: `harness-runs/code_reviews/feat_terminal_docs_run_on_graphs_code_review/finding_1.md`.
   Step 2 writes `agent_out=True` to the progress record before the inner executor runs. The module docstring of `devscene-flow-host/src/devscene_flow_host/host/docs_documents_dispatch.py` says "`undelivered` is returned as it came, with nothing recorded", which is then no longer true, and no step of the fix corrects it. Confirmed by reading.
   **Fix:** in `finding_1.md`, add to step 2 that the docstring states that `agent_out` is stored before a writing agent goes out, and that an `undelivered` result records nothing further.
