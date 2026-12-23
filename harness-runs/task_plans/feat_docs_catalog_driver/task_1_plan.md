### Task 1 — Add the commit kind for a docs catalog document

**Goal:** Let one commit-wrapper call commit a docs catalog document together with the run's checklist, under the subject the engine session uses today, `docs: <title>`.

**Where this task stops.** Ticking the checklist is the caller's: the wrapper commits the checklist as it is on disk. Task 10 makes the call: `--artifact docs-catalog-document --path <document> [--path <record>]… --push`.

### Targets

- `cli/templates/scripts/lib/unit-commit-lib.sh`
- `cli/templates/scripts/commit-on-branch.sh`
- `cli/test/unit-commit-lib.test.mjs`
- `cli/test/commit-on-branch-unit.test.mjs`

**Work:**

- [ ] In `ucl_artifact`, add the kind `docs-catalog-document`: an empty subject, as `docs-document` has, and the path set `<state_dir>/docs_catalog/<branch>_docs.md`.
- [ ] Let `ucl_document_subject` take the word `catalog`, whose lead is `docs: ` with no word after it. The title rule, the 72-byte limit and the file-name fallback stay as they are, and so do the results for `new` and `update`. Any other word is still refused.
- [ ] In `commit-on-branch.sh`, have the new kind take `--path` on `docs-document`'s terms: at least one; the first is the document, a regular file reached through no symbolic link; every later one is a record under the state directory, skipped with a warning when absent. Its subject word is `catalog`, whether or not the branch's tip holds the document. Take care that every `case` arm naming `docs-document` covers the new kind, and leave the four existing `--path` kinds as they are.
- [ ] Update both headers where they name `docs-document`: the artifact table's exception, the path rules, the subject rule, the usage text and the hand-run examples.
- [ ] Test, in the library's suite, the new row of the artifact table and the `catalog` subject with a heading, with an over-long heading and with none. In the wrapper's suite: a new document, the ticked checklist and its records in one commit; an existing document, whose subject is still `docs: <title>`; an absent record skipped; no `--path`, a directory, a linked document and a record outside the state directory each refused, with the tree and the branch unchanged.

**Verification:**

- `cli/test/unit-commit-lib.test.mjs` and `cli/test/commit-on-branch-unit.test.mjs` pass, their `docs-document` and `docs-targets` cases unchanged.
- No file under this repository's own `scripts/` changes.
