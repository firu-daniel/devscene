# Architecture review — feat_end_of_run_check_config

## Context

Branch `feat_end_of_run_check_config`, reviewed 2026-12-20 against `origin/dev...HEAD`. The review covered 22 changed files in four groups: (1) the configuration contract — `schemas/devscene.config.schema.json`, its two negative fixtures, `cli/src/config/model.ts` and `cli/src/config/check.ts`; (2) the permission-profile protection in `cli/src/generators/writeProtection.ts`; (3) the machine-paths check, its fix and their shared module under `scripts/`, with `scripts/run-gates.sh` and this repository's `devscene.config.json`; (4) the suites under `cli/test/` and the documents under `docs/`. 16 run-artifact files excluded from the reviewed diff.

Headline: every file sits in the layer its kind belongs to, and no import crosses a boundary the wrong way.

- **Configuration key.** The four-part contract of `.claude/context/conventions.md` → `### The order files are created, so a half-built feature is still coherent` is complete: the schema property, the model field, the check-module entry and the `docs/config.md` §5 row. The key has a consumer, the profile generator, and the documentation says no run applies the checks yet. Both patterns in the model are held equal to the schema's by `cli/test/config-end-of-run-checks.test.mjs`.
- **Dependency direction.** `cli/src/generators/writeProtection.ts` reads the key only through `endOfRunCheckScripts` in `cli/src/config/model.ts`. `jobSurfacePaths`, `copySurfacePaths` and `doctor` still derive from `protectedPaths`, so there is no second list of the protected set. The shell mirror of `copySurfacePaths` needs no edit, because the new paths are in the main checkout alone.
- **Script ownership.** The check and the fix are hand-written root scripts of the `general` layer. They share one definition of a covered file and of a hit, in `scripts/lib/machine-paths.mjs`, and neither ships to an adopter.
- **Accompanying items.** Both negative fixtures are chained in `validate:config:negative` and described in `schemas/negative/README.md`. Each new suite opens with the rule it enforces and builds its fixtures under the system temp directory. No new suite reads a tree of this repository's files, so none owes a `treeGuards` entry.

This review read the diff and ran no test.

## Phase 2 Readiness — Ordered Fix List

No findings.
