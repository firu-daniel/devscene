### Task 17 — Let two corpus checks admit the removed digest module

**Goal:** The two checks that list plugin files pass before and after Task 20 deletes `plugin/instructions/clarification_digest_instructions.md`, and before and after Task 24 takes it off the lists in `docs/instruction-files.md`.

**What is there.**

- `cli/test/main-repo-resolution-corpus.test.mjs` holds the plugin files that carry the resolution clause equal to the list in `docs/instruction-files.md` → `` ### `plugin/instructions/main_repo_resolution.md` ``, and fails on a listed file that does not exist.
- `cli/test/untrusted-input-corpus.test.mjs` expects one citation of the rule and one of the markers in that module. `docs/instruction-files.md` has a list for that module's citers too.
- Both run for a change under `plugin/**/*.md` and for one of `docs/instruction-files.md`.

**Where this task stops.** It edits no plugin file and no document. Task 25 removes what it adds.

### Targets

- `cli/test/main-repo-resolution-corpus.test.mjs`
- `cli/test/untrusted-input-corpus.test.mjs`

**Work:**

- [ ] In both suites, leave `plugin/instructions/clarification_digest_instructions.md` out of what is expected while the file does not exist, listed or not. While it exists, everything about it stays exact, and every other file stays exact in both directions.
- [ ] One comment at each allowance says that Task 20 of `feat_terminal_review_round_end_on_graphs` needs it and Task 25 removes it.
- [ ] Literal cases over inline text or data in each suite. Accepted: present, listed and carrying; absent and listed; absent and not listed. Refused: present and carrying but not listed; a second file absent and listed.

**Verification:**

- Both suites pass on the tree this task leaves, where the module still exists.
- The accepted cases are the states after this task, after Task 20 and after Task 24.
