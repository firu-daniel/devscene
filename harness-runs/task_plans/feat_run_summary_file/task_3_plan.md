### Task 3 — Hold the three agents' `corpus_staleness` type wording identical with a static check

**Goal:** One rule — the two corpus-staleness entry types and what each carries — is now stated in three agent definitions. Ship the static check that keeps the three copies identical, as `harness-runs/lessons.md` requires: *"When a change makes agent definitions state one rule in two places … the same change ships the static check that holds the two aligned."*

**Depends on:** Task 2. That task gave `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` a `corpus_staleness` bullet in `### Return fields`. Under each bullet sit two indented sub-bullets, opening `` - **`stale-rule`** — `` and `` - **`undescribed-layer`** — ``, copied byte for byte from `plugin/agents/task-plan-writer.md` → `### Return fields` → `corpus_staleness`. The head line of each bullet differs on purpose, in its outcome clause, so only the two sub-bullets are held identical.

**Where this layer stops.** This task changes no plugin file. If the check finds the three copies differ, it fails: fixing the prose was Task 2's work, and you report the mismatch instead of editing an agent.

### Targets

- `cli/test/agent-return-schemas.test.mjs`. It is already registered in `devscene.config.json` → `treeGuards` over `plugin/**/*.md`, so any later edit to an agent definition runs it. Add the check to this suite rather than a new file, so no new tree-guard registration is owed.

**Work:**

- [ ] Add a function over text that takes an agent definition's contents and returns the `corpus_staleness` field's two type sub-bullet lines from its `### Return fields`. Those are the lines directly under the bullet that opens `` - `corpus_staleness` ``, beginning `` - **`stale-rule`** — `` and `` - **`undescribed-layer`** — ``. It returns `null` when the field or either line is missing.
- [ ] Add a case that reads `plugin/agents/task-plan-writer.md`, `plugin/agents/branch-reviewer.md` and `plugin/agents/skeptic-reviewer.md` with `readFileSync`, which reads a tracked file and writes nothing. It asserts that each yields both lines and that the reviewers' lines equal the writer's byte for byte. The assertion message names the file that differs and says the writer's lines are the source.
- [ ] Run the new function once on an inline bad sample it must reject, as the suite's header requires of every check: a sample whose `undescribed-layer` line differs by one word. Then extend the suite's header comment by one sentence naming the new rule, keeping the header's wording style.

**Verification:**

- `npm test --workspace cli -- test/agent-return-schemas.test.mjs` passes on the tree as Task 2 left it.
- The inline-sample case proves the check is not vacuous. It feeds the check a text that differs by one word, holding that bad input as data, and asserts the check rejects it. Make no temporary edit to an agent file to show this.
