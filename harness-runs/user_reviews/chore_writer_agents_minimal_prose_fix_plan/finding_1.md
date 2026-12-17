### 1. The `## Resolved values` lead-in carries a no-op sentence and a rationale-plus-list sentence

**File:** `plugin/agents/task-plan-writer.md` (`## Resolved values`, lead-in paragraph) — "They are declared here once; after this table the body uses each one as an ordinary placeholder.", and every copy listed below
**Class:** Broken contract
**Failure:** If `task-plan-writer` loads `plugin/agents/task-plan-writer.md`, then it reads "They are declared here once; after this table the body uses each one as an ordinary placeholder. Ordinary **path and template placeholders** are deliberately not listed — the body's own text resolves each where it appears: the two prompt forms of …", which changes nothing it does beyond one short rule.

**Problem.** The story plan kept "the `## Resolved values` lead-in's opening sentences" whole, but it records no reading of them against the bar. The task prompt's `## Decided` names this lead-in as this branch's to read. No file quotes either sentence: `.claude/context/plugin.md` → `## A worked example` quotes only the `<state_dir>` row of `mode_contract.md`. No test pins either sentence: `git grep -n -F -e 'declared here once' -e 'deliberately not listed' -- cli/test` prints nothing.

| Sentence | Verdict | Reader who would go wrong without it |
|---|---|---|
| A: `They are declared here once; after this table the body uses each one as an ordinary placeholder.` and its variants | **Cut** everywhere | None. The sentence before it already says where the tokens below resolve from. A reader that meets `<state_dir>` in the body looks it up in the table whether or not this sentence exists. |
| B: `Ordinary **path and template placeholders** are deliberately not listed — the body's own text resolves each where it appears: <per-file list>.` and its `**path placeholders**` variant | **Reword** to one rule, dropping "deliberately" and the list | Kept as a rule. Reader: an agent that meets `<branch>`, `<N>` or `<K>` in an artifact path and finds no table row for it. Without the rule, it would read the missing row as an undeclared value and return a `blocker` under its own "A cited path you cannot read is a finding" rule. The per-file list repeats names the body already defines where they appear, so no reader needs it. |

**Fix, part A: cut sentence A in every file that carries it.** The site set is every line `git grep -n "declared here once" -- plugin` prints at `HEAD`: 21 agent files, 20 command files, 26 instruction files and `plugin/docs/AUTONOMOUS_FLOW.md`. After the edit, that command prints nothing. Remove the sentence or clause in whichever form the file carries, and leave the surrounding sentence grammatical:

1. **Semicolon form**, as its own sentence: ` They are declared here once; after this table the body uses each one as an ordinary placeholder.` Delete it, together with its leading space. It appears in the 19 agent files other than the two mobile variants, and in `plugin/instructions/unit_loop_core.md`. In `unit_loop_core.md` the next sentence, `Two other kinds of \`<…>\` name …`, stays byte-identical. It routes bindings and path placeholders, so it is a rule, and it is not a copy of sentence B.
2. **Comma form**, as its own sentence: ` They are declared here once, and after this table the body uses each one as an ordinary placeholder.` Delete it, together with its leading space. It appears in the 20 command files, `plugin/docs/AUTONOMOUS_FLOW.md`, and those instruction files where it stands as its own sentence (`clarification_digest_instructions.md`, `code_review_fixes_instructions.md`, `code_review_instructions.md`, `dispatch_discipline_instructions.md`, `docs_orchestration_instructions_autonomous.md`, `docs_phase_instructions.md`, `improvement_observations_instructions.md`, `qa_test_instructions.md`, `task_plan_implementation_instructions.md`, `user_review_fixes_instructions.md`, `user_review_fixes_instructions_semi_autonomous.md`). In `plugin/commands/analyze.md`, `branch-pause.md` and `branch-resume.md` the sentence wraps onto the next line, so remove both parts of it and keep the paragraph's remaining lines wrapped as before. `plugin/commands/branch-review.md` carries the variant `They are declared here once, and after this table the body uses them as ordinary placeholders.`; delete it the same way.
3. **Embedded clause**: `…\`devscene.config.json\`, are declared here once, and after this table the body uses each one as an ordinary placeholder.` Replace it with `…\`devscene.config.json\`.`, so the clause before it ends the sentence. It appears in `plan_orchestration_instructions.md`, `plan_orchestration_instructions_autonomous.md`, `plan_orchestration_instructions_core.md`, `plan_orchestration_instructions_semi_autonomous.md`, `task_plan_writing_instructions_autonomous.md`, `task_plan_writing_instructions_core.md`, `task_plan_writing_instructions_semi_autonomous.md`, `user_review_fix_plan_writing_instructions.md`, `user_review_fix_plan_writing_instructions_autonomous.md`, `user_review_fix_plan_writing_instructions_core.md`, `user_review_fixes_instructions_autonomous.md` and `user_review_fixes_instructions_core.md`.
4. **`plugin/instructions/mode_contract.md`**: in `…identically for every flow, and are declared here once so the body below can use each one as an ordinary placeholder.`, replace `, and are declared here once so the body below can use each one as an ordinary placeholder.` with `.`. The rest of the paragraph and the `<state_dir>` row that `.claude/context/plugin.md` quotes stay byte-identical.
5. **`plugin/instructions/autonomous_pause_and_ledger.md`**: replace

   ```
   The `<…>` names in this file that resolve from **outside** it — from the runtime, or from the adopting
   repository's `devscene.config.json` — are declared here once. After this table the body uses each one as an
   ordinary path placeholder, exactly as it uses `<branch>`, `<entry-id>` and `<n>`.
   ```

   with

   ```
   The `<…>` names in this file that resolve from **outside** it — from the runtime, or from the adopting
   repository's `devscene.config.json` — are declared in the table below.
   ```

6. **The two mobile variants** (`qa-tester-mobile-mcp.md`, `qa-tester-mobile-maestro.md`): replace

   ```
   The token below resolves from the adopting repository's `devscene.config.json`. It is declared here once; after this table the body uses it as an ordinary placeholder. Ordinary **path placeholders** are deliberately not listed — the body's own text resolves each where it appears.
   ```

   with

   ```
   The token below resolves from the adopting repository's `devscene.config.json`.
   ```

   Neither body uses a path placeholder, so sentence B has no reader here either.

**Fix, part B: reword sentence B in the 19 other agent files.** The site set is every line `git grep -n -F 'deliberately not listed' -- plugin/agents` prints, apart from the two mobile variants handled in A.6. In each line, replace everything from `Ordinary **path` to the end of that sentence (the full stop after the per-file list) with exactly:

```
Every other `<…>` name in this file is resolved by the body's own text where it appears.
```

The `**path placeholders**` variant (`conventions-writer.md`, `conventions-reviewer.md`, `docs-reviewer.md`, `layer-implementer.md`, `layer-reviewer.md`, `qa-tester.md` and the others the grep prints) takes the same replacement. The sentence before it in each lead-in stays byte-identical: `The tokens below resolve from …`, including its `except \`<repo_root>\` …` clause.

**Out of reach of this finding:** `unit_loop_core.md`'s `deliberately **not** listed here: mode-contract **bindings** … resolve from …` sentence. It is not a copy of sentence B: it routes two vocabularies to their sources, which a flow acts on. The command and instruction lead-ins of the form `The tokens below are not ordinary **path placeholders** (…): they resolve from …` are outside it too. Neither is part of the observation.

**Verification:** `git grep -n "declared here once" -- plugin` prints nothing. `git grep -n -F 'deliberately not listed' -- plugin/agents` prints nothing. `git grep -c -F 'Every other \`<…>\` name in this file is resolved by the body'"'"'s own text where it appears.' -- plugin/agents` prints 19 files. `git grep -n -F '| \`<state_dir>\` | config value | \`stateDir\` — the run-artifact tree every artifact path in this file is relative to.' -- plugin/instructions/mode_contract.md` still prints the row `.claude/context/plugin.md` quotes.
