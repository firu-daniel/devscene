### Task 7 — Register the new test as a tree guard and plant the `C7` shape in Gate 8

**Goal:** Register Task 6's tree-reading test so that a unit changing any file it reads runs it. Also give Gate 8's hand-run sensitivity leg a planted instance of the new corpus check, so that a `C7` that never fires reads as a named miss and not as green.

**Depends on:**

- **Task 6**, which adds `cli/test/minimal-prose-corpus.test.mjs`. That file reads:
  - `plugin/agents/layer-implementer.md`, `conventions-writer.md`, `conventions-reviewer.md`, `layer-reviewer.md`, `branch-reviewer.md` and `skeptic-reviewer.md`;
  - `plugin/commands/analyze.md`;
  - `plugin/instructions/finding_grades.md`;
  - `cli/templates/claude/context/conventions.md`.

  It names this task as its registering task.
- **Task 4**, which adds to `plugin/agents/conventions-reviewer.md` the corpus check `C7. **Non-rule prose across the set**`. It runs check (18)'s test, which fires on a sentence that is not itself a rule, over every corpus member, `role: context` members and the `target: project` member's two composed sections included. The corpus id range becomes `` `C1`–`C7` ``.

**How this task's implementer reads the conventions.** This is the catch-all task, so read every `layers[].conventions` document. `devscene.config.json` is the workspace's configuration and `docs/development.md` is a developer document of record, both the `general` layer's. No conventions document is edited.

### Targets

- `devscene.config.json`
- `docs/development.md`

**Work:**

- [ ] `devscene.config.json` → `treeGuards`: append four entries after the last existing entry, each with `"test": "test/minimal-prose-corpus.test.mjs"`. The `covers` values are `plugin/agents/*.md`, `plugin/commands/analyze.md`, `plugin/instructions/finding_grades.md` and `cli/templates/claude/context/conventions.md`. The `test` value is the argument the `cli` single-file command takes, as every existing entry spells it. Change no other key.
- [ ] `docs/development.md` → **Gate 8** → the "**Between the runs — plant, by hand.**" bullet:
  - change `` `conventions-reviewer.md`'s `C1`–`C6` for a corpus check `` to `` `C1`–`C7` ``;
  - after the `(C6)` plant clause, add one plant that goes into the **same** document as the `C6` plant, so the leg's three-different-documents floor and its four-document corpus floor are unchanged. The plant is a sentence that argues for a rule stated elsewhere in that document rather than stating one, for example *"Errors go through `Reporter` because a test can then diff the output"* (`C7`).
  - Make the sentence counting the plants agree with the new count.
- [ ] `docs/development.md` → **Gate 8** → "**Leg — false positive.**": add to the list of shapes that look like defects and are not two shapes `C7` must not fire on: a rule's own single provenance citation, and the one sentence a reader needs to apply a rule correctly at the point of use (`C7`'s carve-out). Leave every other clause of the leg unchanged.

**Verification:**

- `node -e "JSON.parse(require('fs').readFileSync('devscene.config.json','utf8'))"`, run from the repository root, exits 0.
- `grep -c 'minimal-prose-corpus.test.mjs' devscene.config.json` matches the number of entries added, and each `covers` glob matches at least one tracked file: `git ls-files '<glob>'` is non-empty for each.
- `grep -n 'C1`–`C6' docs/development.md` finds nothing, and `grep -n '(`C7`)' docs/development.md` shows the new plant inside the sensitivity bullet.
