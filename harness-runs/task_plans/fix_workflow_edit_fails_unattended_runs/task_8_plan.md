### Task 8 — Register the workflow park point corpus check as a tree guard

**Goal:** Add the `treeGuards` entries that make the unit loop run Task 7's suite on every change to a file it reads, so the literals and citations it pins are re-checked on every later branch, not only on this one.

**Depends on:** Task 7, which adds `cli/test/workflow-park-point-corpus.test.mjs`. That suite reads these files as text, and no others: `plugin/agents/layer-implementer.md`, `plugin/agents/task-plan-writer.md`, `plugin/agents/task-plan-reviewer.md`, `plugin/instructions/plan_orchestration_instructions_autonomous.md`, `plugin/agents/conventions-writer.md`, `plugin/agents/conventions-reviewer.md` and `cli/templates/scripts/push-branch.sh`. This task registers it, per `${CLAUDE_PLUGIN_ROOT}/instructions/unit_loop_core.md` → `## The test-run rule` point 8; it does not edit or run the suite.

**Where this task stops.** It edits `devscene.config.json` → `treeGuards` only. The suite's content is Task 7's; the docs are Task 9's.

### Targets

- `devscene.config.json` — `treeGuards`, one appended entry per file Task 7's suite reads.

**Work:**

- [ ] Append one entry per file Task 7's suite reads to the end of `devscene.config.json` → `treeGuards`, each `{ "test": "test/workflow-park-point-corpus.test.mjs", "covers": "<path>" }` with `<path>` that file, spelled repo-relative exactly as above. `test` is relative to `cli/`, as every existing `cli` entry's is (`test/must-fix-triggers-corpus.test.mjs`).
- [ ] Keep the file's existing two-space indentation and every other key and entry byte-identical.

**Verification:**

- `git diff -- devscene.config.json` shows added `treeGuards` entries only — one per file Task 7's suite reads — and no other change.
- `grep -c 'workflow-park-point-corpus' devscene.config.json` prints the number of entries added, equal to the number of files Task 7's **Depends on:** list names for the suite to read, and each `covers` value resolves to a tracked file (`git ls-files` on it prints it).
- `node -e "JSON.parse(require('fs').readFileSync('devscene.config.json','utf8'))"` exits 0: the file still parses.
