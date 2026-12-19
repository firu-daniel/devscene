### Task 1 — Declare `endOfRunChecks` in the configuration schema

**Goal:** Give `devscene.config.json` an optional `endOfRunChecks` list, in which each entry names a check script, the fix script for it, and any other script the two run.

**Where this task stops.** It declares the shape only. Task 2 mirrors it in `cli/src/config/model.ts` and `cli/src/config/check.ts`, Task 3 makes the permission profile read it, and Task 7 writes its `docs/config.md` row.

**The shape, which Tasks 2, 3, 6 and 7 restate:**

| Field | Required | Value |
|---|---|---|
| `name` | yes | matches `^[a-z][a-z0-9-]*$` |
| `check` | yes | a script path |
| `fix` | yes | a script path |
| `helpers` | no | an array of script paths: every other script that `check` or `fix` runs, sources or imports |

A script path is repo-relative and matches `^(?!\.{1,2}(/|$))(?!.*/\.{1,2}(/|$))[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*$`. The pattern refuses an absolute path, a `.` or `..` segment, an empty segment, whitespace, and every glob or shell character, because the path becomes a literal entry in the permission profile.

### Targets

- `schemas/devscene.config.schema.json`
- `schemas/negative/end-of-run-check-without-fix.json` (new)
- `schemas/negative/end-of-run-check-script-outside-repository.json` (new)
- `schemas/negative/README.md`
- `package.json`

**Work:**

- [ ] `schemas/devscene.config.schema.json`: add `endOfRunChecks` after `treeGuards`, the last top-level property. It is an array with `default` `[]`, and each item is an object with `additionalProperties: false` and the fields above. The description says the list holds end-of-run checks with their fixes, that the permission profile protects the scripts it names, that no run applies them in this release, and that no generator writes the key. The `helpers` description says the profile protects only the scripts an entry names.
- [ ] Add the two negative fixtures. Each is a copy of `examples/devscene.config.json` with `$schema` re-based to `../devscene.config.schema.json` and one change: an `endOfRunChecks` entry with no `fix`, and a complete entry whose `check` is `../outside.sh`.
- [ ] `schemas/negative/README.md`: add one sentence per fixture, saying which constraint it proves and why that constraint exists: a check with no fix leaves the run nothing to apply, and a script outside the repository is one the profile's protection of the main checkout does not cover.
- [ ] `package.json` → `validate:config:negative`: chain one `node schemas/validate.mjs test … --invalid` assertion per fixture, in the form of the existing ones.

**Verification:**

- Each fixture differs from `examples/devscene.config.json` only in `$schema` and its `endOfRunChecks` value, so nothing else can make it fail.
- `endOfRunChecks` is absent from the schema's `required` list, so a configuration without the key stays valid.
- The schema's pattern accepts `scripts/check-machine-paths.sh` and `scripts/lib/machine-paths.mjs`, and refuses `/abs.sh`, `../x.sh`, `a/../b.sh`, `a//b.sh`, `a b.sh` and `a*.sh`.
