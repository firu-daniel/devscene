### Task 14 — Carry the section's outcome line and link in a docs run's GitHub comments

**Goal:** Have a docs catalog run's `completed` comments on GitHub carry its section's outcome line and a link to the file at the pushed commit, and nothing else of the file.

**Depends on:** Task 11, which adds to `cli/templates/scripts/lib/harness-run-lib.sh` the constant `HR_DOCS_SUMMARY_HEADING` (`## Docs catalog run`) and `hr_summary_holds_docs_only <summary_text>`, status `0` when that heading is the text's only `## ` line.

### Targets

- `cli/templates/scripts/remote-run.sh` — `verb_deliver` and the header paragraph on `completed` comments.
- `cli/test/remote-deliver.test.mjs` — the docs cases.

**Work:**

- [ ] `verb_deliver`: for `engine` `docs`, the heading is `$HR_DOCS_SUMMARY_HEADING`. The summary block is built only when a line of the file on `origin/<branch>` is that heading. It then holds the section's first `**Outcome:** ` line, when there is one, and `Run summary: <server>/<repo>/blob/<tip>/<path>`.
- [ ] With no such section or no file, a docs run's comments are as today and nothing is printed: the `has no run summary at` line stays the task run's.
- [ ] A task run keeps linking a file that holds no `## Task run` heading, except when `hr_summary_holds_docs_only` holds for it. That file counts as no summary: no link, and the same `has no run summary at` line as today.
- [ ] Header: replace the sentence saying `docs` has none with the rule above.
- [ ] Tests: a docs run's issue and pull-request comments with the section, among other sections; its issue-only comment; a section with no outcome line, giving the link alone; no section and no file, each unchanged and silent; a task run over a file holding only the docs section; a task run and a round quoting their own sections when the file also holds a docs one.

**Verification:**

- `npm test --workspace cli -- test/remote-deliver.test.mjs` passes, with no existing case edited.
- No case's comment holds a section heading or any owed item from the file.
