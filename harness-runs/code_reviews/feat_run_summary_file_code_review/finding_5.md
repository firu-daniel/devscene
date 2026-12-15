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

- **Deviations from plan:**
  - The scratch-copy route was not taken: `cp -R` of the example and `git init -q` in the copy were both refused by the permission layer (`Permission to use Bash has been denied because Claude Code is running in don't ask mode`). The render ran in-process instead, through the probe route: `bash scripts/scratch-run.sh harness-runs/scratch/render_notes_app_profile.mjs` imported `renderProfile` from `cli/dist/generators/permissionProfile.js` (after `npm run build --workspace cli`), fed it `loadConfig(examples/notes-app)` with the example directory as repo root and its parent as work root, no local additions and no carry-forward (as on the previous profile-removed `--upgrade` re-render `examples/notes-app/README.md` records), and applied that README's three substitution clauses (repo root → `/workspace/notes-app`, parent → `/workspace`, home → `/workspace`, account name → `adopter`). The output carried no `/Users/` path.
  - The finding's step 3 as written omits those substitution clauses; a scratch-copy `init` output copied back verbatim would carry the generating machine's paths, which gate 6a forbids.
  - `git diff --no-index -U0 --word-diff=plain examples/notes-app/.claude/settings.autonomous.json harness-runs/scratch/rendered_settings.autonomous.json` showed: the `THE OUTER-LOOP SCRIPTS AN AGENT RUNS` line saying "five of them" and naming `run-summary.sh`; `Bash(bash scripts/run-summary.sh:*)` and `Bash(bash /workspace/notes-app/scripts/run-summary.sh:*)` after the `flow-walker.sh` pair in `allow`; `scripts/run-summary.sh` in `denyWrite`, the `Edit` deny rules and the write-protection `_README` line. Every other difference is already on `origin/dev` (`git grep` there over `cli/src` and the template): the gate launcher's macOS `sandbox-exec` wording in the `FOUR COMMANDS RUN OUTSIDE THE SANDBOX` and `CREDENTIALS ARE DENIED ON BOTH SIDES` lines, and `scripts/restore-run-copy.sh`, `scripts/flow-host-provision.sh`, `scripts/flows` and `scripts/python` in `denyWrite`, the `Edit` deny rules and the write-protection line.
  - Not in this finding's scope, left for the operator: `examples/notes-app/README.md` logs each re-render of this file and re-measures its `/workspace` counts ("The file now carries 194 …"); the re-render adds occurrences, so those figures go stale once it lands.

## Disposition

**Cause:** tool-layer guard refused the write to examples/notes-app/.claude/settings.autonomous.json

- **(a) Attempted:** an `Edit` of `examples/notes-app/.claude/settings.autonomous.json` (the `_README` "four of them" clause → "five of them" plus the `run-summary.sh` writer), the first of the edits applying the diff above.
- **(b) Refusal, twice, identical:** `Permission to use Edit has been denied because Claude Code is running in don't ask mode.` Edits and writes under `harness-runs/` in the same session succeeded; only the path under a `.claude/` directory was refused.
- **(c) Why no permission entry lifts it:** the repository's `.claude/settings.json` holds one allow entry, `Bash(bash scripts/task-offer-check.sh)`, and there is no `.claude/settings.autonomous*.json` at this root; the run's per-run profile under `~/.local/state/devscene/run-profiles/` could not be read (`Read` refused the same way), so its content is not reported. The refusal pattern — every other path writable, the `.claude/` path refused — is the tool layer's guard on `.claude/**` writes, evaluated ahead of any `permissions.allow` entry.
- **(d) Operator remedy, from the repository root, outside the run:**

  ```
  npm run build --workspace cli
  bash scripts/scratch-run.sh harness-runs/scratch/render_notes_app_profile.mjs
  cp harness-runs/scratch/rendered_settings.autonomous.json examples/notes-app/.claude/settings.autonomous.json
  git diff -- examples/notes-app/.claude/settings.autonomous.json
  ```

  If `harness-runs/scratch/render_notes_app_profile.mjs` is gone (nothing under `scratch/` is committed), take the finding's scratch-copy route and run the three substitution clauses from `examples/notes-app/README.md` over the output before copying it back. Confirm the diff matches the three bullets under **Deviations from plan** above, then append the re-render's record and the re-measured counts to `examples/notes-app/README.md`.
