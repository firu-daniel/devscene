### 5. `examples/notes-app/.claude/settings.autonomous.json` was not re-rendered after this branch changed its template and the agent-invocable script set

**File:** `examples/notes-app/.claude/settings.autonomous.json` (the `_README` entry opening "THE OUTER-LOOP SCRIPTS AN AGENT RUNS ARE LISTED THE SAME WAYS", which still reads "the orchestrating session runs four of them"; and `permissions.allow`, which has `Bash(bash scripts/flow-walker.sh:*)` but no `run-summary.sh` entry)

`.claude/context/conventions.md` → `## Documents of record` says the files `init` rendered into `examples/notes-app/` are **live**: "`.claude/settings.autonomous.json` among them, re-rendered whenever a token-carrying `cli/templates/` file changes". This branch changes the token-carrying `cli/templates/claude/settings.autonomous.json`: its `_README` now says "five of them" and names `run-summary.sh`. It also adds an `agentInvocable: true` row to `cli/src/generators/outerLoopScripts.ts` → `OUTER_LOOP_SCRIPTS`, from which `cli/src/generators/permissionProfile.ts` derives allow entries. The example's rendered profile carries neither change.

This is a Should Fix rather than a Must Fix. No program or gate reads that file's content as a profile: gate 9 leg (iii) checks that the file is present, not that it matches. The example was already behind the template before this branch, through earlier template changes (`git log 5e842064..origin/dev -- cli/templates/claude/settings.autonomous.json`), so re-rendering also takes in that earlier drift.

**Fix:** re-render the file from the current CLI in a throwaway copy. Never run `init` against `examples/notes-app/` in place: it carries no `.git`, so `init` would resolve this repository instead (`docs/development.md` → **Gate 9**).

```
npm run build --workspace cli
```

Then, in a scratch directory under the system temp directory:

1. Copy `examples/notes-app/` there.
2. Run `git init -q` in the copy.
3. Run `node <repo_root>/cli/dist/cli.js init --upgrade --no-provision-python` from the copy's root.
4. Copy only the regenerated `.claude/settings.autonomous.json` back over `examples/notes-app/.claude/settings.autonomous.json`.

Afterwards, confirm with `git diff -- examples/notes-app/.claude/settings.autonomous.json`:

- the `_README` entry says "five of them" and names `run-summary.sh`;
- `permissions.allow` gains the `run-summary.sh` entries in the same forms as the `flow-walker.sh` entries;
- every remaining difference is a template change already on the default branch.

Change no other file under `examples/notes-app/`. No test runs for this fix.
