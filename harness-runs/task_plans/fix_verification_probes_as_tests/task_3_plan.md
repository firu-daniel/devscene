### Task 3 — Add the probe-becomes-test line to the conventions skeleton and its corpus test

**Goal:** Put the line "a probe that proves a check becomes a committed test" on the conventions skeleton's testing-bar bullet, so `/devscene:analyze` writes it into each adopter's conventions. Add the corpus test that holds the wording aligned across the plan writer, both plan reviewers, the probe route and the skeleton.

**Depends on:** Task 1 and Task 2. This task's test asserts the text they write, so it ships after both. The exact contract it reads:

- **Task 1:** the literal `a probe that proves a check becomes a committed test` in `plugin/agents/task-plan-writer.md` inside its `## Process` section, and in `plugin/instructions/probe_route.md` inside its `## The route` section.
- **Task 2:** in each of `plugin/agents/task-plan-reviewer.md` and `plugin/agents/architecture-reviewer.md`:
  - the same literal;
  - the check label `**No write-then-delete verification.**` on a line outside the triggers table;
  - inside that file's `### Must Fix triggers` section, the row `| **No write-then-delete verification** | Wrong build |`.

**Owner's decision this task carries out (2026-12-10, done-when #4, option D).** No detection check for a leftover probe is added: no review-sweep row, no gate script and no file-name pattern. Done-when #4 is met by the convention, its two reviewer Must Fixes, and this corpus test asserting that wording in the plan writer, both plan reviewers, the skeleton's testing-bar bullet and `probe_route.md`. So this test asserts wording. It never scans the working tree for probe files.

**Where this task stops.** Registering the test in `devscene.config.json` → `treeGuards` is **Task 4's**: a `cli` task cannot reach that root file. This task edits no `plugin/` file. The skeleton is an adopter template, not one of this repository's `layers[].conventions` documents.

### Targets

- `cli/templates/claude/context/conventions.md`: the bullet opening "Logging, error handling, and the testing bar a change clears before it counts as done".
- `cli/test/probe-becomes-test-corpus.test.mjs` (new): the corpus test, which is this change's required accompanying test (`.claude/context/conventions.md` → `## The testing bar`).

**Work:**

- [ ] `conventions.md` (skeleton): add one sentence to the testing-bar bullet carrying the literal `a probe that proves a check becomes a committed test`. It asks the project to state that a check proved by a file that breaks it on purpose (a lint ban, a type rule) is proved by a committed test holding that input as data, never by a file planted in the source tree and deleted before the commit. Keep it generic, naming no tool, path or project. The skeleton has no `## Testing bar` heading, and this task adds none.
- [ ] `probe-becomes-test-corpus.test.mjs`: open with a header stating *"The rule this suite exists to enforce"*: the probe-becomes-test literal and the reviewer check label are spelled byte-identically in every file that carries them, each in its stated section. The header also lists what is deliberately not covered:
  - whether the prose around a literal is right;
  - any further file;
  - any scan of the working tree for leftover probes, which the owner declined.
  It also says the test is registered as a tree guard by Task 4's `general` unit. Follow `cli/test/workflow-park-point-corpus.test.mjs` for shape: `node:test`, `node:assert/strict`, `WORKSPACE_ROOT` from `./helpers/fixture.mjs`, files read with `readFileSync`, no mocking and no fixture written.
- [ ] `probe-becomes-test-corpus.test.mjs`, the cases:
  - (a) The literal sits in each of the five files: inside `## Process` for the writer, inside `## The route` for the probe route, and on the testing-bar bullet line for the skeleton.
  - (b) Each reviewer carries the check label on a line outside its triggers table, and carries the exact row inside its `### Must Fix triggers` section.
  - (c) A drift case proving the check is not vacuous. It removes the literal from one file's in-memory text, with a replace-exactly-once helper that fails if the edit no longer applies. It removes the row from one reviewer's text the same way. Each edit must make the corresponding assertion report a failure.
- [ ] Run this task's own test file: `npm test --workspace cli -- test/probe-becomes-test-corpus.test.mjs`, from the repository root, as one plain foreground command.

**Verification:**

- `npm test --workspace cli -- test/probe-becomes-test-corpus.test.mjs` exits 0, and the captured counts show `fail 0` and a non-zero `pass`.
- The drift cases fail when their edit is reverted. Check this by reading the cases, not by planting a file: the violating text lives inside the test as data, which is the convention this branch introduces.
- `grep -n -F 'a probe that proves a check becomes a committed test' cli/templates/claude/context/conventions.md` matches the testing-bar bullet's line.
