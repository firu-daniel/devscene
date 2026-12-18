### Task 7 — Bring the unit loop's opening, bindings and routing to the bar, with their copies

**Goal:** Cut the ownership notes at the top of `unit_loop_core.md` and state its token, binding and routing rules directly. Two blocks changed here have copies in other files; change every copy in this task.

**Depends on:** Task 2, which recorded the loop's maintainer notes in `docs/instruction-files.md` → `## 3. The unit loop`, and Task 4, which already replaced the paragraph above the binding table in `unit_loop_core.md` and the four cores.

**Where this task stops.** In `unit_loop_core.md` it edits from the first line to the end of `## Layer routing table`. Task 8 owns `## The unit loop`. Task 9 owns `## The test-run rule` and `## Substitution table`. In every other target it edits only the sentence or row named below.

**The bar.** `plugin/agents/layer-implementer.md` → `## Minimal prose — every line carries a rule`. The reader is the agent that runs the file. Keep every instruction, fact and edge case it acts on. No heading changes.

### Targets

- `plugin/instructions/unit_loop_core.md`
- The `<layer_names>` row only: `plugin/instructions/plan_orchestration_instructions.md`, `plugin/commands/analyze.md`, `plugin/commands/branch-start-plan.md`
- The opening blockquote only: `plugin/instructions/plan_orchestration_instructions_core.md`, `plugin/instructions/task_plan_writing_instructions_core.md`, `plugin/instructions/user_review_fix_plan_writing_instructions_core.md`
- The opening blockquote, and the `<layer_names>` row, which is deleted: `plugin/instructions/user_review_fixes_instructions_core.md`

**Work:**

- [ ] **Opening.** In `unit_loop_core.md`, replace the first two paragraphs with: `Run this loop over the readiness index of the substitution row your phase names: pick the next unit, route it to a layer, dispatch an implementer, review it when <per_unit_review> is on, commit, repeat.` Keep the blockquote's first sentence, without its rule citation, and cut its second. In the opening blockquote of the four cores, cut the same sentence, `This file supplies no mode-specific values.`, and nothing else. Nobody needs it: the sentence before it already sends the reader to the fork's bindings.
- [ ] **The `<layer_names>` row: reworded in four files, deleted from a fifth.** In the four, cut the clause about names that travel through the file or flow unchanged, with its reason.
  - Delete the whole row from `user_review_fixes_instructions_core.md`. The body of that file never uses the token, and its units are routed by `unit_loop_core.md` → `## Layer routing table`, whose own row carries the rule.
  - New row for `unit_loop_core.md` and `plan_orchestration_instructions.md`: ``| `<layer_names>` | config value | `layers[].name`. **No substitution of the names themselves**: pass a name to the agent unchanged, as a dispatch argument. |``
  - New row for `analyze.md`, whose last sentence is its own and stays: ``| `<layer_names>` | config value | `layers[].name`. **No substitution of the names themselves.** They are the targets `$ARGUMENTS` may name, beside the four reserved words. |``
  - New row for `branch-start-plan.md`, whose middle clause is its own and stays: ``| `<layer_names>` | config value | `layers[].name` — the values a readiness entry's `_(layer: …)_` tag carries. **No substitution of the names themselves.** |``
- [ ] **The rest of `## Resolved values`**, `unit_loop_core.md` only. Keep the lead-in's first sentence, which says the tokens come from `devscene.config.json` except `<test_file_cmd>`, and replace what follows it with: ``Mode-contract **bindings** resolve from the binding table of the fork you were dispatched via. Every other `<…>` name the table below does not declare resolves as `### Placeholder resolution` states.`` Cut `the two values ## Layer routing table passes` from `<layer_path_map>`, keeping what the token is. The other rows stay.
- [ ] **`## Mode contract — bindings this file uses`.** Delete the `Used at` column: each step below names the binding where it applies. Keep the three rows with their meanings. Cut the two paragraphs after the table.
- [ ] **`## Layer routing table`.** Cut the explanation after `Do NOT open the detail file to route`. Keep the table. Leave the **Catch-all.** paragraph as it is: `plan_orchestration_instructions.md` carries the same paragraph, and every sentence of it is a rule or the fact the rule needs. Reduce the rest to three statements: the `Reviewer` column applies only when `<per_unit_review>` is `on`; a `**Task K**` entry carries one layer; a comma-joined tag on a `**Finding K**` or `**Test K**` entry runs its layers in the order listed, never re-sorted, each through steps 3 and 4, with one commit after the last.

**Kept, and who needs it:**

| Kept text | Agent that goes wrong without it |
|---|---|
| The fork's bindings are in effect here | An orchestrator that reached this file through another family's core and takes that family's values. |
| **No substitution of the names themselves**, in `unit_loop_core.md` and `plan_orchestration_instructions.md` | An orchestrator that turns a layer name into an agent name, such as `data-implementer`, and dispatches an agent that does not exist. |
| The same words in `analyze.md` | A session that matches a target against a familiar layer name and not the configured one. |
| The same words in `branch-start-plan.md` | A session that reads a tag under another name, which routes nowhere. |
| `<typecheck_cmd>` of exactly `<none>` means no type check | An implementer that runs the literal `<none>` as a command. |
| `<tree_guards>`: absent means none | An implementer that treats a missing key as an error. |
| Never open the detail file to route | An orchestrator that fills its context with every detail file. |
| **Catch-all.**, work in no other layer's path goes to the `"."` layer, `general` in a generated config | An orchestrator with a root file to route, which would pick the nearest layer. |
| **Catch-all.**, a missing row is a configuration gap for `<escalate>` | An orchestrator that invents a layer name, widens a path or edits the configuration. |
| One commit after the last layer | An orchestrator that commits each layer and ticks the entry early. |

**Verification:**

- `git diff HEAD -- plugin/instructions/unit_loop_core.md` touches no line from `## The unit loop` on, and no heading.
- `git grep -n -F -e 'the configured names travel through this' -e 'This file supplies no mode-specific values' -- plugin` prints nothing.
- The `<layer_names>` row is byte-identical in `unit_loop_core.md` and `plan_orchestration_instructions.md`.
- `git grep -n -F -e '<layer_names>' -- plugin/instructions/user_review_fixes_instructions_core.md` prints nothing.
- `git diff HEAD` on the other targets shows only the named row or sentence.
- The deleted `Used at` column takes no fact with it: every use it lists is stated by the step or section it names. The plan compared the two, and Task 8 lists the facts those steps must keep.
- Each removed maintainer note is in `docs/instruction-files.md`, section 3.

**Deviations from plan:**

- No edit deviates. One leftover for Task 8: `unit_loop_core.md` → `## The unit loop` step 6 ends with *"as the note at the top of this file states"*, and the opening blockquote's second sentence it points at is cut here. The step is Task 8's, so it is left unchanged.
- The last verification bullet is met except for two reasons that `docs/instruction-files.md` section 3 does not hold: a layer is passed as an argument rather than used to pick an agent file name, and the catch-all layer runs last because it usually documents or wires up what the others built. Both rules stay in `unit_loop_core.md` (the `<layer_names>` row; `#### Shared — multi-layer fixes run bottom-up`). The document is outside this task's path scope, so it is left unchanged.
