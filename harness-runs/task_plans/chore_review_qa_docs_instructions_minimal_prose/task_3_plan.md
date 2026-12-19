### Task 3 — Point two test suites at the moved citer lists

**Goal:** Two suites check a citer list inside the module it belongs to. Make both read the list from `docs/instruction-files.md`, so that Task 4 can cut it from the modules.

**Depends on:** Task 1, which added the lists, and Task 2, which removed the one list that named `review_files.md` from another module.

**The interface Task 1 wrote.** In `docs/instruction-files.md`, each module has a heading line that is exactly three hashes, a space and the module's path in backticks, for example ``### `plugin/instructions/review_files.md` ``. Each entry is a line at column 0 of the form ``- `plugin/<path>` ``. The section ends at the next heading of one to three hashes. `cli/test/main-repo-resolution-corpus.test.mjs` → `readRoster` already reads a list in this form. Use the same approach.

**The modules still hold their own lists at this commit.** Both suites must pass now and after Task 4 cuts them.

**Registration.** Both suites already have their `treeGuards` entries for the plugin files. Task 19 adds the entries for `docs/instruction-files.md`, which these suites begin to read here.

### Targets

- `cli/test/review-files-corpus.test.mjs`
- `cli/test/untrusted-input-corpus.test.mjs`

**Work:**

- [ ] `review-files-corpus.test.mjs`, the list: read it from the document's section for `RULE_FILE`. Keep the check in both directions, the check that each listed agent names a rule heading, and a failing message that names the document and the heading when the section is missing. Change `SAMPLE_RULE` and the cases built on it to the new form, so that each bad sample is still rejected with its own message.
- [ ] `review-files-corpus.test.mjs`, `NAMERS_OFF_ROSTER`: keep `RULE_FILE` alone. `plan_review_rounds.md` no longer names the module after Task 2, and `README.md` does not name it by file name.
- [ ] `untrusted-input-corpus.test.mjs`: read the list from the document's section for `MODULE`, and fail when that heading is missing. Remove `## Who may cite this` from the headings the module must hold once. Keep every other check, the comparison with the union of the rows included.
- [ ] Both headers: say where the list lives. Leave each dated `RED ONCE` note as written and add that the list has since moved, as the header of `main-repo-resolution-corpus.test.mjs` does. Correct the doc comments and test names that still place the list in the module.

**Verification:**

- Run each of the two edited files with the single-file command. Both pass.
- Prove that each list check can fail. In the sample cases, not in a tracked file, a citer missing from the list and a listed file that cites nothing are both rejected. For `untrusted-input-corpus.test.mjs`, which has no sample cases, move the reading of the list into a function over lines of text, and add a case that gives it a section lacking one entry and one that gives it no section.
- Neither file reads `## Who may cite this` from a plugin file any more.
