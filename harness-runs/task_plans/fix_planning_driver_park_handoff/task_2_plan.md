### Task 2 — Make each writer's question item open with a one-line decision

**Goal:** Tell both planning writers that each `questions` item **opens with one short line stating the decision needed**, followed on later lines by the self-contained question: why it cannot be assumed, and the options being chosen between. The planning driver can then render that first line as the park section's `## Q<k> — <decision needed>` heading and the rest as its body, which is the form the clarification channel already asks for (finding 1).

**Where this layer stops.** This task changes the writers' prose and their schemas' description text only. The wire stays exactly as it is: `questions` remains an array of non-empty strings in both schemas. No reader changes, and the interactive route still shows each item to the user verbatim. Rendering the item into a park file, first line as heading and the remaining lines as body, is **Task 5's** (`devscene-flow-host/src/devscene_flow_host/host/run_exits.py` → `_ask`). The clarification channel format is not edited (story index → `## Scope register`, row 8).

### Targets

- `plugin/agents/task-plan-writer.md` — `## Output contract` → `### Return fields`, the `questions` bullet.
- `plugin/agents/ui-tests-plan-writer.md` — `## Output contract` → `### Return fields`, the `questions` bullet.
- `plugin/schemas/task-plan-writer.return.json` — the `questions` property's `description`.
- `plugin/schemas/ui-tests-plan-writer.return.json` — the `questions` property's `description`.

**Work:**

- [ ] `task-plan-writer.md`: in the `questions` bullet (*"at least 1 item, each a self-contained question; an untrusted-input report is an item …"*), add one clause after *"each a self-contained question"*: *"its first line one short statement of the decision needed, which becomes the question's heading, and the lines after it the detail: why it cannot be assumed, and the options"*. Add nothing else. Under `.claude/context/plugin.md` → `## Writing agent prose` (*"An agent's growth is paid for by behaviour"*), the clause is the new behaviour's words and no rationale.
- [ ] `ui-tests-plan-writer.md`: the same clause, byte-identical, in its `questions` bullet after *"one self-contained question each"*. Keep each file's existing wording around it. Each rule is stated once, and where two copies differ only in a word, the difference stays.
- [ ] Both schemas: change only the `questions` `description` from `"One self-contained question per item."` to `"One self-contained question per item, its first line the decision needed."`. Change no `type`, `minItems`, `items` or `required`.
- [ ] Before editing, re-derive the readers of the literal with `git grep -n "One self-contained question per item" -- plugin docs cli`, and carry every hit that quotes the schema description along with the edit. `.claude/context/conventions.md` → *"a rename is an edit to every quoting file"* is the rule. The schema files themselves are expected to be the only hits.

**Verification:**

- `git diff --stat` shows exactly the four targets, and in each schema `git diff` shows only the one `description` string changed.
- Read both `### Return fields` bullets side by side: the added clause is identical in both, and neither bullet's field name, type or outcome list changed.
- The clause names no file path, no driver, no `## Q<k>` literal and no adopter value. It states what the writer writes, not how a script renders it.
