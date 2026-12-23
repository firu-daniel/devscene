### 1. Separate the new graph's argument in the schema-validation script

**Site:** `package.json` → `scripts` → `validate:graphscene-schema`, at `docs_catalog_documents.graph.json-d cli/templates/scripts/flows/user_review_fix_planning.graph.json`

**Class:** Broken contract
**Failure:** If the gate runner runs `npm run validate:graphscene-schema`, then `schemas/validate.mjs` prints its usage line and exits 2, and no flow graph is validated.

**Problem.** A new graph under `cli/templates/scripts/flows/` must be validated against GraphScene's format-6 schema from the repository root (`.claude/context/graphscene.md` → `## What this layer owns, and what it is not`: *"The harness's graphs under `cli/templates/scripts/flows/` are validated against it from the repository root"*, through `package.json` → `validate:graphscene-schema`). The branch adds the graph to that script without a space before the next `-d`:

```
-d cli/templates/scripts/flows/docs_catalog_documents.graph.json-d cli/templates/scripts/flows/user_review_fix_planning.graph.json
```

The shell passes `…docs_catalog_documents.graph.json-d` as the file name and the next path as a stray positional. `parseArgs` in `schemas/validate.mjs` accepts exactly one positional, the command, so it refuses the whole call. Running the script on this branch gave exit code 2 and only the line `usage: node schemas/validate.mjs validate -s <schema> -d <file>... | test -s <schema> -d <file>... --invalid`. The new graph is not registered, and every graph and fixture already listed is no longer checked.

**Fix.** In `package.json` → `validate:graphscene-schema`, put one space between `docs_catalog_documents.graph.json` and the `-d` that follows it, so the text reads:

```
-d cli/templates/scripts/flows/docs_catalog_documents.graph.json -d cli/templates/scripts/flows/user_review_fix_planning.graph.json
```

Change nothing else in the script.
