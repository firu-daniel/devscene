### Task 1 — Add the `docs-targets` artifact kind and describe the target list in the state-dir templates

**Goal:** Let a flow commit the docs phase's target list with `commit-on-branch.sh --artifact docs-targets`, and tell an adopter what the file is.

**Where this task stops.** It adds the commit kind and the README text. Task 2 writes the instructions that create, tick and resume from the list. Task 6 copies the library change into this repository's own `scripts/lib/`; do not edit `scripts/` here.

**The contract this task provides**, used by Task 2:

- Kind: `docs-targets`. It takes no `--round`, `--iteration` or `--entry`.
- Subject: `chore: Record docs targets for <branch>`.
- Path set: exactly `<state_dir>/docs_catalog/<branch>_doc_targets.md`.

### Targets

- `cli/templates/scripts/lib/unit-commit-lib.sh`
- `cli/test/unit-commit-lib.test.mjs`
- `cli/test/commit-on-branch-unit.test.mjs`
- `cli/templates/state-dir/docs_catalog/README.md`
- `cli/templates/state-dir/flow_progress/README.md`

**Work:**

- [ ] `unit-commit-lib.sh` → `ucl_artifact`: add a `docs-targets)` arm with the subject and the one path above, spelling the branch as `$branch` and the path as `"$s/docs_catalog/${branch}_doc_targets.md"`, like its neighbours. `commit-on-branch.sh` reads the table, so it needs no edit.
- [ ] `unit-commit-lib.test.mjs` → `ARTIFACT_ROWS`: add the row for the kind, its subject and path written as literals.
- [ ] `commit-on-branch-unit.test.mjs` → the `each artifact kind commits its table path under its table subject` case: add the kind with its path under `devscene/` for `feat_w`.
- [ ] `docs_catalog/README.md`: describe the second list this directory holds, beside the docs catalog run's checklist `<branch>_docs.md`. State that:
  - `<branch>_doc_targets.md` is written by the docs phase inside a delivery run or a hands-on-review round, never dropped by a person;
  - it has one `## Survey — <run>` section per survey, newest last, each naming the commit surveyed;
  - an entry is `[ ]` open, `[x]` written and committed with its document, or `[-]` skipped with its cause on a `cause:` line, and a skipped one is not retried;
  - a resumed run continues at the first `[ ]` of its own section.

  Correct the sentences that now hold only for the checklist: that the directory has one checklist, that its box is the phase's only iteration state, and that the list is committed before the run launches.
- [ ] `flow_progress/README.md`: in the sentence naming the detail indexes (*"the story index's readiness list, a review's findings index, the interactive-test index"*), add the docs phase's target list.

**Verification:**

- `npm test --workspace cli -- test/unit-commit-lib.test.mjs` and `npm test --workspace cli -- test/commit-on-branch-unit.test.mjs` pass, each covering the new kind.
- The new subject and path appear as literals in both tests, not read from the library.
- `docs_catalog/README.md` still describes the docs catalog run's checklist correctly.
