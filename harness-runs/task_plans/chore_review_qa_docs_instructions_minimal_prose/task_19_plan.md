### Task 19 — Register the moved lists' tree guards and correct one developer note

**Goal:** Two test suites now read `docs/instruction-files.md`. Register that, and fix the one note there that names a label this branch removed.

**Depends on:** Task 3, which made `cli/test/review-files-corpus.test.mjs` and `cli/test/untrusted-input-corpus.test.mjs` read their lists from that document and named this task as the one that registers it, and Task 12, which removed the label **Discarded, never consumed.** from `plugin/instructions/prompt_injection_screen.md`.

### Targets

- `devscene.config.json`
- `docs/instruction-files.md`

**Work:**

- [ ] `devscene.config.json` → `treeGuards`: add two entries, each beside the existing entries of its test: `test` `test/review-files-corpus.test.mjs` and `test` `test/untrusted-input-corpus.test.mjs`, both with `covers` `docs/instruction-files.md`. Change no other entry.
- [ ] `docs/instruction-files.md` → `### Sanctioned cross-fork anchors`, class (i), the list of sites that name `Override 2(a)` without the heading: remove the bullet on `plugin/instructions/prompt_injection_screen.md`. First check that the file no longer names the label. Where it still does, keep the bullet and name the place where it does.
- [ ] Read the sections that Task 1 added to `docs/instruction-files.md` against the plugin files as they now stand. Correct any label, step number or section name that an earlier task's recorded deviation changed.

**Verification:**

- `git grep -n -F 'Override 2(a)' -- plugin/instructions/prompt_injection_screen.md` prints nothing, or the bullet names the place it prints.
- `devscene.config.json` is valid JSON, and both new entries have the same keys as their neighbours.
- `git grep -n -F '## Who may cite this' -- plugin` prints nothing.
- Every label section 9 of `docs/instruction-files.md` lists for the observations file is still in `plugin/instructions/improvement_observations_instructions.md`.
