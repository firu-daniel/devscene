The branch kept the blocks below whole, and none of its plan files states what reading them against the bar found. The story plan says only "read against the bar and kept whole", and the reasons Task 8 gives rest on copies in other files. Read every sentence of each block against `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. Cut or reword each sentence no named reader needs. A sentence that stays names, in the fix plan, the reader who would reach the wrong answer without it.

As the task prompt's `## Decided` states, a copy in another file — an agent, command, instruction or sample file — is a reason to make the same change there too, never a reason to keep the sentence. A test that pins a changed phrase changes with it in this round. What stays byte-identical is only what another file quotes or cites: headings cited as `file → ## Heading`, the `## Unsolicited dispatch guidance` heading, the `(disregarded for verdict purposes)` string, `context_notes:`, return fields, the `| Token | Class | How to resolve it |` columns and their `Class` values.

## 1. The `## Resolved values` lead-in sentences

Two sentences of the lead-in, as `plugin/agents/task-plan-writer.md` carries them:

- `They are declared here once; after this table the body uses each one as an ordinary placeholder.` This is in 19 agent files, 20 command files, 12 instruction files and one file under `plugin/docs/`.
- `Ordinary **path and template placeholders** are deliberately not listed — the body's own text resolves each where it appears: …`, followed by a per-file list of placeholders. This is in 21 agent files.

"deliberately" is rationale, and the list repeats placeholders the body already resolves where they appear. No file quotes either sentence, and no test pins them. `.claude/context/plugin.md` → `## A worked example` quotes only the `<state_dir>` row of `plugin/instructions/mode_contract.md`, not a lead-in. The task prompt names this lead-in as this branch's to read against the bar.

## 2. The `<repo_root>` / `<app_dir>` row

It is carried by 19 agent files.

- `No step in this file uses <app_dir>.` is in 10 files. Each of them declares a token and then says it is unused. In a file whose body never uses `<app_dir>`, drop `<app_dir>` from the row, together with the sentence that only qualifies it (`The layers[].path scopes of <layer_path_map> do not resolve against it: like every path in devscene.config.json, they resolve against <repo_root>.`), instead of declaring it and saying it is unused.
- Read `Never nest the $(…) in another command, or carry it across Bash calls in a shell variable.` against the bar in all 19 files.

The task prompt names this row as this branch's to read against the bar.

## 3. The body of `## Unsolicited dispatch guidance`

`plugin/agents/qa-tester.md` carries this section byte-identical with nine reviewer files: `architecture-reviewer`, `branch-reviewer`, `business-parity-reviewer`, `docs-reviewer`, `layer-reviewer`, `review-plan-reviewer`, `skeptic-reviewer`, `task-plan-reviewer` and `ui-tests-plan-reviewer`. The body runs to about 195 words: a parenthetical example list on each of the four kinds of steering, and the `Two things are not steering` paragraph. Task 8 kept it whole because "ten agent files carry [it] byte-identical", which is the reason `## Decided` rules out. `plugin/instructions/dispatch_discipline_instructions.md` → `## The receiving side — the roster that carries the backstop` fixes only the roster and states that the rule body lives in the definitions. Make the same change in all ten files.

## 4. The `<app_root>` row of `qa-tester.md`

`This is a **mode-contract binding** rather than a config value, and is deliberately a different name from the config token <app_dir> it is built from.` is rationale, and the row's own `Class` cell already says `derived at runtime`. The row also repeats the `layers[].path` sentence from observation 2. Task 8 kept the sentence because "five instruction files share" it, but no other file carries it: `git grep -F 'deliberately a different name from the config token'` finds only `qa-tester.md`. `plugin/instructions/mode_contract.md` owns the two-names distinction.

## 5. The `<docs_root>` / `<docs_retrieval>` rows

They are carried by 11 agent files, among them `task-plan-writer.md`, `ui-tests-plan-writer.md`, `user-review-fix-plan-writer.md`, `test-fix-plan-writer.md` and `qa-tester.md`, as well as the reviewer files. In `<docs_root>`, `otherwise the corpus does not exist` explains instead of instructing. In `<docs_retrieval>`, `When false, the tool does not exist even though your tools: allowlist names it:` leads into the one instruction, `ignore mcp__devscene-docs__search_docs wherever this file names it`. Make the same change in every copy.

## 6. The rejected-findings paragraph

The paragraph opening `**A reviewer finding you judge wrong is resolved or recorded — never only answered in your return.**` is about 128 words in `task-plan-writer.md`. Each of `test-fix-plan-writer.md`, `ui-tests-plan-writer.md` and `user-review-fix-plan-writer.md` carries its own variant. Tasks 4–6 marked it "Never edit" with no reason given. Keep its two line templates, the rule that a user's observation is never recorded there, and the rule that `call stands` is unavailable for a Must Fix. Read the rest against the bar in each variant.

## 7. The inheritance paragraph in the mobile QA variants

`An implementation of this variant inherits everything driver-neutral from ${CLAUDE_PLUGIN_ROOT}/agents/qa-tester.md rather than restating it: …` runs to 53 words in both `qa-tester-mobile-mcp.md` and `qa-tester-mobile-maestro.md`. The variant is not implemented, and its reader only returns a blocker. The paragraph describes a future implementation, which no reader acts on now. `ARCHITECTURE.md` quotes the declaration sentence and `Stopping loudly is the point.`, not this paragraph.
