### Task 6 — List the machine-paths check in this repository's configuration

**Goal:** Configure the machine-paths check, with its fix, as this repository's one end-of-run check.

**Depends on:** Task 2, whose CLI accepts the `endOfRunChecks` key, and Task 4, which wrote the three scripts the entry names. An entry takes `name`, `check`, `fix` and an optional `helpers`, the last listing every other script that the check or the fix runs. The permission profile protects only the scripts an entry names, so the shared module must be listed.

### Targets

- `devscene.config.json`

**Work:**

- [ ] Add `endOfRunChecks` after `treeGuards` and before `execution`, leaving every other key as it is:

  ```json
  "endOfRunChecks": [
    {
      "name": "machine-paths",
      "check": "scripts/check-machine-paths.sh",
      "fix": "scripts/fix-machine-paths.sh",
      "helpers": ["scripts/lib/machine-paths.mjs"]
    }
  ]
  ```

**Verification:**

- With the CLI built, `node cli/dist/cli.js config get endOfRunChecks`, run from the checkout root, prints the entry and exits 0.
- Each of the three paths names a tracked file, and neither wrapper runs a script the entry leaves out.
- The main checkout's permission profile is not regenerated here. It is machine-local and ignored by git, and a person regenerates it after the merge.
