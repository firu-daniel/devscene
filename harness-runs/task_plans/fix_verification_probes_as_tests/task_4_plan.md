### Task 4 — Register the probe-becomes-test corpus test as a tree guard

**Goal:** Add `treeGuards` entries to `devscene.config.json` so that any later unit editing one of the five files the probe-becomes-test corpus test reads also runs that test. Wording drift then fails at the unit that causes it, not at Run gates.

**Depends on:** Task 3, which creates `cli/test/probe-becomes-test-corpus.test.mjs`. That test reads exactly these five files and asserts the shared literal `a probe that proves a check becomes a committed test` in each:

- `plugin/agents/task-plan-writer.md`
- `plugin/agents/task-plan-reviewer.md`
- `plugin/agents/architecture-reviewer.md`
- `plugin/instructions/probe_route.md`
- `cli/templates/claude/context/conventions.md`

A `cli`-layer task cannot reach the root configuration file, which is why this `general` task exists. It changes nothing in the test or in the five files.

**Story-wide constraint this task acts on.** The owner's decision of 2026-12-10 (done-when #4, option D) makes this corpus test the mechanical half of the enforcement, so it must keep running on every edit to those files.

### Targets

- `devscene.config.json` → `treeGuards`.

**Work:**

- [ ] Append five entries to `treeGuards`, one per file above. Each is `{ "test": "test/probe-becomes-test-corpus.test.mjs", "covers": "<repo-relative path of the file>" }`, with `test` spelled as the argument `npm test --workspace cli -- <test>` takes, matching the existing `test/workflow-park-point-corpus.test.mjs` entries. Keep the file's two-space JSON formatting, and change no other key.

**Verification:**

- `jq -e '[.treeGuards[] | select(.test == "test/probe-becomes-test-corpus.test.mjs") | .covers]' devscene.config.json` prints the five paths above and exits 0.
- `jq -e . devscene.config.json` exits 0: the file still parses.
- Every `covers` value names a file that exists: `ls plugin/agents/task-plan-writer.md plugin/agents/task-plan-reviewer.md plugin/agents/architecture-reviewer.md plugin/instructions/probe_route.md cli/templates/claude/context/conventions.md` lists all five.
