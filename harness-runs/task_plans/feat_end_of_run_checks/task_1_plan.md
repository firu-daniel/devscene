### Task 1 — Add the `end-of-run-fixes` artifact kind to the commit wrapper

**Goal:** Let a caller commit the files an end-of-run fix changed, anywhere in the tree, through `commit-on-branch.sh --artifact end-of-run-fixes --path <p>…`, with a subject the wrapper builds.

**Where this task stops.** It adds the kind to the templates only. Task 5 is the caller: the flow host runs `bash <wrapper> --repo <worktree> --artifact end-of-run-fixes --path <p>… --push`, one `--path` per changed file. Task 8 copies both files to this repository's own `scripts/`.

### Targets

- `cli/templates/scripts/lib/unit-commit-lib.sh`
- `cli/templates/scripts/commit-on-branch.sh`
- `cli/test/unit-commit-lib.test.mjs`
- `cli/test/commit-on-branch-unit.test.mjs`

**Work:**

- [ ] `unit-commit-lib.sh` → `ucl_artifact`: add the kind `end-of-run-fixes`, with the subject `chore: Apply end-of-run fixes for $branch` (spelled with `$branch`, as every row is) and no path of its own, like `rescreened-input`.
- [ ] `commit-on-branch.sh`: accept `--path` for the new kind and require at least one, in the same two `case` arms that name `rescreened-input`. Its paths are not limited to the state directory. Every existing refusal (an absolute path, a `..` segment, a filter driver, a protected branch) applies to it unchanged. A path that is gone from the working copy but held by the tip is committed as a removal, as the staging policy already does.
- [ ] `commit-on-branch.sh` header and messages: name the new kind wherever the file lists the kinds that take `--path`. These are the stage-set paragraph ("three kinds take"), the `--path <p>` usage text, and the usage error for a positional path.
- [ ] `unit-commit-lib.test.mjs`: add the kind's row to `ARTIFACT_ROWS`, with an empty path list.
- [ ] `commit-on-branch-unit.test.mjs`: add cases for the new kind.
  - Two `--path` files, one inside and one outside the state directory, land in one commit with the exact subject, and an unrelated changed file is left out.
  - A deleted tracked file passed as `--path` is committed as a removal.
  - A call with no `--path` is refused with `error: --artifact end-of-run-fixes needs at least one --path`.
  - The same call again, with nothing changed, exits 3.

**Verification:**

- Both test files pass through the single-file command, `npm test --workspace cli -- test/<name>.test.mjs`.
- `grep -n "rescreened-input" cli/templates/scripts/commit-on-branch.sh` shows no list of `--path` kinds that leaves out `end-of-run-fixes`.
