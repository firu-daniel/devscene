### Task 1 — Let the commit wrapper commit a document with its tick and records

**Goal:** Give `commit-on-branch.sh` the artifact kind `docs-document`, and let `docs-targets` carry records with the list, so the run driver can commit documents without writing a commit subject.

**Constraint.** The flow host never writes a subject. The wrapper builds it, from its own table or from a file it reads, never from a caller's text.

**Where this task stops.** It changes the shipped templates. Task 11 makes the calls. The self-adopted copies under `scripts/` are Task 17's.

### Targets

- `cli/templates/scripts/lib/unit-commit-lib.sh`
- `cli/templates/scripts/commit-on-branch.sh`
- `cli/test/unit-commit-lib.test.mjs`
- `cli/test/commit-on-branch-unit.test.mjs`

**Work:**

- [ ] `unit-commit-lib.sh`: add the kind `docs-document` to `ucl_artifact`, its path set the target list, `<stateDir>/docs_catalog/<branch>_doc_targets.md`. Add `ucl_document_subject <new|update> <document_file> <document_rel>`, which sets `UCL_SUBJECT` to `docs: <new|update> <title>`:
  - the title is the text of the file's first line opening `# `, passed through `ucl_normalise` and cut at the last word that keeps the subject within `UCL_SUBJECT_MAX` bytes;
  - with no such line, or when no word fits, it is the file's name without `.md`, cut to the same limit.

  State this second source of a subject in the library's header, in its rule and in **THE ARTIFACT TABLE**, and add both to the `REPRO` block.
- [ ] `commit-on-branch.sh`: `--path` is also taken by `docs-document`, which needs at least one, and by `docs-targets`, where it is optional. `rescreened-input` stays as it is.
  - The stage set is the table's paths plus every `--path` value, each through `fe_rel`.
  - For `docs-document` the first `--path` is the document. Refuse it (`refusing to commit:`, exit 1) when it is reached through a symbolic link (`fe_no_link`) or is not a regular file, before reading its title. The word is `update` when the branch's tip holds that path, else `new`.
  - Every later `--path` of `docs-document`, and every one of `docs-targets`, must sit under `stateDir` (`fe_under_state`).
  - An absent record path is skipped with the existing warning, so the caller may pass its records unconditionally.
- [ ] Update the wrapper's header where it lists which kind takes `--path` (**THE STAGE SET**, **THE SUBJECT AND ITS RECORD**, **THE PLAN PATH IS NOT TRUSTED**, `Usage`, `REPRO`), and the message that says only `--artifact rescreened-input takes --path`.
- [ ] `unit-commit-lib.test.mjs`: a row for the kind, and the subject for a plain heading, a heading with `` ` ``, `$` and `|`, one longer than the limit, one unbroken word longer than the limit, and a file with no heading.
- [ ] `commit-on-branch-unit.test.mjs`, over the suite's fixture: one commit holding a new document, the list, `needs_review.md` and a review file, with the subject `docs: new <title>`; the same for a document the tip holds, `docs: update <title>`; `docs-targets` with a record; an unrelated changed file never staged; and the refusals: no `--path`, a record outside `stateDir`, a document behind a symbolic link, a document that is a directory, each leaving the tree and the branch as they were.

**Verification:**

- `npm test --workspace cli -- test/unit-commit-lib.test.mjs` passes.
- `npm test --workspace cli -- test/commit-on-branch-unit.test.mjs` passes.
- A `docs-targets` call with no `--path` commits exactly what it committed before.
