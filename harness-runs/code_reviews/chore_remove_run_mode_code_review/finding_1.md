### 1. The research synthesis's answer-in-brief still states the run-mode grammar as the settled answer

**File:** `docs/run-phases-graph-research/README.md` (`## 1. The answer in brief`, the **Orchestrator judgement** row) — "Run mode is `- <id>: off`."; and the same file's **By party.** bullet — "devscene-flow-host: `records/run_mode.py`"

Task 18 added the supersession note this synthesis needed, but only under the detailed **Run mode.** bullet ("**Superseded 2026-12-04 (`chore_remove_run_mode`).** The maintainer removed the run mode rather than giving it a fixed format. …"). Two other places in the same file still state the run-mode work as adopted, with nothing pointing at that note:

- The `## 1. The answer in brief` table, whose column header is **Settled answer**, still says for **Orchestrator judgement**: "Run mode is `- <id>: off`."
- The **By party.** bullet lists the work each party owes for that item, still including `records/run_mode.py` under devscene-flow-host and `run_mode_instructions.md` under devscene. This branch deleted `plugin/instructions/run_mode_instructions.md`, and `records/run_mode.py` will never be built.

The story index says planning sessions copy answers from this synthesis, which is why Task 18 exists (scope register row 15: "A supersession note only, because planning sessions copy answers from this synthesis"). A session that reads the answer-in-brief table, the file's summary, gets the superseded grammar as a settled answer. A session that reads the **By party.** list gets a parser module and a deleted instruction file as owed work. Neither place leads to the note. This is a sentence of record that has become false and no step fails today, so it is a Should Fix and not a Must Fix.

**Fix:** point both places at the existing note. Leave the detailed **Run mode.** bullet, its note and the rest of the file unchanged.

1. In the `## 1. The answer in brief` table, **Orchestrator judgement** row, replace the sentence `Run mode is `- <id>: off`.` with:

   ```markdown
   Run mode: superseded 2026-12-04 — removed by `chore_remove_run_mode`, see **Run mode.** under `## 5. What replaces the orchestrator's judgement`.
   ```

2. Directly after the **By party.** bullet (the line opening `- **By party.** graphscene: nothing. devscene-flow-host: `records/run_mode.py``), add one indented line in the same form Task 18 used for the **Run mode.** bullet:

   ```markdown
     **Superseded 2026-12-04 (`chore_remove_run_mode`).** `records/run_mode.py` and `run_mode_instructions.md` are not owed: the run mode was removed (see **Run mode.** above).
   ```

Both edits are confined to `docs/run-phases-graph-research/README.md`.
