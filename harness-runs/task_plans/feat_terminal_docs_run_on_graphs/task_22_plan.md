### Task 22 — Let the plugin corpus checks admit the moved commit rules and the cut docs flow

**Goal:** Two checks over the plugin's text pin which files may carry two strings. Make both hold before and after the plugin tasks that follow, so that each of those tasks passes them at its own commit.

**Why it is needed.** Task 16 creates `plugin/instructions/commit_calls.md` with a `<MAIN_REPO>` row whose value the citing flow supplies, as `plugin/instructions/prompt_injection_screen.md` has. Task 17 removes the report literal `Untrusted instruction not followed — ` from `plugin/instructions/docs_orchestration_instructions_autonomous.md`. Today the first check refuses such a row in any new file, and the second requires that literal in that file.

**Where this task stops.** It edits no plugin file and creates none. Task 16 adds the row, and Task 17 takes the literal out.

### Targets

- `cli/test/main-repo-resolution-corpus.test.mjs`
- `cli/test/untrusted-input-corpus.test.mjs`

**Work:**

- [ ] `main-repo-resolution-corpus.test.mjs`: name the files whose `<MAIN_REPO>` row is inherited from the citing flow in one place, a function `inheritedRowFiles(exists)`. It always gives `plugin/instructions/prompt_injection_screen.md`, and gives `plugin/instructions/commit_calls.md` when `exists` answers true for it. The `main-repo-literal-spelling` case's `expected` becomes the row binders plus this function's answer over the working tree, each once. The comparison of every file with a `<MAIN_REPO>` table row already reads that `expected`, so it needs no list of its own.
- [ ] The same file: two cases for `inheritedRowFiles`, one with an `exists` that answers true and one with false, each against a literal list. Say in the header that an inherited row carries the literal-spelling sentence and not the resolution clause, and that its file is not in the roster.
- [ ] `untrusted-input-corpus.test.mjs`: in the case *"untrusted_input.md — its headings once each, its literals at their homes only"*, replace the two assertions on the report literal with a function `assertReportCarriers(report)` over `{ file: count }`: `untrusted_input.md` must carry the literal, the docs instruction file may carry it at most once, and no other plugin file may carry it. The marker assertions and every other case stay as they are.
- [ ] The same file: cases for `assertReportCarriers` over literal records. It accepts the module alone, and the module with the docs instruction file at one. It rejects a record without the module, the docs instruction file at two, and any third file.

**Verification:**

- The two test files pass on the tree as this task leaves it, where `commit_calls.md` does not exist and the docs instruction file still carries the literal.
- The new cases cover the state after Tasks 16 and 17, with every breaking input held as data. No file is planted in the checkout.
- `git diff` of the two files changes no entry of `CASES` but the `expected` of `main-repo-literal-spelling`.
