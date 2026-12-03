### Task 2 — Add the `graph-hash` artifact kind to the commit wrapper

**Goal:** Give the run driver a commit point for the one ledger line it writes on its own behalf. `commit-on-branch.sh --artifact graph-hash` commits exactly the branch's flow-progress ledger under the fixed subject `chore: Record graph hash for <branch>`.

**The contract this task produces, for Task 7 to call.**
- **Call:** `bash <main_repo>/<scriptsDir>/commit-on-branch.sh --repo <worktree> --artifact graph-hash`, with `--push` optional.
- **Subject:** `chore: Record graph hash for <branch>`.
- **Stage set:** exactly `<stateDir>/flow_progress/<branch>_progress.md`.
- **Flags:** like `ledger` and `ledger-flip`, the kind takes no `--flip`. It takes `--round`, `--iteration`, `--entry` and `--push` as every artifact kind does.
- **Exits:** `0` committed, or `3` nothing to commit, with the wrapper's usual return block.

Task 7 calls it, through `devscene-flow-host`'s existing `commit_artifact`, after writing the line.

**What this task does not do.** It does not write the ledger line; that is Task 7's. It does not touch the self-adopted copies under `scripts/`; that is Task 13's, a catch-all-layer task. It does not edit `.claude/context/conventions.md`'s fixed-form subject list. A conventions document is never a task target; the story's `corpus_staleness` records the new subject for a supervised `/devscene:analyze` re-run or a hand edit.

### Targets

- `cli/templates/scripts/lib/unit-commit-lib.sh` — the `ucl_artifact` row.
- `cli/templates/scripts/commit-on-branch.sh` — the `--flip` exemption and any usage or header text that enumerates the artifact kinds.
- `cli/test/unit-commit-lib.test.mjs` — the artifact-table row.
- `cli/test/commit-on-branch-flip.test.mjs` — the `--flip` refusal case.

**Work:**

- [ ] `unit-commit-lib.sh` → `ucl_artifact`: add a `graph-hash)` arm beside `ledger)`, with `UCL_SUBJECT="chore: Record graph hash for $branch"` and `UCL_PATHS=("$s/flow_progress/${branch}_progress.md")`. Mention the kind wherever the library's header comment enumerates the kinds.
- [ ] `commit-on-branch.sh`: extend the artifact `fe_takes` case from `ledger | ledger-flip)` to `ledger | ledger-flip | graph-hash)`, so `--flip` is refused for it. Add the kind wherever the header's front-end forms or **THE STAGE SET** enumerate artifact kinds, and wherever it says which forms take `--flip` (the *"taken by every form but `--artifact ledger` and `--artifact ledger-flip`"* sentence).
- [ ] `unit-commit-lib.test.mjs` → `ARTIFACT_ROWS`: add the row `['graph-hash', '', '', '', 'chore: Record graph hash for feat_x', ['devscene/flow_progress/feat_x_progress.md']]`, using the file's own branch and state-dir constants.
- [ ] `commit-on-branch-flip.test.mjs`: add a case where `--artifact graph-hash --flip P1` exits as a usage refusal naming `--flip is not taken by --artifact graph-hash`, with the tree left byte-identical.

**Verification:**

- `npm test --workspace cli -- test/unit-commit-lib.test.mjs` and `npm test --workspace cli -- test/commit-on-branch-flip.test.mjs` pass.
- `grep -n 'graph-hash' cli/templates/scripts/lib/unit-commit-lib.sh cli/templates/scripts/commit-on-branch.sh` shows the row, the exemption and every enumeration touched. Nothing else stages a path set for the kind.
