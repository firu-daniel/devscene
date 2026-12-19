### 1. The `untrusted_input.md` citer list is called closed for every document, but two files outside it point at the module

**Site:** `docs/instruction-files.md` → ``### `plugin/instructions/untrusted_input.md` ``, the sentence *"This list is closed for every document, inside the plugin or outside it."*

**Grade:** Should Fix. No step fails today, but the list is the one registry of who cites this module and it states something false.

**Problem.** `.claude/context/plugin.md` → `## Registries — a name routed to an implementation` makes `docs/instruction-files.md` → `## 1. Who cites each shared module` the single list of a module's citers. `## Cores, forks and the single-owner rule` (**A shared module is pointed at and never restated.**) has an edit that rewords or moves a heading update every listed document. That section of the document also says *"A document that is not on a closed list does not point at that module."*

This branch moved the list here and wrote the sentence above. Two tracked files outside the plugin point at the module's `## The markers` and are not on the list:

- `docs/flow-graph-walker.md`, in the bullets **An answered escalation reaches its own unit's next implementer, and nothing else rides `context_notes:` on this path.** and **An answered reviewer escalation is delivered on the reviewer's re-dispatch.**
- `cli/templates/scripts/prompt-injection-screen.sh`, in the header's `prescan-marker` entry and in `PIS_FINDINGS_INTRO`.

Both citations are older than this branch, and so is the claim, which the base document made in its introduction to section 1. A maintainer who renames `## The markers` and updates only the listed documents leaves these two pointing at a heading that is gone. `cli/test/untrusted-input-corpus.test.mjs` does not catch it: its roster check covers `plugin/` paths only.

**Fix.** In `docs/instruction-files.md`, in that section only:

- [ ] Replace the sentence with: *"This list is closed for plugin files: no plugin file outside it points at the module. Two files outside the plugin also point at it, and they are listed last."*
- [ ] Add these two entries at the end of the list, after `plugin/samples/sample_user_review_fix_plan.md`:

  ```markdown
  - `docs/flow-graph-walker.md` — two bullets on answered escalations, which name `## The markers`
  - `cli/templates/scripts/prompt-injection-screen.sh` — the header's `prescan-marker` entry and `PIS_FINDINGS_INTRO`, which name `## The markers`
  ```

Change neither citing file. The test needs no edit: `readRoster` in `cli/test/untrusted-input-corpus.test.mjs` collects only entries that begin `` - `plugin/ ``, so the two new entries do not enter its comparison.

**Deviations from plan:**

- The Fix says two files outside the plugin point at the module. `git grep -n "untrusted_input" -- ':!plugin' ':!harness-runs'` shows more that name one of its headings: `devscene-flow-host/src/devscene_flow_host/host/loop_answers.py`, `cli/test/untrusted-input-corpus.test.mjs`, `cli/test/must-fix-triggers-corpus.test.mjs`, and `scripts/prompt-injection-screen.sh`, this checkout's copy of the template. The sentence as given would have been false, so it states no count and these files are listed too.
- **Assumption:** the dated research notes under `docs/run-phases-graph-research/` are left off the list, because they name the file or a line of it and no heading. Reversible: adding an entry is one line.
