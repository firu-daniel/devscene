### 1. The new graph's schema-validation entry is fused to the next flag, so the graph check fails

**Site:** `package.json` → `scripts` → `validate:graphscene-schema`, at the substring `docs_catalog_setup.graph.json-d cli/templates/scripts/flows/user_review_fix_planning.graph.json`.

**Class:** Broken contract

**Failure:** If gate leg `3g` runs `npm run validate:graphscene-schema`, then `schemas/validate.mjs` prints its usage line and exits `2`, and no flow graph is validated.

**Problem.** The branch adds `cli/templates/scripts/flows/docs_catalog_setup.graph.json` and must list it in this script: `.claude/context/graphscene.md` → `## What this layer owns, and what it is not` states that the harness's graphs under `cli/templates/scripts/flows/` are validated against the format-6 schema through `package.json` → `validate:graphscene-schema` (`docs/development.md` → **Gate 3**, leg `3g`). The entry was added without the space before the following `-d`:

```
-d cli/templates/scripts/flows/docs_catalog_setup.graph.json-d cli/templates/scripts/flows/user_review_fix_planning.graph.json
```

The shell passes `…docs_catalog_setup.graph.json-d` as one file name and leaves the `user_review_fix_planning` path as a second positional argument. `schemas/validate.mjs` → `parseArgs` accepts exactly one positional, so it returns `null` and `main` returns `2`. Run on this branch, the script exited `2` with only the usage line. The accompanying entry for the new graph is therefore missing in effect, and the validation of every other graph and fixture in the list is lost with it.

**Fix.** In `package.json` → `validate:graphscene-schema`, insert one space between `docs_catalog_setup.graph.json` and `-d`, so the segment reads:

```
-d cli/templates/scripts/flows/docs_catalog_setup.graph.json -d cli/templates/scripts/flows/user_review_fix_planning.graph.json
```

Change nothing else on the line.
